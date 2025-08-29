from typing import Any
from litestar.exceptions import HTTPException, ValidationException
from litestar.connection import Request
from litestar.response import Response
from schemas import R

def global_exception_handler(request: Request, exception: Exception) -> Response[R]:
    """全局异常处理器"""
    if isinstance(exception, HTTPException):
        # 处理HTTP异常
        return Response(
            content=R.failure(str(exception.status_code), exception.detail),
            status_code=exception.status_code
        )
    elif isinstance(exception, ValidationException):
        # 处理验证异常
        return Response(
            content=R.failure("400", exception.detail),
            status_code=400
        )
    else:
        # 处理未预期的异常
        return Response(
            content=R.failure("500", f"Internal server error: {str(exception)}"),
            status_code=500
        )