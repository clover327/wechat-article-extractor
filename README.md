# WeChat Article Extractor — Claude Code Skill

搜索 + 下载微信公众号文章，转为本地 Markdown（含图片）。给 Claude Code / AI Agent 用的输入管道。

## 两个功能

**搜索**：通过搜狗微信搜索公众号文章，返回标题、公众号名、日期、摘要。底层用 Camoufox 反检测浏览器。

**下载**：给一个 `mp.weixin.qq.com` 链接，自动转成本地 Markdown + 图片全部下载。文章内容完整保留。

## 安装

```bash
# 1. 复制 skill 到 Claude Code skills 目录
cp -R . ~/.claude/skills/wechat-article-extractor
npm install --prefix ~/.claude/skills/wechat-article-extractor

# 2. 安装下载器（底层依赖）
uv tool install wechat-article-to-markdown

# 3. 安装搜索依赖
pip install beautifulsoup4 camoufox
```

## 使用

装好后在 Claude Code 里直接说：

- 「搜索公众号文章 xxx」
- 「下载这篇公众号文章 https://mp.weixin.qq.com/s/...」
- 「抓取公众号 xxx」

Skill 会自动触发，不需要记命令。

## 注意事项

- 批量下载要串行，每篇间隔 8-15 秒，别并行
- 遇到验证码立刻停，不要重试，等 30 分钟以上
- 已删除/过期的文章抓不到
- 首次运行会下载 Camoufox 浏览器（~300MB），之后缓存

详细的反封禁策略和工作流说明见 [SKILL.md](SKILL.md)。

## Credits

This skill builds on the work of others:

- **[jackwener/wechat-article-to-markdown](https://github.com/jackwener/wechat-article-to-markdown)** — the core CLI downloader that converts WeChat articles to local Markdown with images. This skill depends on it as the download engine.
- **[王佳梁 Michael](https://github.com/wangjialiang678)** — original skill architecture and workflow design. The Sogou search integration, batch download guardrails, and anti-CAPTCHA strategies were developed in his agent skills framework.

## License

MIT
