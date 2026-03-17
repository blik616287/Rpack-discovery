# RavenPack & BigData API

## What is RavenPack?

RavenPack is a leading provider of AI-driven financial analytics and alternative data. It processes and analyzes massive volumes of unstructured content — news articles, earnings transcripts, SEC filings, analyst reports, social media, and more — transforming them into structured, machine-readable data with sentiment scores, relevance ratings, and entity mappings.

RavenPack powers quantitative investment strategies, risk management, and financial research for hedge funds, asset managers, banks, and data science teams worldwide.

## What is the BigData API?

[Bigdata.com](https://bigdata.com/for-developers) is RavenPack's AI platform that provides API-first access to comprehensive financial intelligence. It lets users search billions of financial documents, build autonomous research agents, and access structured financial data — all through RESTful APIs and SDKs.

---

## What They Excel At

| Capability | Description |
|---|---|
| **NLP & Sentiment Analysis** | Industry-leading NLP models trained specifically on financial text, producing granular sentiment scores and event detection |
| **Entity Resolution** | Knowledge graph spanning 7M+ entities with point-in-time entity mapping across tickers, ISINs, CUSIPs, SEDOLs, and more |
| **Speed & Scale** | Millisecond responses over billions of records; real-time streaming of analytics |
| **Historical Depth** | 20+ years of structured financial data — pricing, fundamentals, estimates, and sentiment |
| **Research Automation** | Cuts research timelines from weeks to hours via autonomous research agents and brief generation |
| **Data Breadth** | News, filings, transcripts, research reports, investor presentations, podcasts, newsletters, and alternative data |

---

## BigData API — Core APIs

### 1. Search API
Unified access to licensed GenAI data with precision filtering by entity, source, time, and sentiment. Supports document-specific filters (earnings calls, SEC filings, analyst reports, presentations).

### 2. Research Agent API
Autonomous reasoning and synthesis at scale. Combines readers, scrapers, search, and analyzers into multi-step workflows with real-time streaming.

### 3. Structured Data APIs
Combines search and financial data in single queries. Coverage includes earnings, fundamentals, valuations, and sentiment analysis.

### 4. Brief Generation API
Generates financial briefs for specified entities over a date range.

```bash
curl -X POST 'http://127.0.0.1:8000/briefs/create' \
  -H 'Content-Type: application/json' \
  -d '{
    "entities": ["D8442A"],
    "report_start_date": "2025-10-27",
    "report_end_date": "2025-11-03"
  }'
```

---

## How to Use

### Installation

```bash
pip install ravenpackapi
```

### Authentication

Obtain an API key from RavenPack / [Bigdata.com](https://bigdata.com) account settings.

**Option A** — Environment variable:
```bash
export RP_API_KEY="your_api_key_here"
export BIGDATA_API_KEY="your_bigdata_api_key_here"
```

**Option B** — Directly in code:
```python
from ravenpackapi import RPApi

api = RPApi(api_key="YOUR_API_KEY")
```

### Create and Query a Dataset

```python
from ravenpackapi import RPApi, Dataset

api = RPApi()

# Create a dataset with a relevance filter
ds = api.create_dataset(
    Dataset(
        name="High Relevance News",
        filters={"relevance": {"$gte": 90}}
    )
)

# Download data synchronously (small requests)
data = ds.json(
    start_date='2025-01-01',
    end_date='2025-01-31'
)

# Download data asynchronously (large requests)
job = ds.request_datafile(
    start_date='2025-01-01',
    end_date='2025-03-01'
)
job.save_to_file(filename='output.csv')
```

### Entity Mapping

Map your universe of tickers/names to RavenPack entity IDs:

```python
# Find entity by ticker
entities = api.get_entity_mapping(ticker='AAPL')

# Get full reference data for an entity
reference = api.get_entity_reference(rp_entity_id='D8442A')
```

### Real-Time Streaming

Subscribe to live analytics records as they are generated:

```python
ds = api.get_dataset(dataset_id='us30')

for record in ds.request_realtime():
    print(record)
```

### BigData API — Direct REST Usage

```bash
# Search API — query billions of documents
curl -X GET 'https://api.bigdata.com/search?query=AAPL+earnings' \
  -H 'Authorization: Bearer YOUR_BIGDATA_API_KEY'
```

Code export is available in **cURL**, **Python**, and **JavaScript**.

---

## Data Endpoints Summary

| Endpoint | Method | Use Case | Limits |
|---|---|---|---|
| **JSON** | Synchronous | Small, granular requests | 10,000 records / 500 entities / 1-year range |
| **Datafile** | Asynchronous | Large bulk downloads | No practical limit |
| **Entity Mapping** | Synchronous | Resolve tickers/names to RP_ENTITY_ID | — |
| **Entity Reference** | Synchronous | Get full metadata for an entity | — |
| **Real-Time** | Streaming | Live analytics feed | — |

---

## Resources

- [RavenPack Homepage](https://www.ravenpack.com/)
- [Bigdata.com Developer Portal](https://bigdata.com/for-developers)
- [Bigdata.com API Docs](https://docs.bigdata.com/)
- [Python API — GitHub](https://github.com/RavenPack/python-api)
- [Python API — PyPI](https://pypi.org/project/ravenpackapi/)
- [R API — GitHub](https://github.com/RavenPack/r-api)
# Rpack-discovery
