from tasks.celery_app import celery_app
from app.config import TICKERS, DERIBIT_API_URL
from app.database import SessionLocal
from app.models import PriceRecord
import aiohttp
import asyncio
import logging
import ssl
import certifi
import traceback
from datetime import datetime, timezone
from typing import Optional, Dict, Any, List
from sqlalchemy.exc import SQLAlchemyError

logger = logging.getLogger(__name__)

class DeribitClient:
    """Async client for Deribit API"""

    def __init__(self):
        self.base_url = DERIBIT_API_URL
        self.timeout = aiohttp.ClientTimeout(total=10)  # 10 second timeout
        # Create SSL context with certifi certificates
        self.ssl_context = ssl.create_default_context(cafile=certifi.where())

    async def fetch_price(self, ticker: str) -> Optional[Dict[str, Any]]:
        """Fetch price for a single ticker"""
        params = {"index_name": ticker.lower()}

        try:
            # Use proper SSL context
            connector = aiohttp.TCPConnector(ssl=self.ssl_context)

            async with aiohttp.ClientSession(timeout=self.timeout, connector=connector) as session:
                async with session.get(self.base_url, params=params) as response:
                    if response.status == 200:
                        data = await response.json()
                        if data.get("result"):
                            # FIXED: Use current UTC time instead of misusing estimated_delivery_price
                            result = {
                                "ticker": ticker,
                                "price": float(data["result"]["index_price"]),
                                "timestamp": datetime.now(timezone.utc)  # ✅ Current UTC time
                            }
                            logger.debug(f"✅ Fetched {ticker}: {result['price']} at {result['timestamp']}")
                            return result
                        else:
                            logger.error(f"❌ Invalid response format for {ticker}: {data}")
                    else:
                        logger.error(f"❌ HTTP {response.status} for {ticker}")
                    return None
        except asyncio.TimeoutError:
            logger.error(f"❌ Timeout fetching {ticker}")
            return None
        except aiohttp.ClientError as e:
            logger.error(f"❌ Network error fetching {ticker}: {str(e)}")
            return None
        except Exception as e:
            logger.error(f"❌ Unexpected error fetching {ticker}: {str(e)}")
            logger.error(traceback.format_exc())
            return None

    async def fetch_all_prices(self) -> List[Dict[str, Any]]:
        """Fetch prices for all tickers concurrently"""
        tasks = [self.fetch_price(ticker) for ticker in TICKERS]
        results = await asyncio.gather(*tasks, return_exceptions=True)

        valid_prices = []
        for r in results:
            if isinstance(r, dict) and r.get("price"):
                valid_prices.append(r)
            elif isinstance(r, Exception):
                logger.error(f"❌ Task failed: {str(r)}")

        return valid_prices

@celery_app.task(
    bind=True,
    max_retries=3,
    default_retry_delay=60,
    name='tasks.price_fetcher.fetch_prices'
)
def fetch_prices(self):
    """Fetch current prices from Deribit and store in database"""
    logger.info("=" * 50)
    logger.info("🚀 Starting scheduled price fetch...")

    # Create event loop for async operations
    loop = asyncio.new_event_loop()
    asyncio.set_event_loop(loop)

    try:
        # Fetch prices
        client = DeribitClient()
        prices = loop.run_until_complete(client.fetch_all_prices())

        if not prices:
            logger.error("❌ No prices fetched from Deribit")
            return {"status": "error", "message": "No prices fetched"}

        logger.info(f"✅ Fetched {len(prices)} prices: {[p['ticker'] for p in prices]}")

        # Store in database
        db = SessionLocal()
        try:
            stored_count = 0
            for price_data in prices:
                # Check if we already have this price (avoid duplicates within same second)
                existing = db.query(PriceRecord).filter(
                    PriceRecord.ticker == price_data["ticker"],
                    PriceRecord.timestamp == price_data["timestamp"]
                ).first()

                if not existing:
                    record = PriceRecord(
                        ticker=price_data["ticker"],
                        price=price_data["price"],
                        timestamp=price_data["timestamp"]
                    )
                    db.add(record)
                    stored_count += 1
                else:
                    logger.debug(f"Duplicate price for {price_data['ticker']} at {price_data['timestamp']}")

            db.commit()
            logger.info(f"✅ Stored {stored_count} new price records in database")

            # Log first few records for verification
            if stored_count > 0:
                sample = db.query(PriceRecord).order_by(PriceRecord.timestamp.desc()).first()
                logger.info(f"📊 Sample record - {sample.ticker}: {sample.price} at {sample.timestamp}")

            return {
                "status": "success",
                "stored_count": stored_count,
                "prices": prices,
                "timestamp": datetime.now(timezone.utc).isoformat()
            }

        except SQLAlchemyError as e:
            logger.error(f"❌ Database error storing prices: {str(e)}")
            logger.error(traceback.format_exc())
            db.rollback()
            raise self.retry(exc=e)
        except Exception as e:
            logger.error(f"❌ Unexpected error storing prices: {str(e)}")
            logger.error(traceback.format_exc())
            db.rollback()
            raise
        finally:
            db.close()

    except Exception as e:
        logger.error(f"❌ Error in fetch_prices task: {str(e)}")
        logger.error(traceback.format_exc())
        raise self.retry(exc=e)
    finally:
        loop.close()
        logger.info("✅ Price fetch completed")
        logger.info("=" * 50)