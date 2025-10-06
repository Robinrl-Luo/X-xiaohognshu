# 📦 发布到 GitHub 指南

让其他人通过一条命令安装你的工具。

---

## 🚀 方案 1：GitHub + 一键安装（推荐）

### 步骤 1：上传到 GitHub

```bash
# 1. 在当前目录初始化 git
cd "/Users/dontbesilent/Documents/AI 编程/推文小红书自动发布 warp"
git init

# 2. 添加所有文件
git add .

# 3. 提交
git commit -m "Initial commit: 推文到小红书自动发布工具"

# 4. 在 GitHub 创建新仓库（通过网页或 gh CLI）
# 访问 https://github.com/new
# 仓库名建议：tweet-to-xiaohongshu

# 5. 关联远程仓库并推送
git remote add origin https://github.com/你的用户名/tweet-to-xiaohongshu.git
git branch -M main
git push -u origin main
```

### 步骤 2：修改 install.sh 中的仓库地址

编辑 `install.sh` 第 71 行：
```bash
REPO_URL="https://github.com/你的用户名/tweet-to-xiaohongshu.git"
```

改为你的实际仓库地址。

### 步骤 3：让别人一键安装

**其他人只需要运行：**

```bash
# 方式 1：通过 GitHub raw 链接
curl -fsSL https://raw.githubusercontent.com/你的用户名/tweet-to-xiaohongshu/main/install.sh | bash

# 方式 2：手动下载安装脚本
wget https://raw.githubusercontent.com/你的用户名/tweet-to-xiaohongshu/main/install.sh
chmod +x install.sh
./install.sh

# 方式 3：克隆后安装
git clone https://github.com/你的用户名/tweet-to-xiaohongshu.git
cd tweet-to-xiaohongshu
./install.sh
```

---

## 📝 README 中添加安装命令

在你的 README.md 开头添加：

```markdown
## 🚀 一键安装

```bash
curl -fsSL https://raw.githubusercontent.com/你的用户名/tweet-to-xiaohongshu/main/install.sh | bash
```

---

## 🔒 安全提示

**上传前检查清单：**

✅ **必须删除/排除的文件：**
- `config/api_config.json` - 包含你的 API Key
- `xiaohongshu-mcp/cookies/` - 包含你的登录信息
- `published_tweets/` - 你的发布内容
- `venv/` - Python 虚拟环境
- `*.log` - 日志文件

✅ **确保 `.gitignore` 已配置：**
```bash
cat .gitignore
```

应该包含：
```
# API Keys 和敏感配置
config/api_config.json
*.key
*.pem

# 发布的推文内容
published_tweets/

# 小红书 MCP
xiaohongshu-mcp/cookies/
xiaohongshu-mcp/*.log

# Python
venv/
__pycache__/
*.pyc
```

✅ **保留的模板文件：**
- `config/api_config.json.example` - 配置模板，不含真实 Key

---

## 📦 方案 2：打包为压缩文件

如果不想用 GitHub，可以打包发给别人：

```bash
# 1. 清理敏感文件
rm -f config/api_config.json
rm -rf xiaohongshu-mcp/cookies/
rm -rf published_tweets/
rm -rf venv/
rm -f xiaohongshu-mcp/*.log

# 2. 打包
cd ..
tar -czf tweet-to-xiaohongshu.tar.gz \
    "推文小红书自动发布 warp" \
    --exclude="推文小红书自动发布 warp/venv" \
    --exclude="推文小红书自动发布 warp/.git" \
    --exclude="推文小红书自动发布 warp/published_tweets" \
    --exclude="推文小红书自动发布 warp/xiaohongshu-mcp/cookies"

# 3. 发送 tweet-to-xiaohongshu.tar.gz 给别人

# 别人使用：
tar -xzf tweet-to-xiaohongshu.tar.gz
cd "推文小红书自动发布 warp"
./install.sh
```

---

## 🌐 方案 3：Docker 容器（高级）

创建 `Dockerfile`：

```dockerfile
FROM python:3.11-slim

# 安装依赖
RUN apt-get update && apt-get install -y \
    git wget curl \
    && rm -rf /var/lib/apt/lists/*

# 设置工作目录
WORKDIR /app

# 复制项目文件
COPY . .

# 安装 Python 依赖
RUN pip install --no-cache-dir -r requirements.txt
RUN playwright install chromium
RUN playwright install-deps chromium

# 暴露端口（如果需要）
EXPOSE 8080

# 入口
CMD ["python", "tweet_to_xiaohongshu.py", "--help"]
```

使用：
```bash
# 构建镜像
docker build -t tweet-to-xiaohongshu .

# 运行
docker run -v $(pwd)/config:/app/config \
    -v $(pwd)/published_tweets:/app/published_tweets \
    tweet-to-xiaohongshu python tweet_to_xiaohongshu.py "推文URL"
```

---

## ✅ 推荐方式

**最简单的分发方式：GitHub + 一键安装脚本**

1. 上传到 GitHub（免费、公开）
2. 别人只需一条命令：
   ```bash
   curl -fsSL https://raw.githubusercontent.com/你的用户名/tweet-to-xiaohongshu/main/install.sh | bash
   ```
3. 自动处理所有依赖安装
4. 方便更新和维护

---

## 📞 获取帮助

如果遇到问题：
1. 检查 `.gitignore` 是否正确
2. 确认敏感文件已删除
3. 测试安装脚本是否能正常运行
4. 查看 GitHub Actions 可以自动测试安装流程
