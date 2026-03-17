"""
BigData.com API client with caching and cost tracking.
Fetches news + sentiment for the configured watchlist.
"""

import sqlite3
import datetime
import json
import hashlib

from config import (
    BIGDATA_API_KEY,
    BIGDATA_USERNAME,
    BIGDATA_PASSWORD,
    WATCHLIST,
    CACHE_DB_PATH,
    CACHE_TTL_HOURS,
    MAX_RESULTS_PER_QUERY,
    SEARCH_MODE,
    COST_PER_SEARCH_FAST,
    COST_PER_SEARCH_SMART,
)
from cost_tracker import check_budget, log_cost


def _init_cache():
    conn = sqlite3.connect(CACHE_DB_PATH)
    conn.execute("""
        CREATE TABLE IF NOT EXISTS search_cache (
            cache_key TEXT PRIMARY KEY,
            query TEXT,
            response_json TEXT,
            fetched_at TEXT
        )
    """)
    conn.execute("""
        CREATE TABLE IF NOT EXISTS news_items (
            id TEXT PRIMARY KEY,
            ticker TEXT,
            title TEXT,
            source TEXT,
            published_at TEXT,
            snippet TEXT,
            sentiment_score REAL,
            sentiment_label TEXT,
            relevance REAL,
            category TEXT,
            url TEXT,
            fetched_at TEXT
        )
    """)
    conn.commit()
    return conn


def _cache_key(query: str) -> str:
    return hashlib.sha256(query.encode()).hexdigest()


def _is_cache_fresh(conn: sqlite3.Connection, key: str) -> bool:
    row = conn.execute(
        "SELECT fetched_at FROM search_cache WHERE cache_key = ?", (key,)
    ).fetchone()
    if not row:
        return False
    fetched = datetime.datetime.fromisoformat(row[0])
    age = datetime.datetime.utcnow() - fetched
    return age.total_seconds() < CACHE_TTL_HOURS * 3600


def _get_cached(conn: sqlite3.Connection, key: str):
    row = conn.execute(
        "SELECT response_json FROM search_cache WHERE cache_key = ?", (key,)
    ).fetchone()
    if row:
        return json.loads(row[0])
    return None


def _set_cache(conn: sqlite3.Connection, key: str, query: str, response: dict):
    conn.execute(
        "INSERT OR REPLACE INTO search_cache (cache_key, query, response_json, fetched_at) VALUES (?, ?, ?, ?)",
        (key, query, json.dumps(response), datetime.datetime.utcnow().isoformat()),
    )
    conn.commit()


def _get_bigdata_client():
    """Initialize the BigData client with available credentials."""
    try:
        from bigdata_client import Bigdata

        if BIGDATA_API_KEY:
            return Bigdata(api_key=BIGDATA_API_KEY)
        elif BIGDATA_USERNAME and BIGDATA_PASSWORD:
            return Bigdata(username=BIGDATA_USERNAME, password=BIGDATA_PASSWORD)
        else:
            print(
                "ERROR: Set BIGDATA_API_KEY or (BIGDATA_USERNAME + BIGDATA_PASSWORD) "
                "in your environment or .env file"
            )
            return None
    except ImportError:
        print("ERROR: bigdata-client not installed. Run: pip install bigdata-client")
        return None


def _estimate_search_cost() -> float:
    if SEARCH_MODE == "smart":
        return COST_PER_SEARCH_SMART
    return COST_PER_SEARCH_FAST


def fetch_news_for_ticker(client, ticker: str, name: str, conn: sqlite3.Connection) -> list:
    """Fetch recent news + sentiment for a single ticker. Returns list of news items."""
    query = f"{name} ({ticker})"
    key = _cache_key(f"search:{query}:{datetime.date.today().isoformat()}")

    if _is_cache_fresh(conn, key):
        cached = _get_cached(conn, key)
        if cached:
            print(f"  [CACHE HIT] {ticker}")
            return cached

    cost = _estimate_search_cost()
    if not check_budget(cost):
        print(f"  [BUDGET BLOCKED] {ticker} — skipping")
        return []

    print(f"  [API CALL] Searching for {ticker} ({SEARCH_MODE} mode, ${cost:.4f})")

    try:
        results = client.search(
            query=query,
            max_results=MAX_RESULTS_PER_QUERY,
        )

        items = []
        for doc in results:
            item = {
                "id": getattr(doc, "id", "") or hashlib.md5(str(doc).encode()).hexdigest(),
                "ticker": ticker,
                "title": getattr(doc, "title", ""),
                "source": getattr(doc, "source", ""),
                "published_at": str(getattr(doc, "published_at", "")),
                "snippet": getattr(doc, "snippet", ""),
                "sentiment_score": getattr(doc, "sentiment_score", 0.0),
                "sentiment_label": getattr(doc, "sentiment_label", "neutral"),
                "relevance": getattr(doc, "relevance", 0.0),
                "category": getattr(doc, "category", ""),
                "url": getattr(doc, "url", ""),
            }
            items.append(item)

            # Store in DB
            conn.execute(
                """INSERT OR REPLACE INTO news_items
                   (id, ticker, title, source, published_at, snippet,
                    sentiment_score, sentiment_label, relevance, category, url, fetched_at)
                   VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)""",
                (
                    item["id"], ticker, item["title"], item["source"],
                    item["published_at"], item["snippet"], item["sentiment_score"],
                    item["sentiment_label"], item["relevance"], item["category"],
                    item["url"], datetime.datetime.utcnow().isoformat(),
                ),
            )

        conn.commit()
        _set_cache(conn, key, query, items)
        log_cost("search_api", cost, query)
        return items

    except Exception as e:
        print(f"  [ERROR] {ticker}: {e}")
        log_cost("search_api", cost, f"FAILED: {query}")
        return []


def fetch_all(use_mock: bool = False) -> dict:
    """
    Fetch news for all watchlist tickers.
    Set use_mock=True to generate sample data without API calls.
    Returns dict mapping ticker -> list of news items.
    """
    conn = _init_cache()

    if use_mock:
        print("Using MOCK data (no API calls)")
        return _generate_mock_data(conn)

    client = _get_bigdata_client()
    if not client:
        print("No BigData client available. Use --mock for demo data.")
        return {}

    all_results = {}
    print(f"Fetching news for {len(WATCHLIST)} tickers...")
    for stock in WATCHLIST:
        items = fetch_news_for_ticker(client, stock["ticker"], stock["name"], conn)
        all_results[stock["ticker"]] = items

    conn.close()
    return all_results


def _generate_mock_data(conn: sqlite3.Connection) -> dict:
    """Generate realistic mock data for demo purposes (no API cost)."""
    import random

    mock_sources = ["Reuters", "Bloomberg", "CNBC", "WSJ", "Financial Times", "MarketWatch"]
    mock_categories = ["earnings", "market", "analyst", "regulatory", "product"]

    all_results = {}
    now = datetime.datetime.utcnow()

    for stock in WATCHLIST:
        items = []
        for i in range(random.randint(3, 8)):
            sentiment = round(random.uniform(-0.8, 0.9), 2)
            label = "positive" if sentiment > 0.2 else ("negative" if sentiment < -0.2 else "neutral")
            published = now - datetime.timedelta(hours=random.randint(1, 72))
            item = {
                "id": f"mock_{stock['ticker']}_{i}",
                "ticker": stock["ticker"],
                "title": f"{stock['name']} {random.choice(['beats expectations', 'faces headwinds', 'announces expansion', 'reports mixed results', 'upgrades outlook'])}",
                "source": random.choice(mock_sources),
                "published_at": published.isoformat(),
                "snippet": f"Analysis of {stock['name']} ({stock['ticker']}) indicates {label} market sentiment based on recent developments...",
                "sentiment_score": sentiment,
                "sentiment_label": label,
                "relevance": round(random.uniform(0.6, 0.99), 2),
                "category": random.choice(mock_categories),
                "url": "",
            }
            items.append(item)

            conn.execute(
                """INSERT OR REPLACE INTO news_items
                   (id, ticker, title, source, published_at, snippet,
                    sentiment_score, sentiment_label, relevance, category, url, fetched_at)
                   VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)""",
                (
                    item["id"], stock["ticker"], item["title"], item["source"],
                    item["published_at"], item["snippet"], item["sentiment_score"],
                    item["sentiment_label"], item["relevance"], item["category"],
                    item["url"], now.isoformat(),
                ),
            )

        conn.commit()
        all_results[stock["ticker"]] = items

    conn.close()
    return all_results


def get_all_news_from_cache() -> list:
    """Read all stored news items from the cache database."""
    conn = sqlite3.connect(CACHE_DB_PATH)
    conn.row_factory = sqlite3.Row
    rows = conn.execute(
        "SELECT * FROM news_items ORDER BY published_at DESC"
    ).fetchall()
    conn.close()
    return [dict(r) for r in rows]


if __name__ == "__main__":
    import sys

    use_mock = "--mock" in sys.argv
    results = fetch_all(use_mock=use_mock)
    total = sum(len(v) for v in results.values())
    print(f"\nFetched {total} news items across {len(results)} tickers")

    from cost_tracker import get_spend_summary

    summary = get_spend_summary()
    print(f"Today's spend: ${summary['today_usd']:.4f} / ${summary['daily_budget_usd']:.2f}")
