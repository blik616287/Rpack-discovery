"""
Cost tracking with daily budget enforcement.
Logs every API call and blocks requests when the daily limit is reached.
"""

import sqlite3
import datetime
from config import CACHE_DB_PATH, DAILY_BUDGET_USD


def _get_conn():
    conn = sqlite3.connect(CACHE_DB_PATH)
    conn.execute("""
        CREATE TABLE IF NOT EXISTS cost_log (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            timestamp TEXT NOT NULL,
            api_name TEXT NOT NULL,
            query TEXT,
            cost_usd REAL NOT NULL
        )
    """)
    conn.commit()
    return conn


def log_cost(api_name: str, cost_usd: float, query: str = ""):
    conn = _get_conn()
    conn.execute(
        "INSERT INTO cost_log (timestamp, api_name, query, cost_usd) VALUES (?, ?, ?, ?)",
        (datetime.datetime.utcnow().isoformat(), api_name, query, cost_usd),
    )
    conn.commit()
    conn.close()


def get_today_spend() -> float:
    conn = _get_conn()
    today = datetime.date.today().isoformat()
    row = conn.execute(
        "SELECT COALESCE(SUM(cost_usd), 0) FROM cost_log WHERE timestamp >= ?",
        (today,),
    ).fetchone()
    conn.close()
    return row[0]


def check_budget(estimated_cost: float) -> bool:
    """Returns True if the estimated cost fits within today's remaining budget."""
    spent = get_today_spend()
    remaining = DAILY_BUDGET_USD - spent
    if estimated_cost > remaining:
        print(
            f"BUDGET BLOCKED: Today's spend ${spent:.4f} + request ${estimated_cost:.4f} "
            f"exceeds daily limit ${DAILY_BUDGET_USD:.2f} "
            f"(remaining: ${remaining:.4f})"
        )
        return False
    return True


def get_spend_summary() -> dict:
    conn = _get_conn()
    today = datetime.date.today().isoformat()
    today_total = conn.execute(
        "SELECT COALESCE(SUM(cost_usd), 0) FROM cost_log WHERE timestamp >= ?",
        (today,),
    ).fetchone()[0]
    all_time = conn.execute(
        "SELECT COALESCE(SUM(cost_usd), 0) FROM cost_log"
    ).fetchone()[0]
    call_count = conn.execute(
        "SELECT COUNT(*) FROM cost_log WHERE timestamp >= ?", (today,)
    ).fetchone()[0]
    conn.close()
    return {
        "today_usd": today_total,
        "all_time_usd": all_time,
        "today_calls": call_count,
        "daily_budget_usd": DAILY_BUDGET_USD,
        "remaining_usd": DAILY_BUDGET_USD - today_total,
    }
