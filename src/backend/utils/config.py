"""
Configuration and environment management utilities.
"""
import os
from typing import Dict, Any
from dotenv import load_dotenv

# Load environment variables from .env file
load_dotenv()


class Config:
    """Application configuration"""
    
    # API Configuration
    API_HOST = os.getenv("API_HOST", "0.0.0.0")
    API_PORT = int(os.getenv("API_PORT", "8000"))
    API_BASE_URL = os.getenv("API_BASE_URL", "http://localhost:8000")
    
    # Database Configuration
    DATABASE_URL = os.getenv("DATABASE_URL", "sqlite:///./todos.db")
    
    # OpenRouter/AI Configuration
    OPENROUTER_API_KEY = os.getenv("OPENROUTER_API_KEY")
    DEFAULT_AI_MODEL = os.getenv("DEFAULT_AI_MODEL", "deepseek/deepseek-r1")
    AI_TEMPERATURE = float(os.getenv("AI_TEMPERATURE", "0.1"))
    AI_MAX_TOKENS = int(os.getenv("AI_MAX_TOKENS", "1000"))
    
    # CORS Configuration
    CORS_ORIGINS = [
        "http://localhost:8501",
        "http://127.0.0.1:8501",
        "http://localhost:3000",
        "http://127.0.0.1:3000"
    ]
    
    # Environment
    ENVIRONMENT = os.getenv("ENVIRONMENT", "development")
    DEBUG = ENVIRONMENT == "development"
    
    # Logging
    LOG_LEVEL = os.getenv("LOG_LEVEL", "INFO")
    
    # Security
    SECRET_KEY = os.getenv("SECRET_KEY", "your-secret-key-change-in-production")
    
    # Rate Limiting
    RATE_LIMIT_REQUESTS = int(os.getenv("RATE_LIMIT_REQUESTS", "100"))
    RATE_LIMIT_WINDOW = int(os.getenv("RATE_LIMIT_WINDOW", "60"))  # seconds
    
    @classmethod
    def get_all_config(cls) -> Dict[str, Any]:
        """Get all configuration as a dictionary (excluding sensitive data)"""
        return {
            "api_host": cls.API_HOST,
            "api_port": cls.API_PORT,
            "api_base_url": cls.API_BASE_URL,
            "database_url": cls.DATABASE_URL.replace(cls.DATABASE_URL.split('@')[0].split('://')[-1], "***") if '@' in cls.DATABASE_URL else cls.DATABASE_URL,
            "environment": cls.ENVIRONMENT,
            "debug": cls.DEBUG,
            "log_level": cls.LOG_LEVEL,
            "cors_origins": cls.CORS_ORIGINS,
            "default_ai_model": cls.DEFAULT_AI_MODEL,
            "ai_temperature": cls.AI_TEMPERATURE,
            "ai_max_tokens": cls.AI_MAX_TOKENS,
            "rate_limit_requests": cls.RATE_LIMIT_REQUESTS,
            "rate_limit_window": cls.RATE_LIMIT_WINDOW
        }
    
    @classmethod
    def validate_config(cls) -> bool:
        """Validate required configuration"""
        required_vars = []
        
        if not cls.OPENROUTER_API_KEY:
            required_vars.append("OPENROUTER_API_KEY")
        
        if required_vars:
            print(f"Missing required environment variables: {', '.join(required_vars)}")
            return False
        
        return True


# Create global config instance
config = Config()


def get_config() -> Config:
    """Get the global configuration instance"""
    return config
