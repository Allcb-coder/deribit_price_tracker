from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy.orm import Session
from sqlalchemy.exc import SQLAlchemyError
from datetime import datetime
from typing import List, Optional
import logging

from app.database import get_db
from app.models import PriceRecord
from app.schemas import PriceResponse

logger = logging.getLogger(__name__)
router = APIRouter(prefix="/api/prices", tags=["prices"])

@router.get(
    "/all",
    response_model=List[PriceResponse],
    summary="Get all prices for a ticker",
    description="Returns all stored price records for the specified cryptocurrency"
)
def get_all_prices(
        ticker: str = Query(..., description="Ticker symbol (BTC_USD or ETH_USD)", regex="^(BTC_USD|ETH_USD)$"),
        limit: int = Query(100, description="Maximum number of records to return", ge=1, le=1000),
        db: Session = Depends(get_db)
):
    """Get all price records for a specific currency"""
    try:
        prices = db.query(PriceRecord) \
            .filter(PriceRecord.ticker == ticker) \
            .order_by(PriceRecord.timestamp.desc()) \
            .limit(limit) \
            .all()

        if not prices:
            logger.info(f"No prices found for ticker: {ticker}")
            return []

        logger.info(f"Returning {len(prices)} prices for {ticker}")
        return prices
    except SQLAlchemyError as e:
        logger.error(f"Database error in get_all_prices: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Database error occurred"
        )

@router.get(
    "/latest",
    response_model=PriceResponse,
    summary="Get latest price for a ticker",
    description="Returns the most recent price record for the specified cryptocurrency"
)
def get_latest_price(
        ticker: str = Query(..., description="Ticker symbol (BTC_USD or ETH_USD)", regex="^(BTC_USD|ETH_USD)$"),
        db: Session = Depends(get_db)
):
    """Get the most recent price for a specific currency"""
    try:
        price = db.query(PriceRecord) \
            .filter(PriceRecord.ticker == ticker) \
            .order_by(PriceRecord.timestamp.desc()) \
            .first()

        if not price:
            logger.warning(f"No prices found for ticker: {ticker}")
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail=f"No prices found for {ticker}"
            )

        return price
    except SQLAlchemyError as e:
        logger.error(f"Database error in get_latest_price: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Database error occurred"
        )

@router.get(
    "/filter",
    response_model=List[PriceResponse],
    summary="Get prices filtered by date range",
    description="Returns price records within the specified date range for the cryptocurrency"
)
def get_prices_by_date(
        ticker: str = Query(..., description="Ticker symbol (BTC_USD or ETH_USD)", regex="^(BTC_USD|ETH_USD)$"),
        start_date: Optional[datetime] = Query(None, description="Start date (ISO format, e.g., 2024-01-01T00:00:00)"),
        end_date: Optional[datetime] = Query(None, description="End date (ISO format, e.g., 2024-01-02T23:59:59)"),
        db: Session = Depends(get_db)
):
    """Get price records filtered by date range"""
    try:
        query = db.query(PriceRecord).filter(PriceRecord.ticker == ticker)

        if start_date:
            query = query.filter(PriceRecord.timestamp >= start_date)
        if end_date:
            query = query.filter(PriceRecord.timestamp <= end_date)

        prices = query.order_by(PriceRecord.timestamp.desc()).all()

        if not prices:
            logger.info(f"No prices found for ticker {ticker} with given filters")
            return []

        logger.info(f"Returning {len(prices)} filtered prices for {ticker}")
        return prices
    except SQLAlchemyError as e:
        logger.error(f"Database error in get_prices_by_date: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Database error occurred"
        )