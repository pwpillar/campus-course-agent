import json
from typing import Annotated
from langchain_mcp_adapters.client import MultiServerMCPClient
from pydantic import Field

from app.common.exceptions import BusinessException
from app.config import settings

async def call_get_my_schedules(
    authorization: str,
    date: Annotated[str | None, Field(description="单日查询 YYYY-MM-DD，与区间二选一")] = None,
    date_from: Annotated[str | None, Field(description="开始日期 YYYY-MM-DD，可选")] = None,
    date_to: Annotated[str | None, Field(description="结束日期 YYYY-MM-DD，可选")] = None,
) -> dict:
    """调用MCP服务的客户端，支持按日期范围查询"""
    # 1 建client  这是固定的模板
    client = MultiServerMCPClient(
        {
            "campus": {
                "transport": "streamable_http",
                "url": f"http://{settings.MCP_HOST}:{settings.MCP_PORT}{settings.MCP_PATH}",  # http://127.0.0.1:8001/mcp
                "headers": {"Authorization": authorization},
            }
        }
    )
    # 2. 拿tool
    tools = await client.get_tools(server_name="campus")
    tool = next((t for t in tools if t.name == "get_my_schedules"), None)
    if tool is None:
        raise BusinessException(
            message="未找到工具【get_my_schedules】，请确认MCP服务是否正常启动"
        )
    # 3. 调用tool
    payload = {}
    if date:
        payload["date"] = date
    if date_from:
        payload["date_from"] = date_from
    if date_to:
        payload["date_to"] = date_to
    result = await tool.ainvoke(payload)

    return json.loads(result[0]["text"])