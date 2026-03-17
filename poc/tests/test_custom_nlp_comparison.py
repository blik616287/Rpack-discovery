"""
Test 7: BigData.com vs Custom NLP Pipeline — Full Comparison
==============================================================
Side-by-side comparison across every dimension that matters:
cost, build effort, latency, accuracy, scalability, and ownership.

This is the "should we build or buy?" analysis that determines
at what point you tell the client to move off BigData.

Use case: The spreadsheet Alex wanted + the technical architecture
Martin needs + the cost inflection Seth asked about.
"""

import sys
import os
import math

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))


# ── Custom NLP Stack Components ──────────────────────────────────────

CUSTOM_STACK = {
    "data_ingestion": {
        "name": "Data Ingestion Layer",
        "components": [
            {"name": "News API feeds (NewsAPI, Benzinga, Polygon.io)", "monthly_cost": 500, "setup_hours": 20},
            {"name": "SEC EDGAR filings (free, rate-limited)", "monthly_cost": 0, "setup_hours": 30},
            {"name": "Reddit API (free tier)", "monthly_cost": 0, "setup_hours": 15},
            {"name": "Twitter/X API (Basic)", "monthly_cost": 100, "setup_hours": 15},
            {"name": "Earnings call transcripts (Seeking Alpha / paid)", "monthly_cost": 200, "setup_hours": 10},
        ],
    },
    "nlp_processing": {
        "name": "NLP / Sentiment Engine",
        "components": [
            {"name": "FinBERT model (open-source, self-hosted)", "monthly_cost": 0, "setup_hours": 40},
            {"name": "GPU instance (AWS g5.xlarge or equivalent)", "monthly_cost": 850, "setup_hours": 10},
            {"name": "Entity recognition / NER pipeline", "monthly_cost": 0, "setup_hours": 30},
            {"name": "Sentiment scoring + calibration", "monthly_cost": 0, "setup_hours": 40},
            {"name": "LLM summarization (Claude API for research)", "monthly_cost": 300, "setup_hours": 15},
        ],
    },
    "data_storage": {
        "name": "Storage & Search",
        "components": [
            {"name": "PostgreSQL (RDS or self-hosted)", "monthly_cost": 100, "setup_hours": 10},
            {"name": "Elasticsearch / OpenSearch (document search)", "monthly_cost": 200, "setup_hours": 20},
            {"name": "Redis (caching / real-time)", "monthly_cost": 50, "setup_hours": 5},
            {"name": "S3 / object storage (raw documents)", "monthly_cost": 30, "setup_hours": 5},
        ],
    },
    "orchestration": {
        "name": "Orchestration & Scheduling",
        "components": [
            {"name": "Apache Airflow or Prefect", "monthly_cost": 0, "setup_hours": 25},
            {"name": "Message queue (RabbitMQ / SQS)", "monthly_cost": 30, "setup_hours": 10},
            {"name": "Kubernetes cluster (EKS/GKE)", "monthly_cost": 300, "setup_hours": 40},
        ],
    },
    "application": {
        "name": "Application Layer",
        "components": [
            {"name": "REST API (FastAPI)", "monthly_cost": 0, "setup_hours": 30},
            {"name": "Dashboard (React or Streamlit)", "monthly_cost": 0, "setup_hours": 40},
            {"name": "Alerting engine (Slack, SMS, email)", "monthly_cost": 20, "setup_hours": 15},
            {"name": "Auth / multi-tenant", "monthly_cost": 0, "setup_hours": 20},
        ],
    },
    "operations": {
        "name": "Ops & Maintenance",
        "components": [
            {"name": "Monitoring (Datadog / Grafana)", "monthly_cost": 100, "setup_hours": 10},
            {"name": "CI/CD pipeline", "monthly_cost": 0, "setup_hours": 10},
            {"name": "Ongoing maintenance (model drift, API changes)", "monthly_cost": 0, "setup_hours": 20},  # per month
        ],
    },
}

# ── BigData.com Tiers ────────────────────────────────────────────────

BIGDATA_TIERS = {
    "light": {
        "name": "Light (15 tickers, 2x/day)",
        "tickers": 15,
        "refreshes_per_day": 2,
        "research_queries_day": 0,
        "monthly_search": 9.45,
        "monthly_research": 0,
        "monthly_total": 9.45,
        "setup_hours": 4,
    },
    "moderate": {
        "name": "Moderate (50 tickers, 30min)",
        "tickers": 50,
        "refreshes_per_day": 13,
        "research_queries_day": 5,
        "monthly_search": 204.75,
        "monthly_research": 4.41,
        "monthly_total": 209.16,
        "setup_hours": 16,
    },
    "heavy": {
        "name": "Heavy (200 tickers, 15min)",
        "tickers": 200,
        "refreshes_per_day": 26,
        "research_queries_day": 20,
        "monthly_search": 3276,
        "monthly_research": 66.78,
        "monthly_total": 3342.78,
        "setup_hours": 40,
    },
    "extreme": {
        "name": "Extreme (500 tickers, 5min)",
        "tickers": 500,
        "refreshes_per_day": 78,
        "research_queries_day": 100,
        "monthly_search": 24570,
        "monthly_research": 529.20,
        "monthly_total": 25099.20,
        "setup_hours": 60,
    },
}

HOURLY_RATE = 200  # consulting rate


def calc_custom_costs():
    """Calculate total custom build costs."""
    total_monthly = 0
    total_setup_hours = 0
    monthly_maintenance_hours = 20  # ongoing ops

    for layer_key, layer in CUSTOM_STACK.items():
        for comp in layer["components"]:
            total_monthly += comp["monthly_cost"]
            total_setup_hours += comp["setup_hours"]

    build_cost = total_setup_hours * HOURLY_RATE
    monthly_ops = monthly_maintenance_hours * HOURLY_RATE
    total_monthly_with_ops = total_monthly + monthly_ops

    return {
        "infra_monthly": total_monthly,
        "ops_monthly": monthly_ops,
        "total_monthly": total_monthly_with_ops,
        "total_monthly_no_ops": total_monthly,
        "setup_hours": total_setup_hours,
        "build_cost": build_cost,
        "maintenance_hours_monthly": monthly_maintenance_hours,
    }


def calc_breakeven(bigdata_monthly, custom):
    """Months until custom is cheaper than BigData, including build cost amortization."""
    if bigdata_monthly <= custom["total_monthly"]:
        return None  # BigData is always cheaper

    monthly_savings = bigdata_monthly - custom["total_monthly"]
    months = math.ceil(custom["build_cost"] / monthly_savings)
    return months


def format_currency(val):
    if val >= 1_000_000:
        return f"${val / 1_000_000:.1f}M"
    elif val >= 1000:
        return f"${val:,.0f}"
    else:
        return f"${val:.2f}"


def run_test():
    print("=" * 75)
    print("TEST 7: BigData.com vs Custom NLP Pipeline — Full Comparison")
    print("=" * 75)
    print()

    custom = calc_custom_costs()

    # ── Custom Stack Breakdown ───────────────────────────────────────
    print("CUSTOM NLP PIPELINE — BUILD SPECIFICATION")
    print("=" * 75)
    print()

    for layer_key, layer in CUSTOM_STACK.items():
        layer_cost = sum(c["monthly_cost"] for c in layer["components"])
        layer_hours = sum(c["setup_hours"] for c in layer["components"])
        print(f"  {layer['name']}")
        print(f"  {'─' * 60}")
        for comp in layer["components"]:
            cost_str = f"${comp['monthly_cost']}/mo" if comp["monthly_cost"] > 0 else "free"
            print(f"    {comp['name']:<50} {cost_str:>10}  ({comp['setup_hours']}h)")
        print(f"    {'':50} {'─'*10}  {'─'*5}")
        print(f"    {'Subtotal':<50} ${layer_cost:>8}/mo  ({layer_hours}h)")
        print()

    print(f"  {'=' * 65}")
    print(f"  TOTAL INFRASTRUCTURE:        {format_currency(custom['infra_monthly'])}/month")
    print(f"  ONGOING MAINTENANCE:         {format_currency(custom['ops_monthly'])}/month ({custom['maintenance_hours_monthly']}h @ ${HOURLY_RATE}/h)")
    print(f"  TOTAL MONTHLY (running):     {format_currency(custom['total_monthly'])}/month")
    print(f"  BUILD EFFORT:                {custom['setup_hours']} hours")
    print(f"  BUILD COST (one-time):       {format_currency(custom['build_cost'])} (@ ${HOURLY_RATE}/h)")
    print()

    # ── Side-by-Side Cost Comparison ─────────────────────────────────
    print("=" * 75)
    print("COST COMPARISON: BigData.com vs Custom (monthly)")
    print("=" * 75)
    print()
    print(f"  {'Scenario':<32} {'BigData/mo':>12} {'Custom/mo':>12} {'Break-Even':>12} {'Winner':>10}")
    print(f"  {'-'*32} {'-'*12} {'-'*12} {'-'*12} {'-'*10}")

    for tier_key, tier in BIGDATA_TIERS.items():
        be = calc_breakeven(tier["monthly_total"], custom)
        if be is None:
            be_str = "Never"
            winner = "BigData"
        else:
            be_str = f"{be} months"
            winner = f"Custom@{be}mo"

        print(
            f"  {tier['name']:<32} "
            f"{format_currency(tier['monthly_total']):>12} "
            f"{format_currency(custom['total_monthly']):>12} "
            f"{be_str:>12} "
            f"{winner:>10}"
        )

    print()

    # ── Total Cost of Ownership (12 months) ──────────────────────────
    print("=" * 75)
    print("TOTAL COST OF OWNERSHIP — 12 MONTH VIEW")
    print("=" * 75)
    print()

    custom_12mo = custom["build_cost"] + (custom["total_monthly"] * 12)

    print(f"  {'Scenario':<32} {'BigData 12mo':>14} {'Custom 12mo':>14} {'Savings':>14}")
    print(f"  {'-'*32} {'-'*14} {'-'*14} {'-'*14}")

    for tier_key, tier in BIGDATA_TIERS.items():
        bd_12mo = tier["monthly_total"] * 12
        bd_12mo_with_setup = bd_12mo + (tier["setup_hours"] * HOURLY_RATE)
        savings = bd_12mo_with_setup - custom_12mo
        savings_str = f"{format_currency(abs(savings))} {'saved' if savings > 0 else 'more'}"

        print(
            f"  {tier['name']:<32} "
            f"{format_currency(bd_12mo_with_setup):>14} "
            f"{format_currency(custom_12mo):>14} "
            f"{savings_str:>14}"
        )

    print()
    print(f"  Custom 12mo includes: {format_currency(custom['build_cost'])} build + "
          f"{format_currency(custom['total_monthly'] * 12)} operations")
    print()

    # ── Capability Comparison ────────────────────────────────────────
    print("=" * 75)
    print("CAPABILITY COMPARISON")
    print("=" * 75)
    print()

    capabilities = [
        ("Setup time",              "4-60 hours",               f"{custom['setup_hours']} hours (~3-4 months)"),
        ("Time to first result",    "Same day",                 "2-4 weeks minimum"),
        ("Sentiment accuracy",      "High (proprietary models)","Moderate (FinBERT, needs tuning)"),
        ("Entity resolution",       "7M+ entities built-in",   "Must build & maintain"),
        ("Historical data",         "20+ years included",       "Must source & backfill"),
        ("Source coverage",         "Premium news, filings, etc","Limited to free/cheap APIs"),
        ("Real-time latency",       "3-15 min",                 "1-5 min (faster)"),
        ("Scalability",             "Unlimited (pay per use)",   "Must scale infrastructure"),
        ("Customization",           "Limited to their APIs",    "Full control"),
        ("Data ownership",          "No — query their platform","Yes — you own everything"),
        ("Vendor lock-in",          "High — proprietary format","None"),
        ("Multi-tenant support",    "Not built-in",             "Build to your spec"),
        ("Cost predictability",     "Variable (usage-based)",   "Fixed (infra + ops)"),
        ("Research Agent (AI)",     "Built-in ($3/$9 per M tok)","BYO LLM (Claude/GPT)"),
        ("Maintenance burden",      "Zero — managed service",   "Significant — your problem"),
        ("Regulatory compliance",   "SOC 2 Type II",            "Must implement yourself"),
    ]

    print(f"  {'Capability':<28} {'BigData.com':<30} {'Custom NLP':<30}")
    print(f"  {'-'*28} {'-'*30} {'-'*30}")
    for cap, bigdata, custom_val in capabilities:
        print(f"  {cap:<28} {bigdata:<30} {custom_val:<30}")
    print()

    # ── Latency Comparison ───────────────────────────────────────────
    print("=" * 75)
    print("LATENCY COMPARISON")
    print("=" * 75)
    print()
    print(f"  {'Stage':<35} {'BigData.com':>12} {'Custom NLP':>12}")
    print(f"  {'-'*35} {'-'*12} {'-'*12}")

    latency_stages = [
        ("Event occurs",                     "T+0",       "T+0"),
        ("Raw article available",            "T+1-5m",    "T+1-5m"),
        ("NLP processing complete",          "T+3-15m",   "T+1-3m"),
        ("Sentiment score available",        "T+3-15m",   "T+1-3m"),
        ("Alert rule evaluated",             "T+3-15m",   "T+1-3m"),
        ("Notification delivered",           "T+4-16m",   "T+2-4m"),
    ]
    for stage, bd, cu in latency_stages:
        print(f"  {stage:<35} {bd:>12} {cu:>12}")

    print()
    print("  Custom NLP is 3-5x FASTER for latency-sensitive use cases.")
    print("  This matters for day traders. Less so for portfolio managers.")
    print()

    # ── Risk Comparison ──────────────────────────────────────────────
    print("=" * 75)
    print("RISK COMPARISON")
    print("=" * 75)
    print()

    risks = [
        ("Vendor goes down/changes pricing", "HIGH — single dependency",     "NONE"),
        ("Data quality degrades",             "MEDIUM — no control",          "LOW — you monitor & fix"),
        ("Runaway costs",                     "HIGH — no built-in caps",      "LOW — fixed infra costs"),
        ("Build overrun / delays",            "NONE — already built",         "HIGH — 3-4 month build"),
        ("Talent dependency",                 "LOW — managed service",        "HIGH — need ML engineers"),
        ("API rate limit hit",                "MEDIUM — undocumented limits", "NONE — your infrastructure"),
        ("Compliance/data residency",         "LOW — SOC 2 certified",       "VARIABLE — your responsibility"),
        ("Feature gaps",                      "MEDIUM — request & wait",     "NONE — build what you need"),
    ]

    print(f"  {'Risk':<40} {'BigData.com':<22} {'Custom NLP':<22}")
    print(f"  {'-'*40} {'-'*22} {'-'*22}")
    for risk, bd, cu in risks:
        print(f"  {risk:<40} {bd:<22} {cu:<22}")
    print()

    # ── Custom Stack Architecture Diagram ────────────────────────────
    print("=" * 75)
    print("CUSTOM NLP ARCHITECTURE")
    print("=" * 75)
    print()
    print("  ┌─────────────────────────────────────────────────────────┐")
    print("  │                    DATA SOURCES                         │")
    print("  │  NewsAPI  │  SEC EDGAR  │  Reddit  │  Twitter  │  Earn. │")
    print("  └─────┬─────────┬──────────┬──────────┬──────────┬────────┘")
    print("        │         │          │          │          │")
    print("        ▼         ▼          ▼          ▼          ▼")
    print("  ┌─────────────────────────────────────────────────────────┐")
    print("  │              INGESTION (Airflow + SQS)                  │")
    print("  │         Fetch → Normalize → Deduplicate → Queue        │")
    print("  └────────────────────────┬────────────────────────────────┘")
    print("                           │")
    print("                           ▼")
    print("  ┌─────────────────────────────────────────────────────────┐")
    print("  │              NLP ENGINE (GPU Instance)                   │")
    print("  │    FinBERT Sentiment  │  NER  │  Topic Classification   │")
    print("  │    Claude API (summaries + research agent)              │")
    print("  └────────────────────────┬────────────────────────────────┘")
    print("                           │")
    print("                  ┌────────┼────────┐")
    print("                  ▼        ▼        ▼")
    print("  ┌──────────┐ ┌──────┐ ┌──────────────┐")
    print("  │PostgreSQL│ │Redis │ │Elasticsearch │")
    print("  │(signals) │ │(live)│ │(doc search)  │")
    print("  └────┬─────┘ └──┬───┘ └──────┬───────┘")
    print("       │          │             │")
    print("       ▼          ▼             ▼")
    print("  ┌─────────────────────────────────────────────────────────┐")
    print("  │              APPLICATION LAYER                          │")
    print("  │    FastAPI  │  React Dashboard  │  Alert Engine         │")
    print("  │    ─────────────────────────────────────────            │")
    print("  │    Slack  │  SMS  │  Email  │  Webhook  │  TradeStation │")
    print("  └─────────────────────────────────────────────────────────┘")
    print()

    # ── Decision Framework ───────────────────────────────────────────
    print("=" * 75)
    print("DECISION FRAMEWORK — WHEN TO RECOMMEND WHAT")
    print("=" * 75)
    print()
    print("  ┌─────────────────────────────────────────────────────────────────┐")
    print("  │                                                                 │")
    print("  │  Client says: \"I want NLP sentiment on my portfolio\"            │")
    print("  │                                                                 │")
    print("  │  ┌──── How many tickers? ────┐                                  │")
    print("  │  │                            │                                  │")
    print("  │  ▼                            ▼                                  │")
    print("  │  < 100 tickers              100+ tickers                        │")
    print("  │  │                            │                                  │")
    print("  │  ▼                            ▼                                  │")
    print("  │  BigData.com                ┌── Latency needs? ──┐              │")
    print("  │  $10-$200/mo                │                    │              │")
    print("  │  Setup: 1-2 weeks           ▼                    ▼              │")
    print("  │                          > 5 min OK          < 5 min needed    │")
    print("  │                             │                    │              │")
    print("  │                             ▼                    ▼              │")
    print("  │                          BigData.com          Custom NLP        │")
    print("  │                          $200-$3K/mo          $6K+/mo           │")
    print("  │                          Setup: 2-4 wks       Build: 3-4 mo    │")
    print("  │                                                                 │")
    print("  │  ──────────────────────────────────────────────────────────     │")
    print("  │  HYBRID OPTION: Start on BigData, migrate hot path to custom   │")
    print("  │  when costs exceed ~$3K/mo. Keep BigData for historical/batch. │")
    print("  └─────────────────────────────────────────────────────────────────┘")
    print()

    # ── Hybrid Approach ──────────────────────────────────────────────
    print("=" * 75)
    print("RECOMMENDED HYBRID APPROACH")
    print("=" * 75)
    print()
    print("  Phase 1 — Start with BigData.com (Week 1-2)")
    print("    • Sign up, configure watchlist, deploy dashboard")
    print("    • Cost: $10-200/mo depending on usage")
    print("    • Prove value to client immediately")
    print()
    print("  Phase 2 — Add custom components as needed (Month 2-3)")
    print("    • If latency matters: add direct news API ingestion + FinBERT")
    print("    • If cost matters: cache BigData results, reduce query frequency")
    print("    • If coverage matters: add Reddit/Twitter via custom pipeline")
    print()
    print("  Phase 3 — Full migration when ROI is clear (Month 4-6)")
    print("    • Build full custom stack (reference architecture above)")
    print("    • Keep BigData for historical data backfill + benchmarking")
    print("    • Client owns all infrastructure and data")
    print()

    # ── Client Pricing Model ─────────────────────────────────────────
    print("=" * 75)
    print("WHAT TO CHARGE THE CLIENT")
    print("=" * 75)
    print()
    print("  Phase 1 (BigData.com setup):")
    print(f"    Build:     {4}-{16} hours × ${HOURLY_RATE}/hr = ${4*HOURLY_RATE:,}-${16*HOURLY_RATE:,}")
    print(f"    Monthly:   BigData costs (pass-through) + $500 support retainer")
    print(f"    Margin:    100% on labor, 20-30% markup on BigData costs")
    print()
    print("  Phase 2 (Custom build):")
    print(f"    Build:     {custom['setup_hours']} hours × ${HOURLY_RATE}/hr = {format_currency(custom['build_cost'])}")
    print(f"    Monthly:   {format_currency(custom['infra_monthly'])} infra + {format_currency(custom['ops_monthly'])} managed ops")
    print(f"    Margin:    100% on labor, 30-50% on managed services")
    print()

    total_revenue_year1 = (
        custom["build_cost"]                    # build
        + (custom["total_monthly"] * 1.4 * 12)  # monthly with 40% margin
    )
    total_cost_year1 = custom["build_cost"] + (custom["total_monthly"] * 12)
    margin = total_revenue_year1 - total_cost_year1

    print(f"  Year 1 Revenue (custom path):  {format_currency(total_revenue_year1)}")
    print(f"  Year 1 Cost:                   {format_currency(total_cost_year1)}")
    print(f"  Year 1 Gross Margin:           {format_currency(margin)} ({margin/total_revenue_year1:.0%})")
    print()

    return {
        "custom": custom,
        "bigdata_tiers": BIGDATA_TIERS,
        "custom_12mo": custom_12mo,
    }


if __name__ == "__main__":
    run_test()
