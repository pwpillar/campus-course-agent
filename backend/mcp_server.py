"""FastMCP Streamable HTTP 服务。在 backend/ 下执行：python mcp_server.py"""

from typing import Annotated
from fastmcp import FastMCP
from fastmcp.server.dependencies import get_http_headers
from pydantic import Field
from app.config import settings
from app.database import SessionLocal
from app.dependencies.mcp_auth import user_id_form_authorization
from app.services.schedule_service import list_schedules_as_dict

mcp = FastMCP("campus-course-agent")


def _current_user_id() -> int:
    """从当前的HTTP的请求头拿到authorization 然后解析出 user_id"""

    headers = get_http_headers() or {}
    auth = headers.get("authorization") or headers.get("Authorization")
    return user_id_form_authorization(auth)


@mcp.tool()
def get_my_schedules(
    date: Annotated[str | None, Field(description="单日查询 YYYY-MM-DD，与区间二选一")] = None,
    date_from: Annotated[str | None, Field(description="开始日期 YYYY-MM-DD，可选")] = None,
    date_to: Annotated[str | None, Field(description="结束日期 YYYY-MM-DD，可选")] = None,
) -> dict:
    """查询当前登录用户自己的课表，支持单日或日期区间查询，都不传返回全部。
    返回 {"items": [...], "count": n} 或 {"error": "...", "items": []}。
    """

    try:
        user_id = _current_user_id()
        db = SessionLocal()
        try:
            items = list_schedules_as_dict(db, user_id, date, date_from, date_to)
            return {"items": items, "count": len(items)}
        finally:
            db.close()
    except Exception as exc:
        return {"error": f"查询课表失败 {exc}", "items": []}


if __name__ == "__main__":
    mcp.run(
        transport="http",
        host=settings.MCP_HOST,
        port=settings.MCP_PORT,
        path=settings.MCP_PATH,
        uvicorn_config={"ws": "websockets"},
    )
