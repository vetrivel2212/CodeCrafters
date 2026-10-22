"""
Configuration module for loading environment variables.
"""
import os
from dotenv import load_dotenv

# Load environment variables from .env file
load_dotenv()

# Database Configuration
class DatabaseConfig:
    HOST = os.getenv('DB_HOST', 'localhost')
    PORT = int(os.getenv('DB_PORT', 3306))
    USER = os.getenv('DB_USER', 'root')
    PASSWORD = os.getenv('DB_PASSWORD', '')
    NAME = os.getenv('DB_NAME', 'user_auth')
    
    @classmethod
    def get_mysql_config(cls):
        return {
            "host": cls.HOST,
            "port": cls.PORT,
            "user": cls.USER,
            "password": cls.PASSWORD,
            "database": cls.NAME
        }

# Application Configuration
class AppConfig:
    NAME = os.getenv('APP_NAME', 'Student Support System')
    ENV = os.getenv('APP_ENV', 'development')
    DEBUG = os.getenv('DEBUG', 'False').lower() == 'true'
    SECRET_KEY = os.getenv('SECRET_KEY', 'default-secret-key')

# Model Configuration
class ModelConfig:
    MODEL_PATH = os.getenv('MODEL_PATH', 'model/dropout_model.pkl')
    FEATURES_PATH = os.getenv('FEATURES_PATH', 'model/features.pkl')

# Intervention Configuration (AI-Powered Academic Support)
class InterventionConfig:
    OLLAMA_URL = os.getenv('OLLAMA_URL', 'http://localhost:11434')
    OLLAMA_MODEL = os.getenv('OLLAMA_MODEL', 'llama2')
    INTERVENTION_ENABLED = os.getenv('INTERVENTION_ENABLED', 'True').lower() == 'true'
