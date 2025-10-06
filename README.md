# 推文到小红书自动发布工具

一键将 Twitter/X 推文转换为小红书笔记，支持 AI 智能标题生成。

## 🚀 一键安装

```bash
curl -fsSL https://raw.githubusercontent.com/dontbesilent12/tweet-to-xiaohongshu/main/install.sh | bash
```

或手动安装：

```bash
git clone https://github.com/dontbesilent12/tweet-to-xiaohongshu.git
cd tweet-to-xiaohongshu
./install.sh
```

**配置 API Key**：编辑 `config/api_config.json`，填入 OpenRouter API Key

📚 **详细文档**：[INSTALL.md](INSTALL.md)

## ⚠️ 重要规则

### 1. 必须提供推文链接
- ❌ **不能运行**：没有提供推文链接
- ✅ **可以运行**：提供了有效的推文链接

### 2. 默认不发布
- 默认只截图和生成内容，**不会自动发布到小红书**
- 必须明确使用 `--publish` 参数才会发布

## 📋 使用方法

### 基本用法（只截图，不发布）
```bash
python tweet_to_xiaohongshu.py "推文URL"
```

### 截图并发布到小红书
```bash
python tweet_to_xiaohongshu.py "推文URL" --publish
```

### 自定义标题
```bash
python tweet_to_xiaohongshu.py "推文URL" --title "自定义标题" --publish
```

## 🔗 有效的推文链接格式

✅ 正确格式：
- `https://x.com/username/status/1234567890`
- `https://twitter.com/username/status/1234567890`
- `https://www.x.com/username/status/1234567890`

❌ 错误格式：
- `https://x.com/username` （缺少 status）
- `x.com/username/status/123` （缺少 https://）
- 任何其他非推文的链接

## 📁 输出结构

```
published_tweets/
└── AI生成的标题/                    ← 文件夹名是 AI 生成的小红书标题
    ├── tweet_123456789.png        ← 3:4 比例截图
    └── tweet_123456789.txt        ← 正文+标签
```

## 🤖 AI 标题生成

- 使用 Claude 4.5 Sonnet 自动生成小红书标题
- 严格限制在 20 字以内
- 抓取推文核心观点，适合小红书风格

## 🏷️ 自动添加标签

在正文末尾自动添加：
```
#知识 #分享 #干货
```

## 📝 参数说明

| 参数 | 必需 | 说明 |
|------|------|------|
| `url` | ✅ 是 | 推文的完整 URL |
| `--publish` | ❌ 否 | 发布到小红书（默认不发布） |
| `--title` | ❌ 否 | 自定义标题（不使用 AI 生成） |
| `-o, --output-dir` | ❌ 否 | 输出目录（默认当前目录） |

## 💡 使用示例

### 场景1：快速预览，不发布
```bash
python tweet_to_xiaohongshu.py "https://x.com/user/status/123"
```
结果：生成截图和文本文件，不发布

### 场景2：确认后发布
```bash
# 第一步：先生成预览
python tweet_to_xiaohongshu.py "https://x.com/user/status/123"

# 第二步：检查生成的内容
cat "published_tweets/AI生成的标题/tweet_123.txt"

# 第三步：确认后发布
python tweet_to_xiaohongshu.py "https://x.com/user/status/123" --publish
```

### 场景3：一键发布
```bash
python tweet_to_xiaohongshu.py "https://x.com/user/status/123" --publish
```

## 🎯 工作流程

1. **验证链接** → 检查是否为有效推文 URL
2. **截取推文** → 生成 3:4 比例截图
3. **AI 生成标题** → Claude 分析推文生成标题
4. **创建文件夹** → 以标题命名的文件夹
5. **保存内容** → 图片 + 文本（含标签）
6. **发布（可选）** → 使用 `--publish` 参数时发布

---

## 🙏 致谢

本项目使用了以下开源项目：

- [xiaohongshu-mcp](https://github.com/xpzouying/xiaohongshu-mcp) - 小红书 MCP 服务，由 [@xpzouying](https://github.com/xpzouying) 开发
- [Playwright](https://playwright.dev/) - 浏览器自动化工具
- [OpenRouter](https://openrouter.ai/) - AI API 聚合平台
