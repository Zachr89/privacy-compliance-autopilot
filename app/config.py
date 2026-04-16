from pydantic_settings import BaseSettings
from functools import lru_cache

class Settings(BaseSettings):
    # Database
    database_url: str
    
    # Security
    secret_key: str
    algorithm: str = "HS256"
    access_token_expire_minutes: int = 30
    
    # Stripe
    stripe_secret_key: str
    stripe_publishable_key: str
    stripe_webhook_secret: str
    
    # SendGrid
    sendgrid_api_key: str
    from_email: str
    
    # Have I Been Pwned
    hibp_api_key: str
    
    # OAuth - Google
    google_client_id: str
    google_client_secret: str
    google_redirect_uri: str = "http://localhost:8000/api/services/google/callback"
    
    # OAuth - Meta
    meta_app_id: str
    meta_app_secret: str
    meta_redirect_uri: str = "http://localhost:8000/api/services/meta/callback"
    
    # Application
    environment: str = "development"
    frontend_url: str = "http://localhost:3000"
    backend_url: str = "http://localhost:8000"
    
    class Config:
        env_file = ".env"
        case_sensitive = False

@lru_cache()
def get_settings():
    return Settings()

settings = get_settings()
