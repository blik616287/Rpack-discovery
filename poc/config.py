import os
from dotenv import load_dotenv

load_dotenv()

# BigData.com credentials (set via environment variables or .env file)
BIGDATA_API_KEY = os.getenv("BIGDATA_API_KEY", "")
BIGDATA_USERNAME = os.getenv("BIGDATA_USERNAME", "")
BIGDATA_PASSWORD = os.getenv("BIGDATA_PASSWORD", "")

# Watchlist — 15 large-cap equities for the POC
WATCHLIST = [
    {"ticker": "AAPL", "name": "Apple Inc"},
    {"ticker": "MSFT", "name": "Microsoft Corp"},
    {"ticker": "GOOGL", "name": "Alphabet Inc"},
    {"ticker": "AMZN", "name": "Amazon.com Inc"},
    {"ticker": "NVDA", "name": "NVIDIA Corp"},
    {"ticker": "META", "name": "Meta Platforms Inc"},
    {"ticker": "TSLA", "name": "Tesla Inc"},
    {"ticker": "JPM", "name": "JPMorgan Chase & Co"},
    {"ticker": "V", "name": "Visa Inc"},
    {"ticker": "JNJ", "name": "Johnson & Johnson"},
    {"ticker": "WMT", "name": "Walmart Inc"},
    {"ticker": "PG", "name": "Procter & Gamble Co"},
    {"ticker": "UNH", "name": "UnitedHealth Group Inc"},
    {"ticker": "HD", "name": "Home Depot Inc"},
    {"ticker": "DIS", "name": "Walt Disney Co"},
]

# Cost controls
DAILY_BUDGET_USD = 10.00  # Hard daily spending cap
COST_PER_SEARCH_FAST = 0.015
COST_PER_SEARCH_SMART = 0.03
COST_PER_SEARCH_BATCH = 0.0075
COST_PER_M_INPUT_TOKENS = 3.00
COST_PER_M_OUTPUT_TOKENS = 9.00

# Alert thresholds
SENTIMENT_ALERT_THRESHOLD = -0.3  # Alert when sentiment drops below this
SENTIMENT_POSITIVE_THRESHOLD = 0.5  # Highlight strongly positive sentiment

# Cache settings
CACHE_DB_PATH = os.path.join(os.path.dirname(__file__), "cache.db")
CACHE_TTL_HOURS = 4  # Re-fetch after this many hours

# Fetch settings
MAX_RESULTS_PER_QUERY = 10
SEARCH_MODE = "fast"  # "fast" ($0.015) or "smart" ($0.03)
