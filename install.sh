#!/bin/bash

# 推文到小红书自动发布工具 - 一键部署脚本
# 使用方法：curl -fsSL https://你的域名/install.sh | bash

set -e

echo "🚀 推文到小红书自动发布工具 - 一键部署"
echo "============================================"
echo ""

# 颜色定义
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
NC='\033[0m' # No Color

# 检查操作系统
OS="$(uname -s)"
case "${OS}" in
    Linux*)     MACHINE=Linux;;
    Darwin*)    MACHINE=Mac;;
    MINGW*)     MACHINE=Windows;;
    *)          MACHINE="UNKNOWN:${OS}"
esac

echo "📋 检测到系统: $MACHINE"
echo ""

# 检查 Python
echo "🔍 检查 Python..."
if ! command -v python3 &> /dev/null; then
    echo -e "${RED}❌ 未找到 Python 3${NC}"
    echo ""
    echo "请先安装 Python 3.8+:"
    echo "  macOS:   brew install python3"
    echo "  Ubuntu:  sudo apt install python3 python3-pip"
    exit 1
fi
PYTHON_VERSION=$(python3 --version | awk '{print $2}')
echo -e "${GREEN}✅ Python: $PYTHON_VERSION${NC}"

# 检查 Go
echo ""
echo "🔍 检查 Go..."
if ! command -v go &> /dev/null; then
    echo -e "${YELLOW}⚠️  未找到 Go，将跳过 MCP 编译${NC}"
    echo "如需自动发布功能，请安装 Go:"
    echo "  macOS:  brew install go"
    echo "  Linux:  https://go.dev/doc/install"
    HAS_GO=false
else
    GO_VERSION=$(go version | awk '{print $3}')
    echo -e "${GREEN}✅ Go: $GO_VERSION${NC}"
    HAS_GO=true
fi

# 克隆项目（如果还没有）
echo ""
if [ ! -f "tweet_to_xiaohongshu.py" ]; then
    echo "📥 克隆项目..."
    
    # 检查 git
    if ! command -v git &> /dev/null; then
        echo -e "${RED}❌ 未找到 git${NC}"
        echo "请先安装 git 或手动下载项目"
        exit 1
    fi
    
    # GitHub 仓库地址
    REPO_URL="https://github.com/dontbesilent12/tweet-to-xiaohongshu.git"
    
    echo "正在从 $REPO_URL 克隆..."
    git clone "$REPO_URL" tweet-to-xiaohongshu
    cd tweet-to-xiaohongshu
    echo -e "${GREEN}✅ 项目已克隆${NC}"
else
    echo -e "${GREEN}✅ 项目已存在${NC}"
fi

# 创建虚拟环境
echo ""
echo "📦 创建 Python 虚拟环境..."
if [ ! -d "venv" ]; then
    python3 -m venv venv
    echo -e "${GREEN}✅ 虚拟环境已创建${NC}"
else
    echo -e "${GREEN}✅ 虚拟环境已存在${NC}"
fi

# 激活虚拟环境
echo ""
echo "📥 安装 Python 依赖..."
source venv/bin/activate
pip install --upgrade pip -q
pip install -r requirements.txt -q
echo -e "${GREEN}✅ 依赖安装完成${NC}"

# 安装 Playwright 浏览器
echo ""
echo "🌐 安装 Playwright 浏览器（可能需要几分钟）..."
playwright install chromium
echo -e "${GREEN}✅ 浏览器安装完成${NC}"

# 创建配置文件
echo ""
echo "🔧 配置文件..."
if [ ! -f "config/api_config.json" ]; then
    if [ -f "config/api_config.json.example" ]; then
        cp config/api_config.json.example config/api_config.json
        echo -e "${GREEN}✅ 已创建配置文件${NC}"
    fi
else
    echo -e "${GREEN}✅ 配置文件已存在${NC}"
fi

# 编译小红书 MCP（如果有 Go）
if [ "$HAS_GO" = true ]; then
    echo ""
    echo "🔨 编译小红书 MCP..."
    
    if [ -d "xiaohongshu-mcp" ]; then
        cd xiaohongshu-mcp
        
        # 设置 Go 代理（国内用户）
        go env -w GOPROXY=https://goproxy.cn,direct 2>/dev/null || true
        
        # 编译 MCP 服务
        if [ ! -f "xiaohongshu-mcp" ]; then
            echo "正在编译 MCP 服务..."
            go build -o xiaohongshu-mcp . 2>&1 | tail -n 5
            echo -e "${GREEN}✅ MCP 服务编译完成${NC}"
        else
            echo -e "${GREEN}✅ MCP 服务已编译${NC}"
        fi
        
        # 编译登录工具
        if [ ! -f "xiaohongshu-login" ]; then
            echo "正在编译登录工具..."
            go build -o xiaohongshu-login cmd/login/main.go 2>&1 | tail -n 5
            echo -e "${GREEN}✅ 登录工具编译完成${NC}"
        else
            echo -e "${GREEN}✅ 登录工具已编译${NC}"
        fi
        
        cd ..
    fi
fi

echo ""
echo "============================================"
echo -e "${GREEN}✅ 安装完成！${NC}"
echo "============================================"
echo ""
echo "📝 下一步操作："
echo ""
echo "1️⃣  配置 OpenRouter API Key:"
echo "    编辑 config/api_config.json"
echo "    获取 API Key: ${YELLOW}https://openrouter.ai/${NC}"
echo ""
echo "2️⃣  登录小红书（如需发布功能）:"
echo "    cd xiaohongshu-mcp && ./xiaohongshu-login"
echo ""
echo "3️⃣  启动 MCP 服务（如需发布功能）:"
echo "    cd xiaohongshu-mcp && ./xiaohongshu-mcp &"
echo ""
echo "4️⃣  测试运行:"
echo "    source venv/bin/activate"
echo "    python tweet_to_xiaohongshu.py 'https://x.com/user/status/123'"
echo ""
echo "📖 详细文档: cat README.md"
echo "💡 查看帮助: python tweet_to_xiaohongshu.py --help"
echo ""
echo "============================================"
