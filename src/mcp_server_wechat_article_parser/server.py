from fastmcp import FastMCP
from mcp_server_wechat_article_parser.tools.search import parse_wechat_article

# 创建 FastMCP 实例
mcp = FastMCP(
    name="WeChat Article Parser MCP Server",
    instructions="A MCP server for interacting with WeChat Article Parser API"
)

# 工具已通过装饰器自动注册

if __name__ == "__main__":
    # 从规范中确定的传输协议
    # 1: STDIO（默认，用于本地/Claude Desktop）
    mcp.run()

    # 2: HTTP（用于远程访问/多客户端）
    # mcp.run(transport="http", host="127.0.0.1", port=8000)