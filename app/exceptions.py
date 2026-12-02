from fastapi import Request
from fastapi.responses import JSONResponse
from fastapi.exceptions import RequestValidationError
from starlette.exceptions import HTTPException as StarletteHTTPException
from app.schemas import ResponseModel

class BusinessException(Exception):
    """自定义业务异常"""
    def __init__(self, message: str, code: int = 400):
        self.message = message
        self.code = code

async def business_exception_handler(request: Request, exc: BusinessException):
    """捕获业务异常"""
    return JSONResponse(
        status_code=200, 
        content=ResponseModel(code=exc.code, message=exc.message).model_dump()
    )

async def http_exception_handler(request: Request, exc: StarletteHTTPException):
    """捕获 HTTP 异常"""
    return JSONResponse(
        status_code=exc.status_code,
        content=ResponseModel(code=exc.status_code, message=exc.detail).model_dump()
    )

async def validation_exception_handler(request: Request, exc: RequestValidationError):
    """捕获参数校验失败"""
    # 提取第一条错误信息，让前端看起来更清晰
    error_msg = exc.errors()[0].get("msg", "参数校验失败")
    return JSONResponse(
        status_code=422,
        content=ResponseModel(code=422, message=f"参数错误: {error_msg}").model_dump()
    )

async def global_exception_handler(request: Request, exc: Exception):
    """捕获未知异常 (500兜底)"""
    print(f"服务器内部错误: {exc}")
    return JSONResponse(
        status_code=500,
        content=ResponseModel(code=500, message="服务器内部错误，请稍后重试").model_dump()
    )