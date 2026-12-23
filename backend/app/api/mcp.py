from typing import Annotated
from fastapi import APIRouter, Depends, Query, Request

from app.common.response import Response
from app.dependencies.auth import get_current_user
from app.models.user import User
from app.services import mcp_client_service

router = APIRouter(prefix="/mcp", tags=["MCP服务调试"])

@router.get("/my-shedules")
async def get_my_shedules_by_mcp(
    _user: Annotated[User, Depends(get_current_user)],
    request: Request,
    date: Annotated[str | None, Query(description="单日查询 YYYY-MM-DD，与区间二选一")] = None,
    date_from: Annotated[str | None, Query(description="开始日期 YYYY-MM-DD，可选")] = None,
    date_to: Annotated[str | None, Query(description="结束日期 YYYY-MM-DD，可选")] = None,
):
    authorization = request.headers.get("Authorization") or ""
    data = await mcp_client_service.call_get_my_schedules(
        authorization, date, date_from, date_to
    )
    return Response.success(data=data)