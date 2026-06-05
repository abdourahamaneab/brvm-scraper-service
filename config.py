"""
Configuration module for BRVM Scraper Service
"""
import os
from dotenv import load_dotenv

# Load environment variables
load_dotenv()


class Config:
    """Base configuration"""

    # Flask
    FLASK_ENV = os.getenv('FLASK_ENV', 'development')
    FLASK_PORT = int(os.getenv('FLASK_PORT', 5000))
    DEBUG = FLASK_ENV == 'development'

    # BRVM
    BRVM_URL = os.getenv('BRVM_URL', 'https://www.brvm.org')

    # Scraping
    SCRAPING_INTERVAL = int(os.getenv('SCRAPING_INTERVAL', 3600))  # 1 hour
    CACHE_TTL = int(os.getenv('CACHE_TTL', 1800))  # 30 minutes

    # Logging
    LOG_LEVEL = os.getenv('LOG_LEVEL', 'INFO')

    # Headers for scraping
    USER_AGENT = 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36'
    HEADERS = {
        'User-Agent': USER_AGENT,
        'Accept': 'text/html,application/xhtml+xml,application/xml;q=0.9,*/*;q=0.8',
        'Accept-Language': 'fr-FR,fr;q=0.9,en;q=0.8',
    }

    # Rate limiting
    REQUEST_DELAY = 2  # seconds between requests


class DevelopmentConfig(Config):
    """Development configuration"""
    DEBUG = True
    LOG_LEVEL = 'DEBUG'


class ProductionConfig(Config):
    """Production configuration"""
    DEBUG = False
    LOG_LEVEL = 'WARNING'


# Configuration dictionary
config = {
    'development': DevelopmentConfig,
    'production': ProductionConfig,
    'default': DevelopmentConfig
}
