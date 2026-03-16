from sqlalchemy import Column, Integer, String, Float, DateTime, Index
from sqlalchemy.ext.declarative import declarative_base
from datetime import datetime, timezone

Base = declarative_base()

class PriceRecord(Base):
    __tablename__ = 'price_records'

    # Columns
    id = Column(Integer, primary_key=True, autoincrement=True)
    ticker = Column(String(10), nullable=False)  # BTC_USD or ETH_USD
    price = Column(Float, nullable=False)
    timestamp = Column(DateTime, nullable=False, default=lambda: datetime.now(timezone.utc))

    # Indexes for faster queries
    __table_args__ = (
        Index('idx_ticker_timestamp', 'ticker', 'timestamp'),  # Composite index for filtering
    )

    def to_dict(self):
        """Convert model to dictionary for API responses"""
        return {
            'id': self.id,
            'ticker': self.ticker,
            'price': self.price,
            'timestamp': self.timestamp.isoformat()
        }

    def to_json(self):
        """Convert model to JSON string"""
        import json
        return json.dumps(self.to_dict())

    def __repr__(self):
        return f"<PriceRecord(ticker='{self.ticker}', price={self.price}, timestamp={self.timestamp})>"