import pytest
from fastapi.testclient import TestClient
from app.main import app
from io import BytesIO

# 创建测试客户端
client = TestClient(app)

def test_health_check():
    """测试健康检查接口"""
    response = client.get("/health")
    assert response.status_code == 200
    assert response.json()["status"] == "ok"

def test_extract_invalid_file_type():
    """测试上传非 PDF 文件是否被拦截"""
    file_content = b"Hello, this is a test txt file."
    # 伪造一个 txt 文件
    files = {"file": ("test.txt", file_content, "text/plain")}
    
    response = client.post("/pdf/extract", files=files)
    assert response.status_code == 400
    # 验证全局异常拦截是否生效（格式是否统一）
    assert response.json()["code"] == 400
    assert "仅支持 .pdf" in response.json()["message"]

def test_extract_missing_file():
    """测试不传文件时的参数校验（422错误）"""
    response = client.post("/pdf/extract")
    assert response.status_code == 422
    # 验证全局异常拦截是否生效
    assert response.json()["code"] == 422
    assert "参数错误" in response.json()["message"]