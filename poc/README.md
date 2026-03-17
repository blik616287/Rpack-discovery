# BigData.com NLP Sentiment POC

Minimal-cost proof of concept: news aggregation + sentiment analysis + alerting dashboard powered by BigData.com (RavenPack).

## Architecture

```
BigData.com Search API  →  fetcher.py (cache in SQLite)  →  Streamlit Dashboard
                                                           →  Slack/Email Alerts
                                                           →  Cost Tracker
```

## Quick Start

### 1. Install dependencies
```bash
pip install -r requirements.txt
```

### 2. Configure credentials
```bash
cp .env.example .env
# Edit .env with your BigData.com API key
```

Get your API key at: https://platform.bigdata.com → Developer Platform → API Keys

### 3. Run with mock data (no API cost)
```bash
# Generate sample data and view signals
python fetcher.py --mock
python signals.py

# Launch dashboard
streamlit run dashboard.py
```

### 4. Run with live API
```bash
# Fetch real data (costs ~$0.015 per ticker per refresh)
python fetcher.py

# Launch dashboard
streamlit run dashboard.py
```

## Files

| File | Purpose |
|---|---|
| `config.py` | API keys, watchlist, cost limits, alert thresholds |
| `cost_tracker.py` | Per-call cost logging with daily budget enforcement |
| `fetcher.py` | BigData API client with SQLite caching |
| `signals.py` | Sentiment rules engine and alert generation |
| `alerts.py` | Slack notification sender |
| `dashboard.py` | Streamlit app — sentiment charts, news feed, alerts |

## Cost Estimates

| Action | Cost |
|---|---|
| Single ticker search (fast mode) | $0.015 |
| Full watchlist refresh (15 tickers) | $0.225 |
| Daily: refresh every 30 min, 8 market hours | $3.60 |
| Weekly (5 trading days) | $18.00 |
| **POC total (2 weeks, moderate usage)** | **~$12.50** |

Built-in safety: daily budget cap (default $10/day) blocks API calls when exceeded.

## Cost Controls

The `cost_tracker.py` module:
- Logs every API call with timestamp and cost
- Enforces a hard daily spending cap (configurable in `config.py`)
- Provides spend summaries visible in the dashboard sidebar
- All cached results avoid redundant API calls (4-hour TTL)
