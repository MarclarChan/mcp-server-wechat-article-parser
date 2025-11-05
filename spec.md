# WeChat Official Account Article Parsing MCP Specification

## 1. 服务器概述

**名称**: WeChat Article Parser MCP Server
**描述**: 一个用于解析微信公众号文章并将其内容导出为 Markdown 格式的 MCP 服务器。
**目标**: 提供一个可靠、高效的工具，帮助用户从微信公众号文章中提取结构化内容，并支持多种输出格式和详细级别。

## 2. 工具规范

### 2.1 `parse_wechat_article` 工具

**描述**: 解析微信公众号文章，提取其内容并以指定格式返回。

**用途**: 当需要从微信公众号文章链接中获取文章的标题、作者、发布日期和正文内容时使用。支持将内容格式化为 JSON 或 Markdown，并提供简洁或详细的输出。

**输入 Schema (Pydantic)**:

```python
from pydantic import BaseModel, Field, HttpUrl
from typing import Literal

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
```

**输出**: 格式化后的文章内容字符串。

**错误处理**:

-   `InvalidUrlError`: 提供的URL不是有效的微信公众号文章链接。
    -   **建议**: 请提供一个以 `https://mp.weixin.qq.com/s/` 开头的有效微信公众号文章链接。
-   `ArticleNotFoundError`: 文章未找到或无法访问，可能已被删除或限制访问。
    -   **建议**: 请检查URL是否正确，或尝试访问其他文章。如果问题持续存在，文章可能已被删除或设置了访问限制。
-   `ParsingError`: 文章内容解析失败，可能是页面结构发生变化或反爬机制。
    -   **建议**: 微信公众号页面结构可能已更新，或触发了反爬机制。请稍后重试，或联系开发者更新解析逻辑。
-   `UnknownError`: 发生其他未知错误。
    -   **建议**: 请检查URL是否正确，或联系支持人员。

**工具注解 (Annotations)**:

```json
{
    "readOnlyHint": True,
    "idempotentHint": True,
    "openWorldHint": False
}
```

## 3. 共享基础设施

### 3.1 错误处理 (`utils/errors.py`)

-   定义了继承自 `fastmcp.exceptions.ToolError` 的自定义异常类，包括 `InvalidUrlError`, `ArticleNotFoundError`, `ParsingError`, `RateLimitExceededError`, `UnknownError`。
-   `handle_api_error` 函数用于将 `httpx` 异常转换为自定义的 `MCPError`。

### 3.2 API 客户端 (`utils/api_client.py`)

-   `fetch_and_parse_wechat_article` 函数负责：
    -   验证微信公众号文章 URL。
    -   使用 `httpx` 发送 HTTP 请求获取页面内容。
    -   使用 `BeautifulSoup` 解析 HTML，提取文章标题、作者、发布时间、正文内容、图片和视频链接。
    -   将提取到的内容转换为 Markdown 格式。
    -   处理网络错误和解析错误。

### 3.3 响应格式化 (`utils/formatters.py`)

-   `format_response` 函数根据指定的格式 (`json` 或 `markdown`) 和详细级别 (`concise` 或 `detailed`) 格式化工具的输出。
-   `truncate_response` 函数用于截断过长的响应，以遵守字符限制 (25,000 tokens)。
-   `extract_concise_data`, `format_markdown_concise`, `format_markdown_detailed` 函数提供不同级别的格式化逻辑。

## 4. 非功能性需求

-   **性能**: 异步 I/O 操作 (`async/await`) 确保高并发和响应性。
-   **可靠性**: 健壮的错误处理机制，提供可操作的错误消息和建议。
-   **可维护性**: 清晰的模块化设计，代码结构良好，易于理解和扩展。
-   **安全性**: 避免直接执行用户输入，对外部请求进行超时设置。
-   **可扩展性**: 易于添加新的解析逻辑或输出格式。

## 5. 部署配置

**传输协议**: `stdio` (默认) 或 `http`。

-   **STDIO**: 适用于本地调试和与 Claude Desktop 等客户端集成。
-   **HTTP**: 适用于远程访问、多客户端场景、Web 服务集成和生产部署。
    -   **配置示例**: `mcp.run(transport="http", host="127.0.0.1", port=8000)`

## 6. 评估场景

1.  **成功解析标准文章**: 提供一个有效的微信公众号文章 URL，验证是否能正确解析并返回完整的 Markdown 内容。
2.  **成功解析包含图片和视频的文章**: 验证图片和视频链接是否被正确提取并包含在详细输出中。
3.  **无效 URL**: 提供一个非微信公众号文章的 URL，验证是否抛出 `InvalidUrlError`。
4.  **文章不存在/已删除**: 提供一个已失效或不存在的文章 URL，验证是否抛出 `ArticleNotFoundError`。
5.  **解析失败 (页面结构变化)**: 模拟页面结构变化，验证是否抛出 `ParsingError`。
6.  **网络请求超时**: 模拟网络请求超时，验证是否能正确处理并抛出错误。
7.  **JSON 格式输出 (简洁)**: 验证 JSON 格式的简洁输出是否只包含关键信息。
8.  **JSON 格式输出 (详细)**: 验证 JSON 格式的详细输出是否包含所有提取到的数据。
9.  **Markdown 格式输出 (简洁)**: 验证 Markdown 格式的简洁输出是否可读且包含主要内容。
10. **Markdown 格式输出 (详细)**: 验证 Markdown 格式的详细输出是否包含所有内容，包括图片和视频的 Markdown 语法。
11. **响应截断**: 模拟一个超长文章，验证响应是否被正确截断并包含截断提示。
12. **反爬机制触发**: 模拟触发反爬机制（例如，多次请求），验证是否能捕获相关错误或返回提示。

## 实施进度

- [x] 项目结构和 `pyproject.toml`
- [x] 共享工具 (`errors.py`, `api_client.py`, `formatters.py`)
- [x] `parse_wechat_article` 工具实现
- [x] `server.py` 主文件
- [x] `README.md` 文档
- [x] 测试和验证