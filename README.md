# Deribit Price Tracker

A backend service that tracks cryptocurrency prices from Deribit exchange and provides a REST API for accessing the data.

## Features

- Fetches BTC_USD and ETH_USD index prices from Deribit every minute
- Stores prices in PostgreSQL database
- REST API with FastAPI
- Celery for periodic tasks
- Async operations with aiohttp

## Tech Stack

- **Python 3.10**
- **FastAPI** - Web framework
- **PostgreSQL** - Database
- **SQLAlchemy** - ORM
- **Celery** - Task queue
- **Redis** - Message broker
- **aiohttp** - Async HTTP client
- **Docker** - Containerization (optional)

## Installation

### Prerequisites
- Python 3.10+
- PostgreSQL 14+
- Redis

### 1. Clone the repository
```bash
git clone https://github.com/Allcb-coder/deribit_price_tracker
cd deribit_price_tracker