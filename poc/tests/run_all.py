"""
Run all financial use case tests and produce a summary report.
"""

import sys
import os

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))

from test_earnings_sentiment import run_test as test_earnings
from test_cost_projection import run_test as test_costs
from test_sector_contagion import run_test as test_contagion
from test_source_quality import run_test as test_sources
from test_shoulder_tap_accuracy import run_test as test_shoulder_tap
from test_breaking_news_latency import run_test as test_latency


def main():
    print()
    print("╔══════════════════════════════════════════════════════════════════╗")
    print("║       RAVENPACK / BIGDATA.COM — FINANCIAL USE CASE TESTS       ║")
    print("║                    Full Test Suite Report                       ║")
    print("╚══════════════════════════════════════════════════════════════════╝")
    print()

    tests = [
        ("1. Earnings Sentiment Impact", test_earnings),
        ("2. Cost Projection", test_costs),
        ("3. Sector Contagion", test_contagion),
        ("4. Source Quality", test_sources),
        ("5. Shoulder Tap Accuracy", test_shoulder_tap),
        ("6. Breaking News Latency", test_latency),
    ]

    results = {}
    for name, test_fn in tests:
        print(f"\n{'#' * 70}")
        print(f"# RUNNING: {name}")
        print(f"{'#' * 70}\n")
        try:
            results[name] = test_fn()
            print(f"\n✓ {name} — COMPLETE")
        except Exception as e:
            print(f"\n✗ {name} — FAILED: {e}")
            results[name] = None

    print(f"\n{'=' * 70}")
    print("SUITE SUMMARY")
    print(f"{'=' * 70}")
    passed = sum(1 for v in results.values() if v is not None)
    print(f"  Tests run:    {len(tests)}")
    print(f"  Passed:       {passed}")
    print(f"  Failed:       {len(tests) - passed}")
    print()
    print("  All tests use simulated data. To validate with real data,")
    print("  configure BigData API credentials and remove --mock flag.")
    print()


if __name__ == "__main__":
    main()
