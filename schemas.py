from datetime import datetime
from typing import Generic, TypeVar, Optional
from litestar.response import Response
from pydantic import BaseModel

T = TypeVar('T')

class R(BaseModel, Generic[T]):
    code: str
    message: str
    data: Optional[T]
    time: str

    @classmethod
    def success(cls, data: T) -> "R[T]":
        # 使用系统默认时区并确保包含时区信息
        now = datetime.now().astimezone()
        return cls(
            code="0",
            message="ok",
            data=data,
            time=now.isoformat()
        )

    @classmethod
    def failure(cls, code: str, message: str) -> "R[None]":
        # 使用系统默认时区并确保包含时区信息
        now = datetime.now().astimezone()
        return cls(
            code=code,
            message=message,
            data=None,
            time=now.isoformat()
        )