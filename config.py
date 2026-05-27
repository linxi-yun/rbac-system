#配置管理
from pydantic_settings import BaseSettings

class Settings(BaseSettings):
    database_url: str = "sqlite+aiosqlite:///./auth_test.db"
    secret_key: str = "your-secret-key-change-in-production"
    algorithm: str = "HS256"
    access_token_expire_minutes: int = 30
    app_title: str = "用户认证授权系统"
    debug: bool = False
    
    class Config:
        env_file = ".env"          # 指定要加载的 .env 文件
        env_file_encoding = "utf-8"

settings = Settings()
