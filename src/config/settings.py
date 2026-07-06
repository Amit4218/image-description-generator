from pydantic_settings import BaseSettings, SettingsConfigDict
from dotenv import load_dotenv

load_dotenv()

class Settings(BaseSettings):
    DATABASE_URL:str
    DATABASE_NAME: str
    GEMINI_API_KEY:str
    AWS_ACCESS_KEY_ID: str
    AWS_SECRET_ACCESS_KEY: str
    AWS_DEFAULT_REGION: str
    AWS_BUCKET_NAME:str
    ENVIROMENT:str = "development"
    
    model_config = SettingsConfigDict(env_file=".env")


settings = Settings() # pyright: ignore[reportCallIssue]