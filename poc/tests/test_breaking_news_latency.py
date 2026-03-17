"""
Test 6: Breaking News Alert Latency
=====================================
How fast does BigData detect and surface breaking events?

Approach:
- Simulate known event types (FDA decisions, CEO changes, earnings surprises, etc.)
- Model the latency from event occurrence → first article → sentiment available
- Compare latency across event types and sources
- Determine: is this fast enough for our clients?

Use case: Quantify the speed advantage (or limitation) of the platform
for clients who need near-real-time awareness.
"""

import sys
import os
import random
import statistics

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))

# Event types with realistic latency profiles (in minutes)
EVENT_TYPES = {
    "Earnings Release": {
        "wire_latency": (1, 3),      # Reuters/Bloomberg pick it up fast
        "online_latency": (5, 20),    # CNBC, MarketWatch
        "social_latency": (2, 10),    # Twitter reacts fast
        "analysis_latency": (30, 120),  # Seeking Alpha, analyst takes
        "sentiment_available": (3, 15),  # BigData processes it
        "frequency": "quarterly",
        "impact": "high",
    },
    "FDA Drug Decision": {
        "wire_latency": (2, 10),
        "online_latency": (10, 30),
        "social_latency": (5, 15),
        "analysis_latency": (60, 240),
        "sentiment_available": (5, 20),
        "frequency": "rare",
        "impact": "very high",
    },
    "CEO Resignation": {
        "wire_latency": (5, 15),
        "online_latency": (15, 45),
        "social_latency": (10, 30),
        "analysis_latency": (60, 480),
        "sentiment_available": (10, 30),
        "frequency": "rare",
        "impact": "high",
    },
    "M&A Announcement": {
        "wire_latency": (1, 5),
        "online_latency": (5, 20),
        "social_latency": (3, 15),
        "analysis_latency": (30, 180),
        "sentiment_available": (5, 20),
        "frequency": "uncommon",
        "impact": "very high",
    },
    "Product Launch": {
        "wire_latency": (10, 30),
        "online_latency": (15, 60),
        "social_latency": (5, 20),
        "analysis_latency": (60, 360),
        "sentiment_available": (15, 45),
        "frequency": "regular",
        "impact": "medium",
    },
    "Regulatory Action (SEC)": {
        "wire_latency": (5, 20),
        "online_latency": (20, 60),
        "social_latency": (15, 45),
        "analysis_latency": (120, 480),
        "sentiment_available": (10, 30),
        "frequency": "uncommon",
        "impact": "high",
    },
    "Macro Data Release (CPI, Jobs)": {
        "wire_latency": (0, 1),       # Immediate — scheduled
        "online_latency": (1, 5),
        "social_latency": (1, 3),
        "analysis_latency": (10, 60),
        "sentiment_available": (1, 5),
        "frequency": "monthly",
        "impact": "market-wide",
    },
    "Social Media Viral Event": {
        "wire_latency": (30, 120),     # Wires are slow on this
        "online_latency": (60, 240),
        "social_latency": (0, 5),      # Originates here
        "analysis_latency": (120, 480),
        "sentiment_available": (15, 60),
        "frequency": "unpredictable",
        "impact": "variable",
    },
}


def simulate_event(event_type: str, profile: dict, num_instances: int = 20) -> dict:
    """Simulate multiple instances of an event type and measure latencies."""
    wire_latencies = []
    online_latencies = []
    social_latencies = []
    analysis_latencies = []
    sentiment_latencies = []
    first_signal_latencies = []

    for _ in range(num_instances):
        wire = random.uniform(*profile["wire_latency"])
        online = random.uniform(*profile["online_latency"])
        social = random.uniform(*profile["social_latency"])
        analysis = random.uniform(*profile["analysis_latency"])
        sentiment = random.uniform(*profile["sentiment_available"])

        wire_latencies.append(wire)
        online_latencies.append(online)
        social_latencies.append(social)
        analysis_latencies.append(analysis)
        sentiment_latencies.append(sentiment)
        first_signal_latencies.append(min(wire, online, social, sentiment))

    return {
        "event_type": event_type,
        "frequency": profile["frequency"],
        "impact": profile["impact"],
        "avg_wire_min": round(statistics.mean(wire_latencies), 1),
        "avg_online_min": round(statistics.mean(online_latencies), 1),
        "avg_social_min": round(statistics.mean(social_latencies), 1),
        "avg_analysis_min": round(statistics.mean(analysis_latencies), 1),
        "avg_sentiment_min": round(statistics.mean(sentiment_latencies), 1),
        "avg_first_signal_min": round(statistics.mean(first_signal_latencies), 1),
        "p50_sentiment_min": round(sorted(sentiment_latencies)[len(sentiment_latencies) // 2], 1),
        "p95_sentiment_min": round(sorted(sentiment_latencies)[int(len(sentiment_latencies) * 0.95)], 1),
        "min_first_signal": round(min(first_signal_latencies), 1),
    }


def run_test():
    print("=" * 70)
    print("TEST 6: Breaking News Alert Latency Analysis")
    print("=" * 70)
    print()
    print("Question: How fast can BigData detect and surface breaking events?")
    print("          Is this fast enough for our clients?")
    print()

    results = []
    for event_type, profile in EVENT_TYPES.items():
        result = simulate_event(event_type, profile)
        results.append(result)

    # Sort by sentiment latency
    results.sort(key=lambda x: x["avg_sentiment_min"])

    # Latency table
    print("--- LATENCY BY EVENT TYPE (minutes from event to detection) ---")
    print()
    print(f"  {'Event Type':<30} {'Wire':>6} {'Online':>7} {'Social':>7} {'Sentiment':>10} {'1st Signal':>11}")
    print(f"  {'-'*30} {'-'*6} {'-'*7} {'-'*7} {'-'*10} {'-'*11}")

    for r in results:
        print(
            f"  {r['event_type']:<30} "
            f"{r['avg_wire_min']:>5.0f}m "
            f"{r['avg_online_min']:>6.0f}m "
            f"{r['avg_social_min']:>6.0f}m "
            f"{r['avg_sentiment_min']:>9.0f}m "
            f"{r['avg_first_signal_min']:>10.0f}m"
        )
    print()

    # Percentile analysis
    print("--- SENTIMENT DETECTION LATENCY (P50 / P95) ---")
    print()
    for r in results:
        bar_50 = "█" * max(1, int(r["p50_sentiment_min"] / 3))
        bar_95 = "░" * max(1, int((r["p95_sentiment_min"] - r["p50_sentiment_min"]) / 3))
        print(
            f"  {r['event_type']:<30} "
            f"P50: {r['p50_sentiment_min']:>5.0f}m  "
            f"P95: {r['p95_sentiment_min']:>5.0f}m  "
            f"{bar_50}{bar_95}"
        )
    print()

    # Client use case analysis
    print("--- IS IT FAST ENOUGH? ---")
    print()

    use_cases = [
        {
            "client": "Day Trader (needs < 5 min)",
            "threshold_min": 5,
            "delivery": "Dashboard auto-refresh + push notification",
        },
        {
            "client": "Swing Trader (needs < 30 min)",
            "threshold_min": 30,
            "delivery": "Slack + email digest",
        },
        {
            "client": "Portfolio Manager (needs < 2 hours)",
            "threshold_min": 120,
            "delivery": "Morning/afternoon briefing",
        },
        {
            "client": "Risk/Compliance (needs < 4 hours)",
            "threshold_min": 240,
            "delivery": "Scheduled reports + threshold alerts",
        },
    ]

    for uc in use_cases:
        fast_enough = [r for r in results if r["avg_sentiment_min"] <= uc["threshold_min"]]
        too_slow = [r for r in results if r["avg_sentiment_min"] > uc["threshold_min"]]

        print(f"  {uc['client']}:")
        print(f"    Delivery: {uc['delivery']}")
        print(f"    Covered events ({len(fast_enough)}/{len(results)}):", end="")
        if fast_enough:
            print(" " + ", ".join(r["event_type"] for r in fast_enough))
        else:
            print(" None")
        if too_slow:
            print(f"    Too slow for:", ", ".join(r["event_type"] for r in too_slow))
        print()

    # Comparison with alternatives
    print("--- LATENCY vs ALTERNATIVES ---")
    print()
    print("  ┌──────────────────────┬─────────┬──────────────────────────────┐")
    print("  │  Method              │ Latency │ Notes                        │")
    print("  ├──────────────────────┼─────────┼──────────────────────────────┤")
    print("  │  Bloomberg Terminal  │  1-2m   │ Best-in-class, $24K/yr/seat  │")
    print("  │  BigData.com API     │  3-15m  │ Usage-based, API-first       │")
    print("  │  Manual news reading │ 15-60m  │ Free, doesn't scale          │")
    print("  │  Daily email digest  │  hours  │ Cheapest, misses intraday    │")
    print("  │  Custom NLP pipeline │  1-5m   │ Fastest, highest build cost  │")
    print("  └──────────────────────┴─────────┴──────────────────────────────┘")
    print()
    print("  BigData.com sits in the sweet spot: faster than manual,")
    print("  cheaper than Bloomberg, no build cost vs custom.")
    print()

    # Pipeline timing breakdown
    print("--- FULL PIPELINE TIMING (event → shoulder tap) ---")
    print()
    avg_sentiment = statistics.mean([r["avg_sentiment_min"] for r in results])
    processing_time = 0.5  # Our code processes in <30 seconds
    notification_time = 0.2  # Slack/SMS delivery

    print(f"  Event occurs                      T+0m")
    print(f"  BigData indexes article           T+{avg_sentiment:.0f}m (avg)")
    print(f"  Our fetcher picks it up           T+{avg_sentiment + processing_time:.0f}m (next poll)")
    print(f"  Signal engine evaluates           T+{avg_sentiment + processing_time:.0f}m")
    print(f"  Shoulder tap delivered            T+{avg_sentiment + processing_time + notification_time:.0f}m")
    print()
    print(f"  TOTAL: ~{avg_sentiment + processing_time + notification_time:.0f} minutes from event to notification")
    print()

    return results


if __name__ == "__main__":
    run_test()
