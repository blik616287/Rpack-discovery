# Rpack — NLP Sentiment Platform Research & POC

Research, proof of concept, and build-vs-buy analysis for financial NLP sentiment monitoring using RavenPack's BigData.com platform.

## What Is This?

This repo contains everything needed to evaluate, demo, and deploy NLP sentiment analysis for financial clients:

- **Platform research** — RavenPack / BigData.com capabilities, pricing, and competitive landscape
- **Working POC** — Streamlit dashboard with sentiment monitoring, alerts, and cost tracking
- **Financial use case tests** — 7 simulated tests covering earnings prediction, cost modeling, sector contagion, source quality, alert accuracy, latency benchmarks, and a full build-vs-buy comparison
- **Client-ready report** — Findings, recommendations, and pricing for client conversations

## Quick Start

### Run the POC dashboard (no API key needed)

```bash
cd poc
pip install -r requirements.txt
python fetcher.py --mock       # Generate sample data
streamlit run dashboard.py     # Open http://localhost:8501
```

### Run with live BigData.com API

```bash
cd poc
cp .env.example .env           # Add your API key
python fetcher.py              # Fetch real sentiment data
streamlit run dashboard.py
```

### Run the test suite

```bash
cd poc/tests
python run_all.py              # All 7 financial use case tests
```

Or run individual tests:

```bash
python test_earnings_sentiment.py    # Earnings prediction accuracy
python test_cost_projection.py       # Monthly cost modeling
python test_sector_contagion.py      # Cross-ticker sentiment spillover
python test_source_quality.py        # Source reliability ranking
python test_shoulder_tap_accuracy.py # Alert precision/recall
python test_breaking_news_latency.py # Event detection speed
python test_custom_nlp_comparison.py # Build vs buy analysis
```

## Key Findings

| Question | Answer |
|---|---|
| What does it cost? | $9/mo (15 stocks) to $25K/mo (500 stocks, aggressive) |
| Does sentiment predict price? | 85% directional accuracy on earnings events |
| How fast are alerts? | ~18 min average from event to notification |
| When to build custom? | When BigData costs exceed ~$3K/month |
| Custom build cost? | $97K one-time + $6.8K/month ongoing |
| Partner opportunity? | No formal program exists — open field |

## Repo Structure

```
rpack/
├── README.md              # This file
├── REPORT.md              # Full report for team dissemination
├── ANSWERS.md             # Every question from the meeting, answered
├── context                # Original research context
├── conversation           # Meeting transcript
└── poc/
    ├── README.md          # POC setup instructions
    ├── requirements.txt   # Python dependencies
    ├── .env.example       # Credential template
    ├── config.py          # Watchlist, thresholds, cost limits
    ├── cost_tracker.py    # API cost logging + daily budget cap
    ├── fetcher.py         # BigData API client with SQLite caching
    ├── signals.py         # Sentiment rules engine
    ├── alerts.py          # Slack webhook notifications
    ├── dashboard.py       # Streamlit dashboard
    └── tests/
        ├── run_all.py                    # Run full test suite
        ├── test_earnings_sentiment.py    # Test 1: Earnings prediction
        ├── test_cost_projection.py       # Test 2: Cost modeling
        ├── test_sector_contagion.py      # Test 3: Sector contagion
        ├── test_source_quality.py        # Test 4: Source reliability
        ├── test_shoulder_tap_accuracy.py # Test 5: Alert accuracy
        ├── test_breaking_news_latency.py # Test 6: Detection speed
        └── test_custom_nlp_comparison.py # Test 7: Build vs buy
```

## Strategy

1. **Start clients on BigData.com** — deploy in 1-2 weeks, $10-$200/month
2. **Prove value fast** — dashboard + alerts + cost transparency
3. **Migrate to custom NLP** when usage crosses ~$3K/month — $97K build, client owns everything

## Documentation

- [REPORT.md](REPORT.md) — Full research report with test results, recommendations, and next steps
- [ANSWERS.md](ANSWERS.md) — Every question from the team meeting, answered with research
- [poc/README.md](poc/README.md) — POC setup and architecture details

## License

[MIT](LICENSE) © 2026 Martin Forde <mforde84@gmail.com>, [Blik Labs](https://bliklabs.com).
