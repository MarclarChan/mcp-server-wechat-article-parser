import json
from typing import Any, Literal

CHARACTER_LIMIT = 25000 * 4  # ~25k tokens

def format_response(
    data: Any,
    format: Literal["json", "markdown"] = "json",
    detail: Literal["concise", "detailed"] = "concise"
) -> str:
    """
    格式化响应数据

    Args:
        data: 要格式化的数据
        format: 输出格式（json 或 markdown）
        detail: 详细级别（concise 或 detailed）

    Returns:
        格式化后的字符串
    """
    if format == "json":
        if detail == "concise":
            result = json.dumps(extract_concise_data(data), indent=2, ensure_ascii=False)
        else:
            result = json.dumps(data, indent=2, ensure_ascii=False)
    else:  # markdown
        if detail == "concise":
            result = format_markdown_concise(data)
        else:
            result = format_markdown_detailed(data)

    # 检查字符限制
    if len(result) > CHARACTER_LIMIT:
        result = truncate_response(result, CHARACTER_LIMIT)

    return result

def truncate_response(text: str, max_chars: int) -> str:
    """截断过长的响应"""
    truncated = text[:max_chars]
    return f"""{truncated}

... [Response truncated due to length]

To get complete info:
1. Use more specific filters
2. Request smaller batches
3. Use 'concise' detail level"""

def extract_concise_data(data: Any) -> Any:
    """从详细数据中提取精简数据"""
    concise_data = {
        "markdown_content": data.get("markdown_content", ""),
        "title": data.get("title", ""),
        "author": data.get("author", ""),
        "publish_date": data.get("publish_date", "")
    }
    return concise_data

def format_markdown_concise(data: Any) -> str:
    """格式化为精简 Markdown"""
    return f"""# {data.get("title", "无标题")}

**作者**: {data.get("author", "未知作者")}
**发布时间**: {data.get("publish_date", "未知发布时间")}

---

{data.get("markdown_content", "")}
"""

def format_markdown_detailed(data: Any) -> str:
    """格式化为详细 Markdown"""
    images_md = ""
    if data.get("images"):
        images_md = "\n\n### 图片\n"
        for img in data["images"]:
            images_md += f"- ![{img.get("alt", "")}]({img.get("src", "")})\n"

    videos_md = ""
    if data.get("videos"):
        videos_md = "\n\n### 视频\n"
        for video in data["videos"]:
            videos_md += f"- [{video.get("title", "")}]({video.get("src", "")})\n"

    return f"""# {data.get("title", "无标题")}

**作者**: {data.get("author", "未知作者")}
**发布时间**: {data.get("publish_date", "未知发布时间")}
**原始链接**: {data.get("original_url", "")}

---

{data.get("markdown_content", "")}
{images_md}{videos_md}
"""