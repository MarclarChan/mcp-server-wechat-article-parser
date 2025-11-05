from fastmcp.exceptions import ToolError

class WeChatArticleParserError(ToolError):
    """Base exception for WeChat Article Parser tool errors."""
    pass

class InvalidUrlError(WeChatArticleParserError):
    """Raised when the provided URL is invalid or not a WeChat article URL."""
    def __init__(self, message: str, suggestion: str = "请提供一个有效的微信公众号文章链接，例如：https://mp.weixin.qq.com/s/xxxxxxxxxxxxxxxxx"):
        super().__init__(message, suggestion)

class ArticleNotFoundError(WeChatArticleParserError):
    """Raised when the article cannot be found or accessed."""
    def __init__(self, message: str, suggestion: str = "确认文章链接是否正确，或尝试访问其他文章"):
        super().__init__(message, suggestion)

class ParsingError(WeChatArticleParserError):
    """Raised when the article content parsing fails."""
    def __init__(self, message: str, suggestion: str = "尝试重新解析，或检查文章链接是否仍然有效"):
        super().__init__(message, suggestion)

class RateLimitExceededError(WeChatArticleParserError):
    """Raised when rate limits are exceeded."""
    def __init__(self, message: str, suggestion: str = "稍后重试，或调整请求频率"):
        super().__init__(message, suggestion)

class UnknownError(WeChatArticleParserError):
    """Raised for unexpected errors."""
    def __init__(self, message: str, suggestion: str = "检查日志以获取更多详细信息，或联系管理员"):
        super().__init__(message, suggestion)

def handle_api_error(e: Exception) -> WeChatArticleParserError:
    """Handles various exceptions and converts them to appropriate MCP errors."""
    import httpx

    if isinstance(e, httpx.HTTPStatusError):
        if e.response.status_code == 404:
            return ArticleNotFoundError(f"文章未找到: {e.request.url}")
        elif e.response.status_code == 429:
            return RateLimitExceededError(f"请求频率过高: {e.request.url}")
        else:
            return UnknownError(f"HTTP 错误 {e.response.status_code}: {e.response.text}")
    elif isinstance(e, httpx.RequestError):
        return UnknownError(f"网络请求失败: {e}")
    else:
        return UnknownError(f"未知错误: {e}")