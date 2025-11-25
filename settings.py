from pydantic_settings import BaseSettings

class Settings(BaseSettings):
    SUPABASE_URL: str
    SUPABASE_KEY: str
    GROQ_API_KEY: str  # <-- Add this

    class Config:
        env_file = ".env"
        extra = "ignore"  # optional, agar extra variables ignore karne hain

# Create settings instance
settings = Settings()
