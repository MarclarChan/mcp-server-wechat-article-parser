from pydantic import BaseModel, Field, HttpUrl
from typing import Literal
from fastmcp import FastMCP

from mcp_server_wechat_article_parser.utils.api_client import fetch_and_parse_wechat_article
from mcp_server_wechat_article_parser.utils.formatters import format_response
from mcp_server_wechat_article_parser.utils.errors import WeChatArticleParserError, InvalidUrlError, ArticleNotFoundError, ParsingError, UnknownError

mcp = FastMCP("WeChat Article Parser MCP Server")

class ParseWechatArticleInput(BaseModel):
    """微信公众号文章解析工具的输入模型"""
    model_config = {"extra": "forbid"}

    article_url: HttpUrl = Field(
        description="要解析的微信公众号文章的URL。",
        examples=["https://mp.weixin.qq.com/s/example_article_id"]
    )

    format: Literal["json", "markdown"] = Field(
        default="markdown",
        description="响应的输出格式：'json' 或 'markdown'"
    )

    detail: Literal["concise", "detailed"] = Field(
        default="detailed",
        description="详细级别：'concise' 用于摘要，'detailed' 用于完整信息"
    )

@mcp.tool(
    annotations={
        "readOnlyHint": True,
        "idempotentHint": True,
        "openWorldHint": False
    }
)
async def parse_wechat_article(input: ParseWechatArticleInput) -> str:
    """
    解析微信公众号文章，提取其内容并以指定格式返回。

    使用此工具可以从微信公众号文章链接中获取文章的标题、作者、发布日期和正文内容。
    支持将内容格式化为 JSON 或 Markdown，并提供简洁或详细的输出。

    Args:
        article_url: 微信公众号文章的完整URL。
        format: 输出格式 - "json" 用于结构化数据，"markdown" 用于可读文本。
        detail: "concise" 返回摘要信息，"detailed" 返回所有可用信息，包括图片和视频链接。

    Returns:
        格式化后的文章内容字符串。

    Examples:
        parse_wechat_article(article_url="https://mp.weixin.qq.com/s/example_article_id", format="markdown", detail="detailed")
        parse_wechat_article(article_url="https://mp.weixin.qq.com/s/another_article_id", format="json", detail="concise")

    Error Handling:
        - InvalidUrlError: 提供的URL不是有效的微信公众号文章链接。
        - ArticleNotFoundError: 文章未找到或无法访问，可能已被删除或限制访问。
        - ParsingError: 文章内容解析失败，可能是页面结构发生变化或反爬机制。
        - UnknownError: 发生其他未知错误，请检查URL或稍后重试。
    """
    try:
        article_data = await fetch_and_parse_wechat_article(str(input.article_url))
        response = format_response(
            article_data,
            format=input.format,
            detail=input.detail
        )
        return response
    except (InvalidUrlError, ArticleNotFoundError, ParsingError, UnknownError) as e:
        raise WeChatArticleParserError(message=e.message, suggestion=e.suggestion)
    except Exception as e:
        raise WeChatArticleParserError(
            message=f"解析文章时发生意外错误: {str(e)}",
            suggestion="请检查URL是否正确，或联系支持人员。"
        )