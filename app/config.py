from pydantic_settings import BaseSettings, SettingsConfigDict

class Settings(BaseSettings):
    # 应用基础配置
    APP_NAME: str = "PDF 文本提取服务"
    APP_VERSION: str = "1.0.0"
    
    # 安全与跨域配置
    ALLOW_ORIGINS: str = "*"  # 生产环境建议改成具体域名
    
    # 业务限制配置（预留，后续会用到）
    MAX_FILE_SIZE_MB: int = 10  # 限制最大上传 10MB

    # 告诉 Pydantic 从 .env 文件读取配置
    model_config = SettingsConfigDict(env_file=".env", env_file_encoding="utf-8")

# 👇 这一行非常关键！必须在文件末尾实例化，main.py 才能 import 到它
settings = Settings()