"""
Test 2: Cost Projection
========================
What will this actually cost a client per month?

Simulates realistic usage patterns and produces the cost spreadsheet
Alex wanted to take to clients.

Scenarios:
  A) Light: 15 tickers, 2 refreshes/day, search only
  B) Moderate: 50 tickers, every 30 min during market hours, search + occasional research agent
  C) Heavy: 200 tickers, every 15 min, search + research agent + web search
  D) Danger Zone: 500 tickers, continuous, full research agent (Andy's $10K/day scenario)

Use case: "Here's what it costs. At this price point, we build custom."
"""

import sys
import os

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))

from config import (
    COST_PER_SEARCH_FAST,
    COST_PER_SEARCH_SMART,
    COST_PER_SEARCH_BATCH,
    COST_PER_M_INPUT_TOKENS,
    COST_PER_M_OUTPUT_TOKENS,
)

TRADING_DAYS_PER_MONTH = 21
MARKET_HOURS = 6.5  # NYSE hours


def calc_search_cost(
    num_tickers: int,
    refreshes_per_day: int,
    mode: str = "fast",
    trading_days: int = TRADING_DAYS_PER_MONTH,
) -> dict:
    cost_per_query = {
        "fast": COST_PER_SEARCH_FAST,
        "smart": COST_PER_SEARCH_SMART,
        "batch": COST_PER_SEARCH_BATCH,
    }[mode]

    queries_per_day = num_tickers * refreshes_per_day
    daily_cost = queries_per_day * cost_per_query
    monthly_cost = daily_cost * trading_days

    return {
        "queries_per_day": queries_per_day,
        "daily_cost": daily_cost,
        "monthly_cost": monthly_cost,
        "mode": mode,
    }


def calc_research_agent_cost(
    queries_per_day: int,
    avg_input_tokens: int = 5000,
    avg_output_tokens: int = 3000,
    web_searches_per_query: int = 0,
    trading_days: int = TRADING_DAYS_PER_MONTH,
) -> dict:
    input_cost_per_query = (avg_input_tokens / 1_000_000) * COST_PER_M_INPUT_TOKENS
    output_cost_per_query = (avg_output_tokens / 1_000_000) * COST_PER_M_OUTPUT_TOKENS
    web_cost_per_query = web_searches_per_query * 0.03  # $30/1000

    cost_per_query = input_cost_per_query + output_cost_per_query + web_cost_per_query
    daily_cost = queries_per_day * cost_per_query
    monthly_cost = daily_cost * trading_days

    return {
        "cost_per_query": cost_per_query,
        "daily_cost": daily_cost,
        "monthly_cost": monthly_cost,
        "avg_input_tokens": avg_input_tokens,
        "avg_output_tokens": avg_output_tokens,
    }


def run_scenario(name: str, description: str, params: dict) -> dict:
    num_tickers = params["num_tickers"]
    refreshes_per_day = params["refreshes_per_day"]
    search_mode = params.get("search_mode", "fast")
    research_queries_per_day = params.get("research_queries_per_day", 0)
    avg_input_tokens = params.get("avg_input_tokens", 5000)
    avg_output_tokens = params.get("avg_output_tokens", 3000)
    web_searches_per_query = params.get("web_searches_per_query", 0)

    search = calc_search_cost(num_tickers, refreshes_per_day, search_mode)
    research = calc_research_agent_cost(
        research_queries_per_day, avg_input_tokens, avg_output_tokens, web_searches_per_query
    )

    total_daily = search["daily_cost"] + research["daily_cost"]
    total_monthly = search["monthly_cost"] + research["monthly_cost"]
    total_annual = total_monthly * 12

    return {
        "name": name,
        "description": description,
        "params": params,
        "search": search,
        "research": research,
        "total_daily": total_daily,
        "total_monthly": total_monthly,
        "total_annual": total_annual,
    }


def format_currency(val: float) -> str:
    if val >= 1000:
        return f"${val:,.0f}"
    elif val >= 1:
        return f"${val:.2f}"
    else:
        return f"${val:.4f}"


def run_test():
    print("=" * 70)
    print("TEST 2: Cost Projection Analysis")
    print("=" * 70)
    print()
    print("Simulating realistic usage patterns to project monthly costs.")
    print(f"Assumptions: {TRADING_DAYS_PER_MONTH} trading days/month, {MARKET_HOURS}h market hours")
    print()

    scenarios = [
        run_scenario(
            "A) Light — Analyst Dashboard",
            "15 tickers, check twice daily, fast search only",
            {
                "num_tickers": 15,
                "refreshes_per_day": 2,
                "search_mode": "fast",
                "research_queries_per_day": 0,
            },
        ),
        run_scenario(
            "B) Moderate — Active Monitoring",
            "50 tickers, every 30 min (13x/day), fast search + 5 research queries",
            {
                "num_tickers": 50,
                "refreshes_per_day": 13,
                "search_mode": "fast",
                "research_queries_per_day": 5,
                "avg_input_tokens": 5000,
                "avg_output_tokens": 3000,
            },
        ),
        run_scenario(
            "C) Heavy — Trading Desk",
            "200 tickers, every 15 min (26x/day), smart search + 20 research + web",
            {
                "num_tickers": 200,
                "refreshes_per_day": 26,
                "search_mode": "smart",
                "research_queries_per_day": 20,
                "avg_input_tokens": 8000,
                "avg_output_tokens": 5000,
                "web_searches_per_query": 3,
            },
        ),
        run_scenario(
            "D) Danger Zone — Andy's Nightmare",
            "500 tickers, every 5 min (78x/day), smart search + 100 research + heavy web",
            {
                "num_tickers": 500,
                "refreshes_per_day": 78,
                "search_mode": "smart",
                "research_queries_per_day": 100,
                "avg_input_tokens": 10000,
                "avg_output_tokens": 8000,
                "web_searches_per_query": 5,
            },
        ),
    ]

    # Summary table
    print("=" * 70)
    print(f"  {'Scenario':<35} {'Daily':>10} {'Monthly':>10} {'Annual':>12}")
    print(f"  {'-'*35} {'-'*10} {'-'*10} {'-'*12}")
    for s in scenarios:
        print(
            f"  {s['name']:<35} "
            f"{format_currency(s['total_daily']):>10} "
            f"{format_currency(s['total_monthly']):>10} "
            f"{format_currency(s['total_annual']):>12}"
        )
    print("=" * 70)
    print()

    # Detailed breakdown per scenario
    for s in scenarios:
        print(f"--- {s['name']} ---")
        print(f"  {s['description']}")
        print()
        print(f"  Search API ({s['search']['mode']} mode):")
        print(f"    Queries/day:   {s['search']['queries_per_day']:,}")
        print(f"    Daily cost:    {format_currency(s['search']['daily_cost'])}")
        print(f"    Monthly cost:  {format_currency(s['search']['monthly_cost'])}")
        print()
        if s["research"]["daily_cost"] > 0:
            print(f"  Research Agent API:")
            print(f"    Queries/day:       {s['params']['research_queries_per_day']}")
            print(f"    Avg tokens/query:  {s['research']['avg_input_tokens']:,} in / {s['research']['avg_output_tokens']:,} out")
            print(f"    Cost/query:        {format_currency(s['research']['cost_per_query'])}")
            print(f"    Daily cost:        {format_currency(s['research']['daily_cost'])}")
            print(f"    Monthly cost:      {format_currency(s['research']['monthly_cost'])}")
            print()
        print(f"  TOTAL:  {format_currency(s['total_daily'])}/day  |  "
              f"{format_currency(s['total_monthly'])}/month  |  "
              f"{format_currency(s['total_annual'])}/year")
        print()

    # Break-even analysis
    print("=" * 70)
    print("BREAK-EVEN ANALYSIS: When to Build Custom")
    print("=" * 70)
    print()
    print("  Custom NLP infrastructure (estimated build cost):")
    print("    - Development:     80-160 hours @ $200/hr = $16,000-$32,000")
    print("    - Cloud infra:     $500-2,000/month (GPU for NLP models)")
    print("    - Maintenance:     $1,000-3,000/month (ops + model updates)")
    print("    - Data feeds:      $500-5,000/month (raw news/social APIs)")
    print()
    print("  Monthly cost of custom: ~$2,000-$10,000/month + upfront build")
    print()

    moderate = scenarios[1]
    heavy = scenarios[2]
    danger = scenarios[3]

    custom_low = 2000
    custom_high = 10000
    build_cost = 24000  # midpoint

    print(f"  Scenario B (Moderate): {format_currency(moderate['total_monthly'])}/mo")
    print(f"    → BigData is cheaper. No reason to build custom.")
    print()
    print(f"  Scenario C (Heavy): {format_currency(heavy['total_monthly'])}/mo")
    if heavy["total_monthly"] > custom_low:
        months_to_roi = build_cost / (heavy["total_monthly"] - custom_low)
        print(f"    → Custom breaks even in ~{months_to_roi:.0f} months (vs low-end custom)")
        print(f"    → THIS is the conversation point with the client.")
    else:
        print(f"    → BigData is still competitive with custom.")
    print()
    print(f"  Scenario D (Danger): {format_currency(danger['total_monthly'])}/mo")
    if danger["total_monthly"] > custom_high:
        months_to_roi = build_cost / (danger["total_monthly"] - custom_high)
        print(f"    → Custom pays for itself in ~{months_to_roi:.0f} months")
        print(f"    → DEFINITELY build custom at this scale.")
    print()

    # Client-ready summary
    print("=" * 70)
    print("CLIENT-READY COST SUMMARY")
    print("=" * 70)
    print()
    print("  ┌─────────────────────────────────────────────────────────────┐")
    print("  │  Usage Level     │  Monthly Cost  │  Recommendation        │")
    print("  ├─────────────────────────────────────────────────────────────┤")
    print(f"  │  Light (15 stocks)│  {format_currency(scenarios[0]['total_monthly']):>12}  │  Use BigData.com       │")
    print(f"  │  Moderate (50)    │  {format_currency(scenarios[1]['total_monthly']):>12}  │  Use BigData.com       │")
    print(f"  │  Heavy (200)      │  {format_currency(scenarios[2]['total_monthly']):>12}  │  Evaluate custom build │")
    print(f"  │  Extreme (500)    │  {format_currency(scenarios[3]['total_monthly']):>12}  │  Build custom infra    │")
    print("  └─────────────────────────────────────────────────────────────┘")
    print()

    return scenarios


if __name__ == "__main__":
    run_test()
