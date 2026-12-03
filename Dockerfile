# 直接使用官方的 python 精简版镜像，走国内加速器非常快
FROM python:3.12-slim

# 设置工作目录
WORKDIR /app

# 安装 uv（使用阿里云 pip 源加速）
RUN pip install uv -i https://mirrors.aliyun.com/pypi/simple/

# 启用字节码编译（加快启动）
ENV UV_COMPILE_BYTECODE=1
# 使用系统 Python 环境
ENV UV_PROJECT_ENVIRONMENT=/usr/local

# 先只复制依赖定义文件，利用 Docker 缓存层
COPY pyproject.toml uv.lock ./

# 👇 核心修改：使用阿里云源，并限制并发下载数（防止网络拥堵导致卡死）
ENV UV_DEFAULT_INDEX=https://mirrors.aliyun.com/pypi/simple/
ENV UV_CONCURRENT_DOWNLOADS=5

# 使用 uv 安装依赖
RUN uv sync --frozen --no-dev

# 复制项目代码
COPY . .

# 暴露端口
EXPOSE 8000

# 启动命令
CMD ["uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "8000"]