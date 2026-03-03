#!/usr/bin/env python3
"""
推文到小红书自动发布工具

功能：
1. 截取推文生成 3:4 比例图片
2. 提取推文文字内容
3. 自动发布到小红书

使用：
    python tweet_to_xiaohongshu.py "推文URL"
"""

import argparse
import sys
import re
import asyncio
import subprocess
import json
import os
from pathlib import Path
from urllib.parse import urlparse
from playwright.async_api import async_playwright
from PIL import Image
from openai import OpenAI


def load_config():
    """加载 API 配置"""
    config_path = Path(__file__).parent / "config" / "api_config.json"
    try:
        with open(config_path, 'r', encoding='utf-8') as f:
            return json.load(f)
    except FileNotFoundError:
        print(f"⚠️ 配置文件不存在: {config_path}")
        return None
    except json.JSONDecodeError as e:
        print(f"⚠️ 配置文件格式错误: {e}")
        return None


def load_system_prompt():
    """加载系统提示词"""
    prompt_path = Path(__file__).parent / "config" / "system_prompt.txt"
    try:
        with open(prompt_path, 'r', encoding='utf-8') as f:
            return f.read().strip()
    except FileNotFoundError:
        print(f"⚠️ 系统提示词文件不存在: {prompt_path}")
        return None


def generate_xiaohongshu_title(tweet_content: str, config: dict = None, system_prompt: str = None) -> str:
    """
    使用 AI 生成小红书标题
    
    Args:
        tweet_content: 推文正文内容
        config: API 配置
        system_prompt: 系统提示词
    
    Returns:
        生成的标题（不超过20字）
    """
    try:
        # 加载配置
        if config is None:
            config = load_config()
        if config is None:
            return None
        
        if system_prompt is None:
            system_prompt = load_system_prompt()
        if system_prompt is None:
            return None
        
        openrouter_config = config.get('openrouter', {})
        api_key = openrouter_config.get('api_key')
        base_url = openrouter_config.get('base_url')
        model = openrouter_config.get('model')
        
        if not api_key:
            print("⚠️ API Key 未配置")
            return None
        
        # 创建 OpenAI 客户端（OpenRouter 兼容 OpenAI API）
        proxy_server = config.get('proxy', {}).get('server', '')
        if proxy_server:
            import httpx
            http_client = httpx.Client(proxy=proxy_server)
            client = OpenAI(api_key=api_key, base_url=base_url, http_client=http_client)
        else:
            client = OpenAI(api_key=api_key, base_url=base_url)
        
        print(f"🤖 正在调用 {model} 生成标题...")
        
        # 调用 API
        response = client.chat.completions.create(
            model=model,
            messages=[
                {"role": "system", "content": system_prompt},
                {"role": "user", "content": tweet_content}
            ],
            temperature=0.7,
            max_tokens=100
        )
        
        title = response.choices[0].message.content.strip()
        
        # 确保标题不超过20字
        if len(title) > 20:
            print(f"⚠️ AI 生成的标题超过20字，自动截断: {title}")
            title = title[:20]
        
        return title
        
    except Exception as e:
        print(f"❌ AI 标题生成失败: {e}")
        import traceback
        traceback.print_exc()
        return None


async def capture_tweet_with_text(url: str, output_dir: str = ".", config: dict = None):
    """
    截取推文并提取文字内容
    
    Returns:
        tuple: (image_path, tweet_text, tweet_id)
    """
    async with async_playwright() as p:
        print("🚀 启动浏览器...")
        browser = await p.chromium.launch(
            headless=False,
            args=['--disable-blink-features=AutomationControlled']
        )

        proxy_settings = None
        if config:
            proxy_server = config.get('proxy', {}).get('server', '')
            if proxy_server:
                proxy_settings = {"server": proxy_server}
                print(f"🌐 使用代理: {proxy_server}")

        context = await browser.new_context(
            viewport={'width': 450, 'height': 1500},
            device_scale_factor=2,
            user_agent='Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36',
            locale='zh-CN',
            proxy=proxy_settings,
        )
        
        page = await context.new_page()
        
        try:
            print(f"📄 访问推文: {url}")
            await page.goto(url, wait_until='domcontentloaded', timeout=60000)
            await page.wait_for_timeout(2000)
            
            # 等待推文加载
            print("⏳ 等待推文加载...")
            selectors = [
                'article[data-testid="tweet"]',
                'article[role="article"]',
                'article'
            ]
            
            tweet_element = None
            for selector in selectors:
                try:
                    await page.wait_for_selector(selector, timeout=10000)
                    tweet_element = await page.query_selector(selector)
                    if tweet_element:
                        print(f"✅ 找到推文元素")
                        break
                except:
                    continue
            
            if not tweet_element:
                print("❌ 未找到推文元素")
                return None, None, None
            
            # 等待图片加载
            print("🖼️ 等待图片加载...")
            try:
                await page.wait_for_load_state('networkidle', timeout=15000)
                await page.wait_for_selector('img[src*="pbs.twimg.com"]', timeout=10000)
                await page.wait_for_timeout(2000)
                print("✅ 图片加载完成")
            except:
                print("⚠️ 图片加载超时")
            
            # 提取推文文字内容
            print("📝 提取推文文字...")
            tweet_text = await page.evaluate("""() => {
                const article = document.querySelector('article');
                if (!article) return '';
                
                const textElement = article.querySelector('[data-testid="tweetText"]');
                if (!textElement) return '';
                
                return textElement.innerText || textElement.textContent || '';
            }""")
            
            if tweet_text:
                print(f"✅ 提取到文字: {tweet_text[:50]}...")
            else:
                print("⚠️ 未提取到文字内容")
            
            # 隐藏登录横幅
            print("🧹 清理页面...")
            await page.evaluate("""() => {
                const body = document.querySelector('body');
                if (body) {
                    const directChildren = body.children;
                    for (let i = 0; i < directChildren.length; i++) {
                        const child = directChildren[i];
                        if (child.tagName === 'DIV') {
                            const loginLink = child.querySelector('a[href="/login"]');
                            if (loginLink) {
                                child.style.display = 'none';
                            }
                        }
                    }
                }
            }""")
            
            await page.wait_for_timeout(500)
            
            # 提取推文ID
            path = urlparse(url).path
            match = re.search(r'/status/(\d+)', path)
            tweet_id = match.group(1) if match else "unknown"
            
            # 隐藏回复按钮
            tweet_element = await page.query_selector(selectors[0]) or tweet_element
            
            await page.evaluate("""() => {
                const article = document.querySelector('article');
                if (!article) return;
                
                const buttons = Array.from(article.querySelectorAll('[role="button"]'));
                for (const button of buttons) {
                    const text = button.innerText || button.textContent || '';
                    if (/查看.*回复/.test(text.trim()) || /Show.*repl/i.test(text.trim())) {
                        button.remove();
                    }
                }
            }""")
            
            await page.wait_for_timeout(800)
            
            # 截图
            print("📸 正在截图...")
            temp_filepath = f"{output_dir}/temp_tweet_{tweet_id}.png"
            await tweet_element.screenshot(path=temp_filepath)
            
            # 后处理达到 3:4 比例
            print("🎨 处理图片比例...")
            img = Image.open(temp_filepath)
            orig_width, orig_height = img.size
            
            target_ratio = 3 / 4
            current_ratio = orig_width / orig_height
            
            filepath = f"{output_dir}/tweet_{tweet_id}.png"
            
            if abs(current_ratio - target_ratio) < 0.01:
                img.save(filepath)
            elif current_ratio > target_ratio:
                # 短推文：上下白边
                target_height = int(orig_width / target_ratio)
                padding = (target_height - orig_height) // 2
                new_img = Image.new('RGB', (orig_width, target_height), 'white')
                new_img.paste(img, (0, padding))
                new_img.save(filepath)
            else:
                # 长推文：左右白边
                target_width = int(orig_height * target_ratio)
                padding = (target_width - orig_width) // 2
                new_img = Image.new('RGB', (target_width, orig_height), 'white')
                new_img.paste(img, (padding, 0))
                new_img.save(filepath)
            
            # 删除临时文件
            Path(temp_filepath).unlink(missing_ok=True)
            
            print(f"✅ 截图保存: {filepath}")
            
            # 保存文字内容到文件（末尾添加标签）
            text_filepath = f"{output_dir}/tweet_{tweet_id}.txt"
            content_with_tags = tweet_text or "无文字内容"
            # 在正文末尾添加标签
            content_with_tags += "\n\n#知识 #分享 #干货"
            with open(text_filepath, 'w', encoding='utf-8') as f:
                f.write(content_with_tags)
            print(f"✅ 文字保存: {text_filepath}")
            
            return filepath, tweet_text, tweet_id
            
        finally:
            await browser.close()


def publish_to_xiaohongshu(image_path: str, content: str, title: str = None, output_folder: str = "."):
    """
    发布到小红书
    
    Args:
        image_path: 图片路径
        content: 正文内容
        title: 标题（如果为空则从内容截取）
        output_folder: 输出文件夹路径
    """
    print("\n" + "="*50)
    print("📱 准备发布到小红书...")
    print("="*50)
    
    # 如果没有标题，从内容中提取前20个字作为标题（小红书要求不超过20字）
    if not title:
        title = content[:20] if len(content) <= 20 else content[:17] + "..."
    
    print(f"📌 标题: {title}")
    print(f"📝 正文: {content[:50]}...")
    print(f"🖼️ 图片: {image_path}")
    
    # 确保图片路径是绝对路径
    abs_image_path = str(Path(image_path).resolve())
    
    try:
        import requests

        # REST API 基础 URL
        api_base = "http://localhost:18060"

        # 对本地 MCP 服务不走代理
        session = requests.Session()
        session.trust_env = False
        
        # 1. 检查登录状态
        print("\n🔍 检查登录状态...")
        
        response = session.get(f"{api_base}/api/v1/login/status", timeout=60)
        result = response.json()
        
        if not result.get('success'):
            print(f"⚠️ 登录状态检查失败: {result.get('error', '未知错误')}")
            print("\n💡 提示：请先运行登录工具")
            print("   cd xiaohongshu-mcp && ./xiaohongshu-login")
            return False
        
        if not result.get('data', {}).get('is_logged_in'):
            print("⚠️ 未登录")
            print("\n💡 提示：请先运行登录工具")
            print("   cd xiaohongshu-mcp && ./xiaohongshu-login")
            return False
        
        username = result.get('data', {}).get('username', '未知')
        print(f"✅ 已登录，用户: {username}")
        
        # 2. 发布内容
        print("\n📤 正在发布到小红书...")
        
        publish_payload = {
            "title": title,
            "content": content,
            "images": [abs_image_path],
            "tags": []
        }
        
        response = session.post(
            f"{api_base}/api/v1/publish",
            json=publish_payload,
            timeout=300  # 发布可能需要较长时间
        )
        result = response.json()
        
        if not result.get('success'):
            error_msg = result.get('error', '未知错误')
            print(f"❌ 发布失败: {error_msg}")
            if 'details' in result:
                print(f"   详情: {result['details']}")
            return False
        
        print("✅ 发布成功！")
        
        data = result.get('data', {})
        if 'post_id' in data:
            print(f"🆔 笔记 ID: {data['post_id']}")
        if 'status' in data:
            print(f"📝 状态: {data['status']}")
        
        return True
            
    except requests.exceptions.ConnectionError:
        print("❌ 无法连接到 MCP 服务")
        print("\n💡 提示：请先启动 MCP 服务")
        print("   cd xiaohongshu-mcp && ./xiaohongshu-mcp")
        return False
    except Exception as e:
        print(f"❌ 发布过程出错: {e}")
        import traceback
        traceback.print_exc()
        return False


def validate_tweet_url(url: str) -> bool:
    """
    验证是否为有效的推文 URL
    
    Args:
        url: 要验证的 URL
    
    Returns:
        bool: 是否为有效的推文链接
    """
    import re
    # 匹配 Twitter/X 的推文 URL 格式
    patterns = [
        r'https?://(www\.)?(twitter\.com|x\.com)/[^/]+/status/\d+',
    ]
    
    for pattern in patterns:
        if re.match(pattern, url):
            return True
    return False


async def main():
    parser = argparse.ArgumentParser(
        description="推文到小红书自动发布工具",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
示例:
  # 只截图，不发布
  python tweet_to_xiaohongshu.py "https://x.com/user/status/123456789"
  
  # 截图并发布到小红书
  python tweet_to_xiaohongshu.py "https://x.com/user/status/123456789" --publish
  
  # 自定义标题
  python tweet_to_xiaohongshu.py "https://x.com/user/status/123456789" --title "自定义标题" --publish
        """
    )
    parser.add_argument("url", type=str, help="推文的完整 URL（必须）")
    parser.add_argument("-o", "--output-dir", type=str, default=".", help="输出目录")
    parser.add_argument("--title", type=str, help="小红书标题（可选，默认使用 AI 生成）")
    parser.add_argument("--publish", action="store_true", help="发布到小红书（默认不发布）")
    
    args = parser.parse_args()
    
    # 验证 URL
    if not validate_tweet_url(args.url):
        print("❌ 错误：提供的 URL 不是有效的推文链接")
        print("\n✅ 正确的格式示例：")
        print("   https://x.com/username/status/1234567890")
        print("   https://twitter.com/username/status/1234567890")
        print("\n💡 请确保：")
        print("   1. URL 以 https:// 开头")
        print("   2. 包含 /status/ 和推文 ID")
        print("   3. 是完整的推文链接")
        return 1
    
    print("🎯 推文到小红书自动发布工具")
    print("="*50)

    # 加载配置
    config = load_config()

    # 步骤1: 截取推文（临时保存）
    print("📸 步骤1: 截取推文...")
    temp_image, tweet_text, tweet_id = await capture_tweet_with_text(args.url, ".", config)
    
    if not temp_image or not tweet_text:
        print("❌ 无法获取推文内容")
        return 1
    
    print(f"✅ 推文内容: {tweet_text[:50]}...")
    
    # 步面2: 生成小红书标题（先生成标题，用于文件夹命名）
    print("\n🤖 步面2: 生成小红书标题...")
    print("="*50)
    
    xiaohongshu_title = args.title
    if not xiaohongshu_title:
        xiaohongshu_title = generate_xiaohongshu_title(tweet_text, config)
        
        if xiaohongshu_title:
            print(f"✅ AI 生成标题: {xiaohongshu_title} ({len(xiaohongshu_title)}字)")
        else:
            print("⚠️ AI 标题生成失败，使用默认标题")
            # 使用默认标题（前17字 + ...）
            xiaohongshu_title = tweet_text[:17] + "..." if len(tweet_text) > 17 else tweet_text
    else:
        print(f"✅ 使用指定标题: {xiaohongshu_title}")
    
    print()
    
    # 步面3: 创建以 AI 标题命名的文件夹
    print("📁 步面3: 创建输出文件夹...")
    import re
    import shutil
    
    # 创建 published_tweets 目录（如果不存在）
    base_output_dir = Path(args.output_dir) / "published_tweets"
    base_output_dir.mkdir(parents=True, exist_ok=True)
    
    # 使用 AI 生成的标题作为文件夹名
    folder_name = xiaohongshu_title.strip()
    # 移除不合法的文件名字符
    folder_name = re.sub(r'[\\/*?:"<>|]', '', folder_name)
    output_folder = base_output_dir / folder_name
    output_folder.mkdir(parents=True, exist_ok=True)
    
    print(f"✅ 文件夹: {output_folder}")
    
    # 移动文件到目标文件夹
    final_image = output_folder / Path(temp_image).name
    final_text = output_folder / f"tweet_{tweet_id}.txt"
    
    shutil.move(temp_image, final_image)
    shutil.move(f"./tweet_{tweet_id}.txt", final_text)
    
    image_path = str(final_image)
    
    print(f"✅ 文件已移动到目标文件夹")
    
    if not image_path:
        print("❌ 截图失败")
        return 1
    
    print("\n" + "="*50)
    print("✅ 步面3完成: 文件已保存")
    print("="*50)
    print(f"📁 文件夹: {output_folder}")
    print(f"🎯 标题: {xiaohongshu_title}")
    print(f"🖼️ 图片: {Path(image_path).name}")
    print(f"📝 文字: {Path(image_path).stem}.txt")
    print(f"💬 内容预览: {tweet_text[:50]}..." if tweet_text else "💬 内容: 无文字")
    print()
    
    # 步面4: 发布到小红书
    if args.publish:
        print("📤 步面4: 发布到小红书...")
        print("="*50)
        
        # 读取 txt 文件内容（已包含标签）
        text_file = output_folder / f"tweet_{tweet_id}.txt"
        try:
            with open(text_file, 'r', encoding='utf-8') as f:
                content_with_tags = f.read()
        except:
            # 如果读取失败，使用原始文本 + 标签
            content_with_tags = (tweet_text or "分享一条推文") + "\n\n#知识 #分享 #干货"
        
        publish_to_xiaohongshu(
            image_path=image_path,
            content=content_with_tags,
            title=xiaohongshu_title,
            output_folder=str(output_folder)
        )
    else:
        print("\n⏭️ 跳过发布（默认不发布，使用 --publish 参数可发布）")
    
    print("\n" + "="*50)
    print("🎉 任务完成！")
    print("="*50)
    
    return 0


if __name__ == "__main__":
    exit_code = asyncio.run(main())
    sys.exit(exit_code)
