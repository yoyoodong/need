import os
from dotenv import load_dotenv

# Load environment variables from .env file
load_dotenv()

# Database configuration
DB_CONFIG = {
    'host': os.getenv('MYSQL_HOST', 'localhost'),
    'user': os.getenv('MYSQL_USER', 'user'),
    'password': os.getenv('MYSQL_PASSWORD', 'password'),
    'db': os.getenv('MYSQL_DB', 'needs_db')
}

# OpenAI API configuration
OPENAI_API_KEY = os.getenv('OPENAI_API_KEY')
# 默认使用的LLM模型
DEFAULT_LLM_MODEL = os.getenv('DEFAULT_LLM_MODEL', 'gpt-4-turbo')

# Scraping configuration
SCRAPING_CONFIG = {
    'max_pages': int(os.getenv('MAX_PAGES', '5')),
    'delay_seconds': float(os.getenv('DELAY_SECONDS', '2')),
    'timeout_seconds': int(os.getenv('TIMEOUT_SECONDS', '30'))
}

# Path to keyword matrix file
KEYWORD_FILE = 'keywords.csv' 