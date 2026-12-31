from pydantic_settings import BaseSettings, SettingsConfigDict
class Settings(BaseSettings):
    mongo_uri: str = "mongodb://localhost:27017"
    database_name: str = "smart_research_ai"
    secret_key: str = "change-this-secret"
    ai_api_key: str = ""
    ai_model: str = "gpt-4o-mini"
    frontend_origin: str = "http://localhost:5173"
    model_config = SettingsConfigDict(env_file=".env", extra="ignore")
settings = Settings()
