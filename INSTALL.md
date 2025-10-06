# 安装和配置指南

完整的安装步骤，让其他人可以快速部署这个工具。

## 📋 前置要求

### 1. 系统要求
- **macOS** / **Linux** / **Windows**
- **Python 3.8+**
- **Go 1.19+**（用于小红书 MCP）

### 2. 账号要求
- **OpenRouter API Key**（用于 AI 标题生成）
- **小红书账号**（用于发布）

---

## 🚀 快速开始（5步完成）

### 步骤 1：克隆项目

```bash
# 如果有 Git 仓库
git clone <你的仓库地址>
cd 推文小红书自动发布

# 或者直接复制整个文件夹到目标电脑
```

### 步骤 2：安装 Python 依赖

```bash
# 创建虚拟环境
python3 -m venv venv

# 激活虚拟环境
# macOS/Linux:
source venv/bin/activate
# Windows:
# venv\Scripts\activate

# 安装依赖
pip install -r requirements.txt

# 安装 Playwright 浏览器
playwright install chromium
```

### 步骤 3：配置 OpenRouter API Key

**方式 1：编辑配置文件（推荐）**

编辑 `config/api_config.json`：
```json
{
  "openrouter": {
    "api_key": "你的-OpenRouter-API-Key",
    "base_url": "https://openrouter.ai/api/v1",
    "model": "anthropic/claude-sonnet-4.5"
  }
}
```

**方式 2：环境变量**

```bash
# macOS/Linux
export OPENROUTER_API_KEY="你的-OpenRouter-API-Key"

# Windows (CMD)
set OPENROUTER_API_KEY=你的-OpenRouter-API-Key

# Windows (PowerShell)
$env:OPENROUTER_API_KEY="你的-OpenRouter-API-Key"
```

**获取 OpenRouter API Key：**
1. 访问 https://openrouter.ai/
2. 注册/登录账号
3. 进入 Settings → API Keys
4. 创建新的 API Key

### 步骤 4：配置小红书 MCP

```bash
# 进入 MCP 目录
cd xiaohongshu-mcp

# 编译 MCP 服务
go build -o xiaohongshu-mcp .

# 编译登录工具
go build -o xiaohongshu-login cmd/login/main.go

# 登录小红书（会打开浏览器扫码）
./xiaohongshu-login

# 启动 MCP 服务（后台运行）
nohup ./xiaohongshu-mcp > mcp.log 2>&1 &

# 返回项目根目录
cd ..
```

### 步骤 5：测试运行

```bash
# 测试截图功能（不发布）
python tweet_to_xiaohongshu.py "https://x.com/user/status/123456789"

# 测试发布功能
python tweet_to_xiaohongshu.py "https://x.com/user/status/123456789" --publish
```

---

## 📝 详细配置说明

### OpenRouter API Key 配置

#### 配置文件位置
```
config/api_config.json
```

#### 配置文件格式
```json
{
  "openrouter": {
    "api_key": "sk-or-v1-xxxxxxxxxxxxxxxx",
    "base_url": "https://openrouter.ai/api/v1",
    "model": "anthropic/claude-sonnet-4.5"
  }
}
```

#### 支持的模型
- `anthropic/claude-sonnet-4.5` (推荐)
- `anthropic/claude-3.5-sonnet`
- `openai/gpt-4-turbo`
- 其他 OpenRouter 支持的模型

#### 成本估算
- Claude 4.5 Sonnet: ~$0.003 per request
- 每次生成标题约消耗 0.003 美元
- 充值 $5 可以使用约 1600+ 次

---

## 🔧 系统提示词配置（可选）

如果想修改 AI 生成标题的风格，可以编辑：
```
config/system_prompt.txt
```

---

## 🐛 常见问题

### Q1: 提示 "OpenRouter API Key 未配置"
**解决方法：**
1. 检查 `config/api_config.json` 文件是否存在
2. 确认 `api_key` 字段已填写
3. 确认 JSON 格式正确（没有多余的逗号、括号）

### Q2: Playwright 浏览器下载失败
**解决方法：**
```bash
# 设置国内镜像
export PLAYWRIGHT_DOWNLOAD_HOST=https://playwright.azureedge.net

# 重新安装
playwright install chromium
```

### Q3: 小红书 MCP 编译失败
**解决方法：**
```bash
# 设置 Go 国内代理
go env -w GOPROXY=https://goproxy.cn,direct

# 重新编译
cd xiaohongshu-mcp
go build -o xiaohongshu-mcp .
```

### Q4: 小红书登录失效
**解决方法：**
```bash
cd xiaohongshu-mcp
./xiaohongshu-login
```
重新扫码登录即可。

### Q5: Windows 上运行失败
**解决方法：**
- 确保安装了 Python 3.8+
- 使用 PowerShell 或 CMD 运行
- 路径中避免中文字符
- 参考 `xiaohongshu-mcp/docs/windows_guide.md`

---

## 📦 完整的目录结构

```
推文小红书自动发布 warp/
├── README.md                      # 使用文档
├── INSTALL.md                     # 安装指南（本文件）
├── tweet_to_xiaohongshu.py       # 主程序
├── requirements.txt               # Python 依赖
├── .gitignore                     # Git 忽略配置
├── config/
│   ├── api_config.json           # API 配置（需要配置）
│   └── system_prompt.txt         # AI 提示词
├── published_tweets/              # 发布内容存储
├── venv/                          # Python 虚拟环境
└── xiaohongshu-mcp/              # 小红书 MCP 服务
    ├── xiaohongshu-mcp           # MCP 主程序
    ├── xiaohongshu-login         # 登录工具
    └── cookies/                   # 登录凭证
```

---

## 🔒 安全提示

1. **不要提交 API Key 到 Git**
   - `config/api_config.json` 已在 `.gitignore` 中
   - 不要分享包含 API Key 的配置文件

2. **保护小红书登录凭证**
   - `xiaohongshu-mcp/cookies/` 包含登录信息
   - 不要分享给他人

3. **API Key 泄露处理**
   - 立即在 OpenRouter 控制台撤销旧 Key
   - 生成新的 API Key
   - 更新配置文件

---

## 💡 使用技巧

### 批量处理推文
```bash
# 创建一个包含多个推文 URL 的文件
cat urls.txt
https://x.com/user/status/111
https://x.com/user/status/222
https://x.com/user/status/333

# 批量处理
while read url; do
    python tweet_to_xiaohongshu.py "$url"
done < urls.txt
```

### 自动发布
```bash
# 添加 --publish 参数
while read url; do
    python tweet_to_xiaohongshu.py "$url" --publish
    sleep 5  # 等待 5 秒，避免频率过快
done < urls.txt
```

---

## 📞 获取帮助

运行以下命令查看所有参数：
```bash
python tweet_to_xiaohongshu.py --help
```

查看 MCP 日志：
```bash
tail -f xiaohongshu-mcp/mcp.log
```

---

## ✅ 检查清单

安装完成后，确认以下事项：

- [ ] Python 虚拟环境已创建并激活
- [ ] 所有 Python 依赖已安装
- [ ] Playwright 浏览器已安装
- [ ] OpenRouter API Key 已配置
- [ ] 小红书已登录成功
- [ ] MCP 服务正在运行
- [ ] 测试运行成功

全部完成后，就可以开始使用了！🎉
