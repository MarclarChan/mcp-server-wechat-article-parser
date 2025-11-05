import httpx
from bs4 import BeautifulSoup
from markdownify import markdownify as md
import re
import os
from typing import Any, Dict, Optional

from mcp_server_wechat_article_parser.utils.errors import InvalidUrlError, ArticleNotFoundError, ParsingError, UnknownError, handle_api_error

API_BASE_URL = "https://api.example.com"
API_TOKEN = os.getenv("API_TOKEN")

async def make_api_request(
    endpoint: str,
    method: str = "GET",
    params: Optional[Dict[str, Any]] = None,
    data: Optional[Dict[str, Any]] = None
) -> Dict[str, Any]:
    """
    发起 API 请求的通用函数

    Args:
        endpoint: API 端点路径
        method: HTTP 方法
        params: URL 参数
        data: 请求体数据

    Returns:
        API 响应数据

    Raises:
        MCPError: 当 API 请求失败时
    """
    headers = {"Authorization": f"Bearer {API_TOKEN}"}
    url = f"{API_BASE_URL}/{endpoint}"

    async with httpx.AsyncClient() as client:
        try:
            response = await client.request(
                method, url,
                headers=headers,
                params=params,
                json=data,
                timeout=30.0
            )
            response.raise_for_status()
            return response.json()
        except httpx.HTTPError as e:
            from .errors import handle_api_error
            raise handle_api_error(e)

async def fetch_and_parse_wechat_article(
    article_url: str
) -> Dict[str, Any]:
    """
    抓取微信公众号文章并解析其内容，转换为 Markdown 格式。

    Args:
        article_url: 微信公众号文章的 URL。

    Returns:
        包含文章标题、作者、发布时间、Markdown 内容、图片和视频链接的字典。

    Raises:
        InvalidUrlError: URL 无效或不是微信公众号文章链接。
        ArticleNotFoundError: 文章未找到或无法访问。
        ParsingError: 文章内容解析失败。
        UnknownError: 其他未知错误。
    """
    if not re.match(r"^https://mp\.weixin\.qq\.com/s/", article_url):
        raise InvalidUrlError("提供的URL不是有效的微信公众号文章链接。")

    headers = {
        "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36"
    }

    try:
        async with httpx.AsyncClient() as client:
            response = await client.get(article_url, headers=headers, follow_redirects=True, timeout=30.0)
            response.raise_for_status()
    except httpx.HTTPStatusError as e:
        raise handle_api_error(e)
    except httpx.RequestError as e:
        raise UnknownError(f"网络请求失败: {e}")
    except Exception as e:
        raise UnknownError(f"获取文章时发生未知错误: {e}")

    soup = BeautifulSoup(response.text, 'lxml')

    try:
        title_tag = soup.find('h2', class_='rich_media_title')
        title = title_tag.get_text(strip=True) if title_tag else '无标题'

        author_tag = soup.find('a', class_='rich_media_meta_text')
        author = author_tag.get_text(strip=True) if author_tag else '未知作者'

        publish_time_tag = soup.find('em', id='publish_time')
        publish_time = publish_time_tag.get_text(strip=True) if publish_time_tag else '未知发布时间'

        content_div = soup.find('div', class_='rich_media_content')
        if not content_div:
            raise ParsingError("未能找到文章内容区域。")

        # 提取图片和视频
        images = []
        for img_tag in content_div.find_all('img'):
            if 'data-src' in img_tag.attrs:
                images.append({"src": img_tag['data-src'], "alt": img_tag.get('data-alt', '')})
            elif 'src' in img_tag.attrs:
                images.append({"src": img_tag['src'], "alt": img_tag.get('alt', '')})

        videos = []
        for video_tag in content_div.find_all('video'):
            if 'src' in video_tag.attrs:
                videos.append({"src": video_tag['src'], "title": video_tag.get('title', '')})

        # 将 HTML 内容转换为 Markdown
        # 移除一些不必要的标签，以获得更干净的 Markdown
        for script_tag in content_div.find_all('script'):
            script_tag.decompose()
        for style_tag in content_div.find_all('style'):
            style_tag.decompose()

        markdown_content = md(str(content_div), heading_style="ATX")

        return {
            "title": title,
            "author": author,
            "publish_date": publish_time,
            "markdown_content": markdown_content,
            "original_url": article_url,
            "images": images,
            "videos": videos
        }
    except Exception as e:
        raise ParsingError(f"解析文章内容时发生错误: {e}")