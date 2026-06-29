#!/usr/bin/env python3
"""
Sogou WeChat Article Search — powered by Camoufox anti-detect browser.

Usage:
    python sogou_search.py "搜索关键词"
    python sogou_search.py "搜索关键词" --pages 2
    python sogou_search.py "搜索关键词" --resolve  # resolve real mp.weixin.qq.com URLs
    python sogou_search.py "搜索关键词" --resolve --download --output-dir ./articles

Output: JSON array to stdout. Logs to stderr.
"""

import asyncio
import argparse
import json
import random
import re
import sys
import urllib.parse
from datetime import datetime

from bs4 import BeautifulSoup
from camoufox.async_api import AsyncCamoufox


def log(msg: str):
    print(msg, file=sys.stderr)


def parse_search_results(html: str) -> list[dict]:
    """Parse Sogou WeChat search result page HTML into structured results."""
    soup = BeautifulSoup(html, "html.parser")
    news_list = soup.select_one("ul.news-list")
    if not news_list:
        return []

    results = []
    for item in news_list.find_all("li", recursive=False):
        h3 = item.select_one("h3 a") or item.select_one(".txt-box a[href*='/link']")
        if not h3:
            continue

        title = h3.get_text(strip=True)
        href = h3.get("href", "")
        if href.startswith("/"):
            href = "https://weixin.sogou.com" + href

        # Account name
        account_el = item.select_one("div.s-p span.all-time-y2")
        account = account_el.get_text(strip=True) if account_el else ""

        # Date from timeConvert script
        date = ""
        for script in item.select("script"):
            if script.string and "timeConvert" in script.string:
                m = re.search(r"timeConvert\('(\d+)'\)", script.string)
                if m:
                    date = datetime.fromtimestamp(int(m.group(1))).strftime("%Y-%m-%d")
                    break

        # Snippet
        snippet_el = item.select_one("p.txt-info") or item.select_one(".txt-box p")
        snippet = snippet_el.get_text(strip=True) if snippet_el else ""

        results.append({
            "title": title,
            "account": account,
            "date": date,
            "snippet": snippet,
            "sogou_url": href,
            "real_url": "",
        })

    return results


async def search_and_resolve(
    query: str,
    pages: int = 1,
    resolve: bool = False,
    max_resolve: int = 0,
) -> list[dict]:
    """Search Sogou WeChat in a single browser session. Optionally resolve URLs."""
    all_results = []

    async with AsyncCamoufox(headless=True) as browser:
        search_page = await browser.new_page()

        # --- Search phase ---
        for page_num in range(1, pages + 1):
            url = (
                f"https://weixin.sogou.com/weixin?type=2"
                f"&query={urllib.parse.quote(query)}&page={page_num}"
            )
            log(f"[search] page {page_num}: {url}")

            await search_page.goto(url, wait_until="domcontentloaded")
            await asyncio.sleep(3)

            html = await search_page.content()
            results = parse_search_results(html)
            log(f"[search] page {page_num}: {len(results)} results")

            if not results:
                soup = BeautifulSoup(html, "html.parser")
                title = soup.title.string if soup.title else ""
                if "验证" in title or "安全" in title:
                    log(f"[search] CAPTCHA detected on page {page_num}, stopping")
                break

            all_results.extend(results)

            if page_num < pages:
                await asyncio.sleep(random.uniform(2, 4))

        # --- Resolve phase (same browser session, keeps cookies) ---
        if resolve and all_results:
            to_resolve = all_results[:max_resolve] if max_resolve > 0 else all_results
            log(f"[resolve] resolving {len(to_resolve)} URLs...")

            for i, r in enumerate(to_resolve):
                if not r["sogou_url"]:
                    continue

                # Human-like delay between clicks
                delay = random.uniform(3, 7)
                log(f"[resolve] [{i+1}/{len(to_resolve)}] waiting {delay:.1f}s...")
                await asyncio.sleep(delay)

                try:
                    # Open in new tab (same browser context = shared cookies)
                    resolve_page = await browser.new_page()
                    await resolve_page.goto(
                        r["sogou_url"], wait_until="domcontentloaded"
                    )
                    await asyncio.sleep(2)
                    real_url = resolve_page.url

                    if "antispider" in real_url:
                        log(f"[resolve] [{i+1}/{len(to_resolve)}] antispider — stopping")
                        await resolve_page.close()
                        break
                    elif "mp.weixin.qq.com" in real_url:
                        r["real_url"] = real_url
                        log(f"[resolve] [{i+1}/{len(to_resolve)}] OK: {r['title'][:30]}")
                    else:
                        r["real_url"] = real_url
                        log(f"[resolve] [{i+1}/{len(to_resolve)}] redirect: {real_url[:60]}")

                    await resolve_page.close()
                except Exception as e:
                    log(f"[resolve] [{i+1}/{len(to_resolve)}] error: {e}")

        await search_page.close()

    return all_results


async def main():
    parser = argparse.ArgumentParser(description="Search WeChat articles via Sogou")
    parser.add_argument("query", help="Search keywords")
    parser.add_argument(
        "--pages", type=int, default=1,
        help="Number of result pages (default: 1, ~10 results/page)",
    )
    parser.add_argument(
        "--resolve", action="store_true",
        help="Resolve real mp.weixin.qq.com URLs via redirect follow",
    )
    parser.add_argument(
        "--max-resolve", type=int, default=0,
        help="Max URLs to resolve, 0=all (default: 0)",
    )
    parser.add_argument(
        "--download", action="store_true",
        help="Download resolved articles as Markdown (implies --resolve)",
    )
    parser.add_argument(
        "--output-dir", default="./wechat-articles",
        help="Output directory for downloads (default: ./wechat-articles)",
    )
    args = parser.parse_args()

    do_resolve = args.resolve or args.download

    # Search (+ optional resolve in same session)
    results = await search_and_resolve(
        args.query,
        pages=args.pages,
        resolve=do_resolve,
        max_resolve=args.max_resolve,
    )

    if not results:
        log("[search] no results found")
        print("[]")
        return

    # Download articles via wechat-article-to-markdown
    if args.download:
        import subprocess
        import os

        os.makedirs(args.output_dir, exist_ok=True)
        downloaded = 0
        for r in results:
            url = r.get("real_url", "")
            if not url or "mp.weixin.qq.com" not in url:
                continue
            log(f"[download] {r['title'][:40]}...")
            try:
                subprocess.run(
                    ["wechat-article-to-markdown", url, "--output-dir", args.output_dir],
                    capture_output=True, text=True, timeout=60,
                )
                downloaded += 1
            except Exception as e:
                log(f"[download] error: {e}")
        log(f"[download] {downloaded} articles saved to {args.output_dir}")

    # Output JSON to stdout
    print(json.dumps(results, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    asyncio.run(main())
