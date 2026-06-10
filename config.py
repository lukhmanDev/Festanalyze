import os

class Settings:
    PROJECT_NAME: str = "FestAnalyze API"
    SECRET_KEY: str = os.getenv("SECRET_KEY", "super_secret_jwt_key_change_me_in_prod")
    ALGORITHM: str = "HS256"
    ACCESS_TOKEN_EXPIRE_MINUTES: int = 1440  # 24 Hours
    
    # Database URL: defaults to sqlite local file; falls back to postgresql if environment variable is set
    DATABASE_URL: str = os.getenv("DATABASE_URL", "sqlite:///./festanalyze.db")
    
    # Uploads directory
    UPLOAD_DIR: str = os.path.join(os.path.dirname(os.path.abspath(__file__)), "uploads")

settings = Settings()

# Ensure upload directory exists
os.makedirs(settings.UPLOAD_DIR, exist_ok=True)
