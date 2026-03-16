from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from contextlib import asynccontextmanager
from app.routes import router
from app.database import init_db, check_db_connection
import logging
from datetime import datetime, timezone
import os

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

@asynccontextmanager
async def lifespan(_: FastAPI):
    """
    Lifespan event handler for startup and shutdown events
    The underscore indicates the parameter is intentionally unused
    """
    # Startup
    logger.info("=" * 50)
    logger.info("Starting up Deribit Price Tracker...")
    logger.info(f"Python version: 3.10")
    logger.info(f"Database: PostgreSQL")
    logger.info(f"Database user: {os.getenv('DB_USER', 'all-catchingbrain')}")

    try:
        init_db()
        logger.info("✅ Database initialized successfully")
    except Exception as e:
        logger.error(f"❌ Failed to initialize database: {e}")
        logger.error("Check that PostgreSQL is running and database exists")
        raise

    logger.info("🚀 Application ready to accept requests")
    logger.info("=" * 50)

    yield  # Application runs here

    # Shutdown
    logger.info("Shutting down Deribit Price Tracker...")

# Create FastAPI app with lifespan
fastapi_app = FastAPI(  # Renamed from 'app' to 'fastapi_app'
    title="Deribit Price Tracker",
    description="API for tracking cryptocurrency prices from Deribit exchange",
    version="1.0.0",
    lifespan=lifespan,
    contact={
        "name": "Your Name",
        "email": "your.email@example.com",
    }
)

# Configure CORS
fastapi_app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # In production, replace with specific origins
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Include routers
fastapi_app.include_router(router)

@fastapi_app.get("/")
def root():
    """Root endpoint with API information"""
    return {
        "message": "Deribit Price Tracker API",
        "version": "1.0.0",
        "python_version": "3.10",
        "database": {
            "type": "PostgreSQL",
            "user": os.getenv('DB_USER', 'all-catchingbrain'),
            "database": os.getenv('DB_NAME', 'deribit_prices')
        },
        "endpoints": {
            "all_prices": "/api/prices/all?ticker=BTC_USD",
            "latest_price": "/api/prices/latest?ticker=ETH_USD",
            "filter_by_date": "/api/prices/filter?ticker=BTC_USD&start_date=2024-01-01T00:00:00"
        },
        "documentation": {
            "swagger": "/docs",
            "redoc": "/redoc"
        }
    }

@fastapi_app.get("/health")
def health_check():
    """Health check endpoint with timezone-aware datetime"""
    db_status = "connected" if check_db_connection() else "disconnected"

    return {
        "status": "healthy" if db_status == "connected" else "degraded",
        "timestamp": datetime.now(timezone.utc).isoformat(),
        "database": db_status,
        "version": "1.0.0"
    }