from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.openapi.utils import get_openapi
from fastapi.exceptions import RequestValidationError
from starlette.exceptions import HTTPException as StarletteHTTPException

# 👇 1. 引入配置
from app.config import settings
from app.api.pdf import router as pdf_router

# 👇 2. 引入刚刚写的异常拦截器（下一步去创建 exceptions.py）
from app.exceptions import (
    BusinessException,
    business_exception_handler,
    http_exception_handler,
    validation_exception_handler,
    global_exception_handler,
)

# 👇 3. 使用 settings 中的配置
app = FastAPI(
    title=settings.APP_NAME,      # 使用配置
    description="基于 FastAPI 的 PDF 文档文本提取接口，用于 RAG 文档预处理",
    version=settings.APP_VERSION, # 使用配置
)

# 配置跨域
app.add_middleware(
    CORSMiddleware,
    allow_origins=[settings.ALLOW_ORIGINS] if settings.ALLOW_ORIGINS != "*" else ["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# 👇 4. 注册全局异常拦截器
app.add_exception_handler(BusinessException, business_exception_handler)
app.add_exception_handler(StarletteHTTPException, http_exception_handler)
app.add_exception_handler(RequestValidationError, validation_exception_handler)
app.add_exception_handler(Exception, global_exception_handler)

# 注册路由
app.include_router(pdf_router)

# 健康检查接口
@app.get("/health", summary="服务健康检查")
def health_check():
    return {"status": "ok", "message": "服务运行正常"}


# ----------------- OpenAPI 修复 (保留之前的修复代码) -----------------
def custom_openapi():
    if app.openapi_schema:
        return app.openapi_schema
    
    openapi_schema = get_openapi(
        title=app.title,
        version=app.version,
        description=app.description,
        routes=app.routes,
    )
    
    # 遍历所有 schema，修复 UploadFile 的格式
    for component in openapi_schema.get("components", {}).get("schemas", {}).values():
        for prop in component.get("properties", {}).values():
            # 修复单个文件
            if prop.get("contentMediaType") == "application/octet-stream":
                del prop["contentMediaType"]
                prop["format"] = "binary"
            # 修复文件数组 (List[UploadFile])
            items = prop.get("items", {})
            if items.get("contentMediaType") == "application/octet-stream":
                del items["contentMediaType"]
                items["format"] = "binary"
    
    app.openapi_schema = openapi_schema
    return app.openapi_schema

app.openapi = custom_openapi