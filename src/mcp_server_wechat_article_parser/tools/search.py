from fastmcp import FastMCP
from pydantic import BaseModel, Field
from typing import Literal, Optional

from ..utils.api_client import fetch_and_parse_wechat_article
from ..utils.formatters import format_response
from ..utils.errors import WeChatArticleParserError

class ToolInput(BaseModel):
    """工具输入模型"""
    model_config = {"extra": "forbid"}

    article_url: str = Field(
        description="URL of the WeChat article to parse. Example: 'https://mp.weixin.qq.com/s/xxxxxxxxxxxxxxxxx'",
        min_length=1,
        examples=["https://mp.weixin.qq.com/s/xxxxxxxxxxxxxxxxx"]
    )

    format: Literal["json", "markdown"] = Field(
        default="json",
        description="Response format: 'json' for structured data, 'markdown' for readable text"
    )

    detail: Literal["concise", "detailed"] = Field(
        default="concise",
        description="Detail level: 'concise' for summary, 'detailed' for full info"
    )

mcp = FastMCP("WeChat Article Parser MCP Server")

@mcp.tool(
    annotations={
        "readOnlyHint": True,
        "idempotentHint": True,
        "openWorldHint": False # Changed to False as it's specific to WeChat articles
    }
)
async def parse_wechat_article(input: ToolInput) -> str:
    """
    Parses a WeChat article from its URL and returns its content.

    Use this tool to extract information from a specific WeChat article.

    Args:
        article_url: The URL of the WeChat article to parse.
        format: Output format - "json" for structured data, "markdown" for readable text
        detail: "concise" returns summary, "detailed" returns full information

    Returns:
        Formatted content of the WeChat article.

    Examples:
        parse_wechat_article(article_url="https://mp.weixin.qq.com/s/xxxxxxxxxxxxxxxxx", format="json", detail="concise")
        parse_wechat_article(article_url="https://mp.weixin.qq.com/s/xxxxxxxxxxxxxxxxx", format="markdown", detail="detailed")

    Error Handling:
        - Invalid URL: Provide a valid WeChat article URL.
        - Article not found: The article might have been deleted or the URL is incorrect.
        - Parsing error: The structure of the article might have changed, or there's an issue with parsing.
        - Rate limited: Wait before retry (see error message for duration)
        - Unknown error: An unexpected error occurred.
    """
    try:
        # 1. 使用 API client 获取数据
        data = await fetch_and_parse_wechat_article(
            article_url=input.article_url
        )

        # 2. 格式化响应
        response = format_response(
            data,
            format=input.format,
            detail=input.detail
        )

        return response

    except WeChatArticleParserError:
        # WeChatArticleParserError 已经包含可操作的建议，直接抛出
        raise
    except Exception as e:
        # 其他异常转换为 WeChatArticleParserError
        raise WeChatArticleParserError(
            message=f"Unexpected error: {str(e)}",
            suggestion="Please report this error if it persists"
        )