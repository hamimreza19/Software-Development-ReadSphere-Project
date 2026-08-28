import os
import json
from dotenv import load_dotenv

load_dotenv()


class Settings:
    DATABASE_URL: str = os.getenv("DATABASE_URL", "mysql+pymysql://root:@localhost:3306/readsphere_db")
    SECRET_KEY: str = os.getenv("SECRET_KEY", "readsphere-super-secret-key-change-in-production-2024")
    ACCESS_TOKEN_EXPIRE_MINUTES: int = int(os.getenv("ACCESS_TOKEN_EXPIRE_MINUTES", "30"))
    REFRESH_TOKEN_EXPIRE_DAYS: int = int(os.getenv("REFRESH_TOKEN_EXPIRE_DAYS", "7"))
    CORS_ORIGINS: list = json.loads(os.getenv('CORS_ORIGINS', '["http://localhost:5500"]'))


settings = Settings()
