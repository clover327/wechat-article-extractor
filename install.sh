#!/bin/bash
# WeChat Article Extractor — one-click installer
# Usage: bash install.sh

set -e

echo "========================================="
echo "  微信公众号文章转 Markdown 安装脚本"
echo "========================================="
echo ""

SKILL_DIR="$HOME/.claude/skills/wechat-article-extractor"

# 1. Check Node.js
if ! command -v node &>/dev/null; then
    echo "❌ 没找到 Node.js，请先安装："
    echo "   brew install node"
    echo "   或去 https://nodejs.org 下载"
    exit 1
fi
echo "✅ Node.js $(node -v)"

# 2. Install uv (Python package manager)
if ! command -v uv &>/dev/null; then
    echo "📦 安装 uv（Python 包管理器）..."
    curl -LsSf https://astral.sh/uv/install.sh | sh
    export PATH="$HOME/.local/bin:$PATH"
fi
echo "✅ uv $(uv --version)"

# 3. Install wechat-article-to-markdown (core download tool)
echo "📦 安装 wechat-article-to-markdown（核心下载工具）..."
uv tool install wechat-article-to-markdown 2>/dev/null || uv tool upgrade wechat-article-to-markdown 2>/dev/null || true
echo "✅ wechat-article-to-markdown 已安装"

# 4. Install Python deps for Sogou search (camoufox + beautifulsoup4)
echo "📦 安装搜索依赖（camoufox + beautifulsoup4）..."
UV_TOOL_DIR=$(uv tool dir 2>/dev/null || echo "$HOME/.local/share/uv/tools")
TOOL_PYTHON="$UV_TOOL_DIR/wechat-article-to-markdown/bin/python"
if [ -f "$TOOL_PYTHON" ]; then
    "$TOOL_PYTHON" -m pip install camoufox beautifulsoup4 -q 2>/dev/null || \
    uv pip install --python "$TOOL_PYTHON" camoufox beautifulsoup4 -q 2>/dev/null || true
    echo "✅ camoufox + beautifulsoup4 已安装"
else
    echo "⚠️  找不到 wechat-article-to-markdown 的 Python 环境"
    echo "   搜索功能可能不可用，但下载功能正常"
fi

# 5. Copy skill files
echo "📦 安装 skill 文件到 $SKILL_DIR ..."
SCRIPT_DIR="$(cd "$(dirname "$0")" && pwd)"
mkdir -p "$SKILL_DIR"
cp -R "$SCRIPT_DIR"/* "$SKILL_DIR/" 2>/dev/null || true
cp "$SCRIPT_DIR"/.gitignore "$SKILL_DIR/" 2>/dev/null || true

# 6. Install Node.js dependencies
echo "📦 安装 Node.js 依赖..."
cd "$SKILL_DIR"
npm install --silent 2>/dev/null
echo "✅ Node.js 依赖已安装"

# 7. Download Camoufox browser (first time only, ~300MB)
echo "📦 下载 Camoufox 浏览器（首次约 300MB，之后缓存）..."
if [ -f "$TOOL_PYTHON" ]; then
    "$TOOL_PYTHON" -c "import camoufox; camoufox.install()" 2>/dev/null || \
    echo "⚠️  Camoufox 浏览器下载失败，搜索功能可能不可用"
fi

echo ""
echo "========================================="
echo "  ✅ 安装完成！"
echo "========================================="
echo ""
echo "用法："
echo ""
echo "  1. 给链接转 Markdown："
echo "     wechat-article-to-markdown \"https://mp.weixin.qq.com/s/xxx\""
echo ""
echo "  2. 搜索公众号文章："
echo "     python $SKILL_DIR/scripts/sogou_search.py \"搜索关键词\""
echo ""
echo "  3. 在 Claude Code 里直接说："
echo "     \"帮我下载这篇公众号文章\" + 粘贴链接"
echo ""
