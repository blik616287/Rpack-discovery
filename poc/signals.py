"""
Sentiment rules engine and alert generation.
Scans cached news items and produces alerts based on configurable thresholds.
"""

import sqlite3
import datetime
from config import (
    CACHE_DB_PATH,
    SENTIMENT_ALERT_THRESHOLD,
    SENTIMENT_POSITIVE_THRESHOLD,
    WATCHLIST,
)


def get_ticker_sentiment_summary() -> list:
    """
    Compute average sentiment per ticker from cached news.
    Returns list of dicts sorted by sentiment (worst first).
    """
    conn = sqlite3.connect(CACHE_DB_PATH)

    ticker_names = {s["ticker"]: s["name"] for s in WATCHLIST}
    summaries = []

    for stock in WATCHLIST:
        rows = conn.execute(
            """SELECT sentiment_score, title, source, published_at
               FROM news_items
               WHERE ticker = ?
               ORDER BY published_at DESC""",
            (stock["ticker"],),
        ).fetchall()

        if not rows:
            continue

        scores = [r[0] for r in rows if r[0] is not None]
        avg_sentiment = sum(scores) / len(scores) if scores else 0.0
        latest = rows[0]

        summaries.append({
            "ticker": stock["ticker"],
            "name": ticker_names.get(stock["ticker"], stock["ticker"]),
            "avg_sentiment": round(avg_sentiment, 3),
            "article_count": len(rows),
            "latest_title": latest[1],
            "latest_source": latest[2],
            "latest_time": latest[3],
            "scores": scores,
        })

    conn.close()
    summaries.sort(key=lambda x: x["avg_sentiment"])
    return summaries


def generate_alerts(summaries: list = None) -> list:
    """
    Generate alerts from sentiment summaries.
    Returns list of alert dicts.
    """
    if summaries is None:
        summaries = get_ticker_sentiment_summary()

    alerts = []
    for s in summaries:
        if s["avg_sentiment"] < SENTIMENT_ALERT_THRESHOLD:
            alerts.append({
                "type": "negative",
                "ticker": s["ticker"],
                "name": s["name"],
                "sentiment": s["avg_sentiment"],
                "article_count": s["article_count"],
                "message": (
                    f"ALERT: {s['name']} ({s['ticker']}) sentiment at "
                    f"{s['avg_sentiment']:.2f} (threshold: {SENTIMENT_ALERT_THRESHOLD}). "
                    f"Based on {s['article_count']} articles. "
                    f"Latest: \"{s['latest_title']}\" — {s['latest_source']}"
                ),
                "timestamp": datetime.datetime.utcnow().isoformat(),
            })
        elif s["avg_sentiment"] > SENTIMENT_POSITIVE_THRESHOLD:
            alerts.append({
                "type": "positive",
                "ticker": s["ticker"],
                "name": s["name"],
                "sentiment": s["avg_sentiment"],
                "article_count": s["article_count"],
                "message": (
                    f"OPPORTUNITY: {s['name']} ({s['ticker']}) sentiment at "
                    f"{s['avg_sentiment']:.2f}. "
                    f"Based on {s['article_count']} articles."
                ),
                "timestamp": datetime.datetime.utcnow().isoformat(),
            })

    return alerts


if __name__ == "__main__":
    summaries = get_ticker_sentiment_summary()
    print(f"Sentiment summary for {len(summaries)} tickers:\n")
    for s in summaries:
        emoji = "🔴" if s["avg_sentiment"] < SENTIMENT_ALERT_THRESHOLD else (
            "🟢" if s["avg_sentiment"] > SENTIMENT_POSITIVE_THRESHOLD else "⚪"
        )
        print(f"  {emoji} {s['ticker']:6s} {s['avg_sentiment']:+.3f}  ({s['article_count']} articles)")

    alerts = generate_alerts(summaries)
    if alerts:
        print(f"\n{len(alerts)} alert(s):\n")
        for a in alerts:
            print(f"  [{a['type'].upper()}] {a['message']}")
    else:
        print("\nNo alerts triggered.")
