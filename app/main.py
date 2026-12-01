from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from app.api.pdf import router as pdf_ruter


#初始化应用
app=FastAPI(
    title="PDF 文本提取服务",
    description="基于 FastAPI 的 PDF 文档文本提取接口，用于 RAG 文档预处理",
    version="1.0.0"
)


#跨域配置
app.add_middleware(
    CORSMiddleware,
    allow_origins={"*"},
    allow_credentials=True,
    allow_methods={"*"},
    allow_headers={"*"},
)


#路由注册
app.include_router(pdf_ruter)


#健康检查接口
@app.get("/health",summary="服务健康检查")
def health_check():
    return{"status":"ok","message":"服务运行正常"}