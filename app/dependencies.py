import time
from fastapi import Request


async def log_request(requset:Request):
    """请求日志依赖：打印请求路径，方法，耗时"""
    start_time=time.time()
    yield
    duration=round(time.time() - start_time,4)
    print(f"[{requset.method}]{requset.url.path}|耗时{duration}s")