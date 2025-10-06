#!/bin/bash

echo "🚀 推文到小红书自动发布工具 - 快速配置脚本"
echo "================================================"
echo ""

# 检查 Python
echo "📋 检查 Python..."
if ! command -v python3 &> /dev/null; then
    echo "❌ 未找到 Python 3，请先安装 Python 3.8+"
    exit 1
fi
echo "✅ Python: $(python3 --version)"

# 创建虚拟环境
echo ""
echo "📦 创建 Python 虚拟环境..."
if [ ! -d "venv" ]; then
    python3 -m venv venv
    echo "✅ 虚拟环境已创建"
else
    echo "✅ 虚拟环境已存在"
fi

# 激活虚拟环境并安装依赖
echo ""
echo "📥 安装 Python 依赖..."
source venv/bin/activate
pip install -r requirements.txt
echo "✅ 依赖安装完成"

# 安装 Playwright 浏览器
echo ""
echo "🌐 安装 Playwright 浏览器..."
playwright install chromium
echo "✅ 浏览器安装完成"

# 检查配置文件
echo ""
echo "🔧 检查配置文件..."
if [ ! -f "config/api_config.json" ]; then
    echo "⚠️  未找到 API 配置文件"
    if [ -f "config/api_config.json.example" ]; then
        cp config/api_config.json.example config/api_config.json
        echo "✅ 已从模板创建配置文件"
        echo ""
        echo "⚠️  请编辑 config/api_config.json 文件，填入你的 OpenRouter API Key"
        echo "   获取 API Key: https://openrouter.ai/"
    fi
else
    echo "✅ API 配置文件存在"
fi

# 检查小红书 MCP
echo ""
echo "🔍 检查小红书 MCP..."
if [ -d "xiaohongshu-mcp" ]; then
    echo "✅ 小红书 MCP 目录存在"
    
    if [ ! -f "xiaohongshu-mcp/xiaohongshu-mcp" ]; then
        echo "⚠️  MCP 未编译，需要手动编译："
        echo "   cd xiaohongshu-mcp"
        echo "   go build -o xiaohongshu-mcp ."
        echo "   go build -o xiaohongshu-login cmd/login/main.go"
    else
        echo "✅ MCP 已编译"
    fi
else
    echo "⚠️  未找到小红书 MCP 目录"
fi

echo ""
echo "================================================"
echo "✅ 基础配置完成！"
echo ""
echo "📝 下一步："
echo "1. 编辑 config/api_config.json，填入 OpenRouter API Key"
echo "2. 登录小红书: cd xiaohongshu-mcp && ./xiaohongshu-login"
echo "3. 启动 MCP: cd xiaohongshu-mcp && ./xiaohongshu-mcp &"
echo "4. 测试运行: python tweet_to_xiaohongshu.py 'https://x.com/user/status/123'"
echo ""
echo "📖 详细文档: 查看 INSTALL.md"
echo "================================================"
