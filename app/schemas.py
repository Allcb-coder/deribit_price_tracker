from pydantic import BaseModel, field_validator
from datetime import datetime, timezone
from typing import Optional

class PriceResponse(BaseModel):
    """Schema for price record response"""
    id: int
    ticker: str
    price: float
    timestamp: datetime

    class Config:
        from_attributes = True

    @field_validator('timestamp', mode='before')
    @classmethod
    def ensure_timezone(cls, v):
        """Ensure timestamp is timezone-aware"""
        if isinstance(v, datetime) and v.tzinfo is None:
            return v.replace(tzinfo=timezone.utc)
        return v

class PriceFilterParams(BaseModel):
    """Schema for filter parameters"""
    ticker: str
    start_date: Optional[datetime] = None
    end_date: Optional[datetime] = None

    @field_validator('ticker')
    @classmethod
    def validate_ticker(cls, v):
        if v not in ['BTC_USD', 'ETH_USD']:
            raise ValueError('ticker must be BTC_USD or ETH_USD')
        return v

    @field_validator('start_date', 'end_date', mode='before')
    @classmethod
    def ensure_timezone(cls, v):
        """Ensure dates are timezone-aware"""
        if isinstance(v, datetime) and v.tzinfo is None:
            return v.replace(tzinfo=timezone.utc)
        return v

class HealthCheckResponse(BaseModel):
    """Schema for health check response"""
    status: str
    timestamp: datetime
    database: str
    version: str = "1.0.0"

    @field_validator('timestamp', mode='before')
    @classmethod
    def ensure_timezone(cls, v):
        """Ensure timestamp is timezone-aware"""
        if isinstance(v, datetime) and v.tzinfo is None:
            return v.replace(tzinfo=timezone.utc)
        return v