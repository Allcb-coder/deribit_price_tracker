import os
from dotenv import load_dotenv
from pathlib import Path

# Load environment variables from .env file
env_path = Path('.') / '.env'
load_dotenv(dotenv_path=env_path)

# Database configuration - using your Mac username (no password)
DB_USER = os.getenv("DB_USER", "all-catchingbrain")
DB_PASSWORD = os.getenv("DB_PASSWORD", "")  # Empty for local Mac PostgreSQL
DB_HOST = os.getenv("DB_HOST", "localhost")
DB_PORT = os.getenv("DB_PORT", "5432")
DB_NAME = os.getenv("DB_NAME", "deribit_prices")

# PostgreSQL connection string with SQLAlchemy using psycopg2-binary automatically
DATABASE_URL = f"postgresql://{DB_USER}:{DB_PASSWORD}@{DB_HOST}:{DB_PORT}/{DB_NAME}"

# Redis configuration for Celery
REDIS_URL = os.getenv("REDIS_URL", "redis://localhost:6379/0")

# Cryptocurrencies to track
TICKERS = ["BTC_USD", "ETH_USD"]

# Deribit API
DERIBIT_API_URL = "https://www.deribit.com/api/v2/public/get_index_price"

# Logging configuration
LOG_LEVEL = os.getenv("LOG_LEVEL", "INFO")