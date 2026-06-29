---
name: wechat-article-extractor
description: 搜索和下载微信公众号文章。搜索用搜狗微信（Camoufox 反检测），下载转 Markdown（含图片）。触发词：搜索公众号文章、下载公众号文章、下载微信文章、提取公众号、抓取公众号、wechat article to markdown、搜狗搜索微信。调研过程中遇到 mp.weixin.qq.com 链接且需要全文时也自动触发。
---

# 微信公众号文章搜索与下载

搜索微信公众号文章（via 搜狗微信） + 下载转本地 Markdown + 图片。

<!-- 万物生元认知 HOOK · 单一源头见 2603_万物生/docs/wanwusheng-product-meta.md -->
> **🌱 万物生元认知（轻）**：本 skill 是调研/内容输入工具（水管）。抓来的内容若要喂进产品/课程决策，真正的判别在 `research` / `define-problem` 那层用 `/Users/yangmengqian/Desktop/2603_万物生/docs/wanwusheng-product-meta.md` 第 4 层把关——抓取本身不上价值，只做干净的管子。
<!-- /万物生元认知 HOOK -->

## 何时触发

- 用户说"搜索公众号文章"、"搜狗搜索微信"、"搜索微信文章"
- 用户说"下载公众号文章"、"下载微信文章"、"抓取这篇公众号"
- 调研过程中需要搜索某个话题/人物的公众号文章
- 调研过程中遇到 `mp.weixin.qq.com` 链接，且需要全文内容
- 用户提供一批公众号文章 URL 要求批量下载

## 功能 A: 搜索公众号文章（搜狗微信）

### 搜索命令

```bash
# 基础搜索（返回 JSON，~10 条/页）
~/.local/share/uv/tools/wechat-article-to-markdown/bin/python \
  ~/.claude/skills/wechat-article-extractor/scripts/sogou_search.py "搜索关键词"

# 多页搜索
~/.local/share/uv/tools/wechat-article-to-markdown/bin/python \
  ~/.claude/skills/wechat-article-extractor/scripts/sogou_search.py "搜索关键词" --pages 3
```

### 搜索输出字段

| 字段 | 说明 |
|------|------|
| title | 文章标题 |
| account | 公众号名称 |
| date | 发布日期 (YYYY-MM-DD) |
| snippet | 文章摘要（~100字） |
| sogou_url | 搜狗跳转链接 |

### 搜索注意事项

- 搜索本身较稳定（Camoufox 反检测浏览器，绕过搜狗反爬）
- **URL 解析（`--resolve`）不稳定**：搜狗跳转链接有 token 校验，频繁访问会触发 antispider。建议不使用 `--resolve`，而是拿到标题后用其他方式获取全文
- 搜索结果默认按相关性排序，包含历史文章
- 每次搜索启动一个 Camoufox 浏览器实例，约 3-5 秒启动时间
- **多页搜索时脚本已内置 2-4 秒随机间隔**。如果搜索返回 0 结果且日志含"CAPTCHA detected"→ **停止，不要重试或换关键词重搜**

### 搜索后获取全文的推荐流程

1. 用搜索拿到文章标题和公众号名
2. 用标题在 Exa/Tavily 等搜索引擎搜 `site:mp.weixin.qq.com`，拿到真实 URL
3. 用下面的「功能 B: 下载文章」下载全文

---

## 功能 B: 下载公众号文章

### Step 1: 确定输出目录

**规则：输出到当前任务的上下文目录，而非全局固定位置。**

决策树：
- 如果当前任务有明确的项目目录（如 `人机共生挑战/`、`竞品调研/xxx/`） → 在该目录下创建 `公众号文章/` 子目录
- 如果是独立调研任务 → 在项目根目录下 `docs/research/公众号文章/` 或 `scratchpad/公众号文章/`
- 如果用户指定了输出位置 → 用用户指定的

目录结构示例：
```
当前任务目录/
└── 公众号文章/
    ├── 文章标题A/
    │   ├── 文章标题A.md
    │   └── images/
    │       ├── img_001.png
    │       └── img_002.jpeg
    ├── 文章标题B/
    │   ├── 文章标题B.md
    │   └── images/
    └── README.md              ← 索引文件（批量下载时生成）
```

### Step 2: 下载文章

```bash
wechat-article-to-markdown "https://mp.weixin.qq.com/s/xxx" --output-dir "确定的输出目录"
```

**重要参数**：
- `--output-dir` / `-o`：指定输出目录。不指定则输出到调用时的当前工作目录
- 工具会自动创建 `文章标题/` 子目录和 `images/` 图片目录

### Step 3: 验证输出

下载完成后检查：
1. Markdown 文件是否生成、内容是否完整
2. 图片数量是否与预期匹配（工具会报告成功/失败数）
3. 如果触发验证码 → 工具会自动弹出浏览器窗口，用户手动完成验证后按回车继续
4. 如果提示"验证可能未完成" → 检查 debug.html 确认问题

### Step 4: 批量下载时生成索引

如果下载了 3 篇以上文章，在输出目录生成 `README.md` 索引：

```markdown
# 公众号文章索引

| # | 标题 | 公众号 | 日期 | 状态 |
|---|------|--------|------|------|
| 1 | 文章标题A | 超脑AI孵化器 | 2024-10-15 | ✅ |
| 2 | 文章标题B | 超脑AI孵化器 | 2024-11-20 | ✅ |
| 3 | 文章标题C | xxx | 2024-12-01 | ⏸️ 验证码，已停止 |
```

---

## 反封禁策略（重要）

微信和搜狗都有积极的反爬机制。**一旦触发验证码（CAPTCHA），当前会话的 IP/指纹已被标记，重试只会加重封禁。**

### 验证码自动处理（v2）

工具已内置两阶段验证码处理：
1. **Phase 1**：headless 模式尝试下载
2. **Phase 2**：如果检测到验证码，自动切换到 headed 模式（弹出浏览器窗口），提示用户手动完成滑块验证，然后继续下载

**单篇下载时**：验证码会自动弹窗处理，用户完成后按回车即可，**不需要停止**。

### 批量下载核心原则：遇到验证码暂停批次

### 批量下载必须串行 + 间隔

```
❌ 错误：并行下载多篇文章
❌ 错误：遇到验证码后重试或换 URL 继续
❌ 错误：连续快速下载（间隔 < 8 秒）

✅ 正确：逐篇串行下载，每篇之间 sleep 8-15 秒（随机）
✅ 正确：遇到验证码/空输出/antispider → 立即停止整个批次
✅ 正确：停止后告知用户已下载的进度，等用户决定何时继续
```

### 批量下载流程

```bash
# 逐篇下载，每篇之间强制间隔
for url in URLs:
    sleep random(8, 15)              # 人类节奏间隔
    wechat-article-to-markdown "$url" --output-dir "$dir"
    # 检查输出：如果目录为空或文件异常小 → 可能是验证码
    # 如果检测到异常 → break，不继续
```

### 验证码检测信号

| 信号 | 含义 | 动作 |
|------|------|------|
| 页面标题含"验证"或"安全" | 搜狗 CAPTCHA | **停止** |
| URL 含 `antispider` | 搜狗反爬拦截 | **停止** |
| 下载输出"未能提取到文章标题" | 微信 CAPTCHA | **停止** |
| 输出 Markdown 文件 < 100 字节 | 内容被拦截 | **停止** |
| 连续 2 篇下载失败 | 已被限流 | **停止** |

### 停止后的恢复策略

- **不要在同一会话中重试**——至少等 30 分钟以上
- 告知用户：已完成 X/Y 篇，剩余 Z 篇因验证码暂停
- 建议用户手动在浏览器中打开链接确认是否可访问
- 如需继续，在新会话中从断点恢复（跳过已下载的）

## 其他注意事项

- **首次运行**会下载 Camoufox 浏览器（~300MB），之后缓存
- **已删除/过期文章**无法提取
- 图片偶有个别下载失败，不影响整体
- 搜索和下载是两个独立风控：搜索触发验证码不影响直接 URL 下载，反之亦然

## 备用方案

如果 Camoufox 方案持续失败：

1. **腾讯新闻镜像**：很多公众号文章有 `news.qq.com/rain/a/` 镜像，可直接 WebFetch
2. **Node.js 解析器**（已安装在本 skill 目录）：先用其他方式获取 HTML，再解析：
   ```bash
   node -e "
   const { extract } = require('$HOME/.claude/skills/wechat-article-extractor/scripts/extract.js');
   const fs = require('fs');
   const html = fs.readFileSync('/tmp/article.html', 'utf-8');
   extract(html, { shouldReturnContent: true, url: 'ORIGINAL_URL' })
     .then(r => console.log(JSON.stringify(r.data?.msg_title)));
   "
   ```

## 工具来源

- [jackwener/wechat-article-to-markdown](https://github.com/jackwener/wechat-article-to-markdown)（主力，`uv tool install` 全局安装）
- Node.js 解析器来自 OpenClaw wechat-article-extractor-skill（备用）
