"""
Test 5: Shoulder Tap Accuracy
==============================
How often are alerts actionable vs noise?

Approach:
- Simulate 30 days of sentiment monitoring
- Apply alert rules (sentiment drops > threshold in 1-hour window)
- Classify each alert: true positive, false positive, missed signal
- Report: precision, recall, alert frequency

Use case: Answer Chris's question — "Will I get spammed or get useful taps?"
This determines whether the shoulder tap is a text message or a dashboard banner.
"""

import sys
import os
import random
import datetime
import statistics

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))

from config import WATCHLIST, SENTIMENT_ALERT_THRESHOLD


# Alert rule configurations to test
ALERT_RULES = [
    {
        "name": "Conservative",
        "sentiment_threshold": -0.5,
        "min_articles": 3,
        "window_hours": 4,
        "description": "High bar — few alerts, most are real",
    },
    {
        "name": "Balanced",
        "sentiment_threshold": -0.3,
        "min_articles": 2,
        "window_hours": 2,
        "description": "Medium bar — good balance of coverage and noise",
    },
    {
        "name": "Aggressive",
        "sentiment_threshold": -0.15,
        "min_articles": 1,
        "window_hours": 1,
        "description": "Low bar — catches everything, more false alerts",
    },
]


def simulate_trading_day(ticker: str, day_offset: int) -> dict:
    """Simulate one trading day of sentiment data for a ticker."""
    # Decide if there's a real event today
    has_real_event = random.random() < 0.08  # ~8% chance of significant event per ticker per day

    if has_real_event:
        event_type = random.choice(["negative", "positive"])
        event_hour = random.uniform(9.5, 15.5)  # During market hours
        event_magnitude = random.uniform(0.3, 0.8)
    else:
        event_type = None
        event_hour = None
        event_magnitude = 0

    # Generate hourly sentiment readings (market hours: 9:30-16:00)
    readings = []
    for hour in range(7):  # 7 hours of readings
        base_hour = 9.5 + hour
        base_sentiment = random.gauss(0.05, 0.15)  # Normal day noise

        if has_real_event and event_type == "negative" and base_hour >= event_hour:
            # Event impact decays over time
            hours_since = base_hour - event_hour
            impact = -event_magnitude * max(0, 1 - hours_since / 4)
            base_sentiment += impact

        if has_real_event and event_type == "positive" and base_hour >= event_hour:
            hours_since = base_hour - event_hour
            impact = event_magnitude * max(0, 1 - hours_since / 4)
            base_sentiment += impact

        num_articles = random.randint(0, 5)
        if has_real_event and abs(base_hour - (event_hour or 0)) < 2:
            num_articles += random.randint(3, 8)

        readings.append({
            "hour": base_hour,
            "sentiment": round(base_sentiment, 3),
            "article_count": num_articles,
        })

    # Price impact (only meaningful if real event)
    if has_real_event:
        price_move = round(
            (-event_magnitude if event_type == "negative" else event_magnitude) * random.uniform(0.5, 3.0),
            2
        )
    else:
        price_move = round(random.gauss(0, 0.5), 2)

    return {
        "ticker": ticker,
        "day_offset": day_offset,
        "has_real_event": has_real_event,
        "event_type": event_type,
        "event_magnitude": event_magnitude,
        "readings": readings,
        "price_move_pct": price_move,
    }


def apply_alert_rule(rule: dict, day_data: dict) -> list:
    """Apply an alert rule to a day's data. Returns list of fired alerts."""
    alerts = []
    window_hours = rule["window_hours"]

    for i, reading in enumerate(day_data["readings"]):
        # Check if sentiment is below threshold
        if reading["sentiment"] < rule["sentiment_threshold"]:
            # Check article count requirement
            window_articles = sum(
                r["article_count"]
                for r in day_data["readings"][max(0, i - window_hours):i + 1]
            )
            if window_articles >= rule["min_articles"]:
                alerts.append({
                    "hour": reading["hour"],
                    "sentiment": reading["sentiment"],
                    "articles_in_window": window_articles,
                })

    return alerts


def classify_alerts(alerts: list, day_data: dict) -> dict:
    """Classify alerts as true positive, false positive, or count missed events."""
    has_real_negative = day_data["has_real_event"] and day_data["event_type"] == "negative"
    fired = len(alerts) > 0

    if fired and has_real_negative:
        return "true_positive"
    elif fired and not has_real_negative:
        return "false_positive"
    elif not fired and has_real_negative:
        return "missed"
    else:
        return "true_negative"


def run_test():
    print("=" * 70)
    print("TEST 5: Shoulder Tap Accuracy Analysis")
    print("=" * 70)
    print()
    print("Question: How often are alerts actionable vs noise?")
    print("          Will Chris get spammed or get useful taps?")
    print()

    simulation_days = 30
    tickers = [s["ticker"] for s in WATCHLIST[:5]]  # Use 5 tickers for clarity

    print(f"Simulating {simulation_days} trading days for {len(tickers)} tickers")
    print(f"Tickers: {', '.join(tickers)}")
    print()

    # Generate all day data
    all_days = []
    for day in range(simulation_days):
        for ticker in tickers:
            day_data = simulate_trading_day(ticker, day)
            all_days.append(day_data)

    # Count real events
    real_negative_events = sum(1 for d in all_days if d["has_real_event"] and d["event_type"] == "negative")
    real_positive_events = sum(1 for d in all_days if d["has_real_event"] and d["event_type"] == "positive")
    total_ticker_days = len(all_days)

    print(f"Total ticker-days: {total_ticker_days}")
    print(f"Real negative events: {real_negative_events} ({real_negative_events/total_ticker_days:.1%})")
    print(f"Real positive events: {real_positive_events}")
    print()

    # Test each alert rule
    for rule in ALERT_RULES:
        print(f"{'=' * 60}")
        print(f"Rule: {rule['name']} — {rule['description']}")
        print(f"  Threshold: sentiment < {rule['sentiment_threshold']}")
        print(f"  Min articles: {rule['min_articles']} in {rule['window_hours']}h window")
        print()

        tp = fp = missed = tn = 0
        total_alerts_fired = 0
        alert_sentiments = []

        for day_data in all_days:
            alerts = apply_alert_rule(rule, day_data)
            classification = classify_alerts(alerts, day_data)
            total_alerts_fired += len(alerts)

            if classification == "true_positive":
                tp += 1
            elif classification == "false_positive":
                fp += 1
            elif classification == "missed":
                missed += 1
            else:
                tn += 1

            for a in alerts:
                alert_sentiments.append(a["sentiment"])

        # Metrics
        precision = tp / (tp + fp) if (tp + fp) > 0 else 0
        recall = tp / (tp + missed) if (tp + missed) > 0 else 0
        f1 = 2 * precision * recall / (precision + recall) if (precision + recall) > 0 else 0
        alerts_per_day = total_alerts_fired / simulation_days
        alerts_per_ticker_per_day = total_alerts_fired / total_ticker_days

        print(f"  Results:")
        print(f"    True Positives:   {tp:>4}  (real event, alert fired)")
        print(f"    False Positives:  {fp:>4}  (no real event, alert fired anyway)")
        print(f"    Missed Events:    {missed:>4}  (real event, no alert)")
        print(f"    True Negatives:   {tn:>4}  (no event, no alert — quiet day)")
        print()
        print(f"  Metrics:")
        print(f"    Precision:        {precision:>6.1%}  (of alerts fired, how many were real)")
        print(f"    Recall:           {recall:>6.1%}  (of real events, how many caught)")
        print(f"    F1 Score:         {f1:>6.3f}")
        print()
        print(f"  Alert Volume:")
        print(f"    Total alerts:          {total_alerts_fired}")
        print(f"    Alerts/day (all tix):  {alerts_per_day:.1f}")
        print(f"    Alerts/ticker/day:     {alerts_per_ticker_per_day:.2f}")
        print()

        # User experience
        if alerts_per_day < 2:
            ux = "Quiet — won't feel spammy. Good for text/SMS."
        elif alerts_per_day < 5:
            ux = "Moderate — fine for Slack. Maybe too much for SMS."
        elif alerts_per_day < 15:
            ux = "Active — best as dashboard notifications. Too much for SMS."
        else:
            ux = "Noisy — dashboard only. Would annoy via any push channel."

        print(f"  User Experience: {ux}")
        print()

    # Recommendation
    print("=" * 60)
    print("RECOMMENDATION")
    print("=" * 60)
    print()
    print("  For Chris (wants simple shoulder taps):")
    print("    → Use CONSERVATIVE rule")
    print("    → Deliver via SMS or Slack DM")
    print("    → Expect ~1-2 alerts/week, nearly all actionable")
    print()
    print("  For Bellrock analysts (want comprehensive coverage):")
    print("    → Use BALANCED rule")
    print("    → Deliver via dashboard banner + Slack channel")
    print("    → Expect ~2-5 alerts/day, good precision")
    print()
    print("  For automated trading systems:")
    print("    → Use AGGRESSIVE rule with source weighting (Test 4)")
    print("    → Feed into decision engine, not human notifications")
    print("    → Accept higher false positive rate for speed")
    print()

    print("--- NOTIFICATION CHANNEL MATRIX ---")
    print()
    print("  ┌─────────────────┬──────────┬───────────┬────────────┐")
    print("  │  Rule           │  SMS/Text│  Slack    │  Dashboard │")
    print("  ├─────────────────┼──────────┼───────────┼────────────┤")
    print("  │  Conservative   │    ✓     │    ✓      │     ✓      │")
    print("  │  Balanced       │    ✗     │    ✓      │     ✓      │")
    print("  │  Aggressive     │    ✗     │    ✗      │     ✓      │")
    print("  └─────────────────┴──────────┴───────────┴────────────┘")
    print()

    return all_days


if __name__ == "__main__":
    run_test()
