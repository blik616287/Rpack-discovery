# Conversation Q&A: RavenPack & BigData.com

Answers to every question, comment, and concern raised during the team working session.

---

## A. RavenPack vs BigData — What's the Relationship?

> "Big Data is not Raven Pack... actually I stand corrected, Big Data is an advanced AI platform launched by RavenPack" — Alex

> "I'm unclear why we would use RavenPack and not just the BigData by RavenPack" — Alex

> "Maybe that's where RavenPack comes in, where they're like a foundational provider of some LLM or knowledge base that gets hooked into BigData" — Martin

**Answer:** BigData.com **is** RavenPack's product. Same company (founded ~2003, HQ Marbella, Spain). They launched BigData.com in late 2024 as their AI-powered platform.

There are two distinct products:

| | Legacy RavenPack | BigData.com |
|---|---|---|
| **Python SDK** | `ravenpackapi` | `bigdata-client` |
| **What it is** | Raw data feeds — 80+ fields, tick-level sentiment, entity analytics | AI platform — Search, Research Agent, Structured Data APIs |
| **Best for** | Systematic quant strategies needing raw granular data | Research, workflow automation, NLP signal analysis |
| **Pricing** | Enterprise contracts (not public) | Usage-based (per query / per token) |

**Recommendation:** For our POC and consulting use case, **use BigData.com only**. It bundles search, sentiment, financials, and an AI research agent. You'd only need legacy RavenPack if a client needs raw tick-level sentiment feeds for automated quant trading.

Martin was right — RavenPack is the foundational data/NLP engine. BigData.com is the accessible AI layer on top of it.

---

## B. What Does the Output Actually Look Like?

> "What does the output of Raven Pack look like?" — Alex

> "I'm not exactly sure what these data sets actually are... Are they streaming, are they historical?" — Martin

> "If they have any documentation on connectors" — Martin

### Search API Response
Returns documents with metadata, sentiment, and entity information:
```json
{
  "results": [
    {
      "document_id": "abc123",
      "title": "Apple Reports Record Q4 Revenue",
      "source": "Reuters",
      "published_at": "2025-10-28T14:30:00Z",
      "snippet": "Apple Inc reported quarterly revenue of...",
      "entities": [
        {"id": "D8442A", "name": "Apple Inc", "ticker": "AAPL"}
      ],
      "sentiment": {
        "score": 0.82,
        "label": "positive"
      },
      "relevance": 0.95,
      "category": "earnings"
    }
  ]
}
```

### Structured Data APIs
Return financial data — both historical and current:
- **Company Profiles**: sector, industry, market cap, description
- **Financial Statements**: income statement, balance sheet, cash flow (quarterly/annual)
- **Market Data**: daily and intraday prices, quotes
- **Analyst Estimates**: EPS, revenue consensus
- **ESG Scores**: environmental, social, governance ratings
- **Fund Holdings**: institutional ownership

### Research Agent API
Returns LLM-generated analysis with citations:
```json
{
  "response": "Apple's Q4 2025 results exceeded expectations with...",
  "citations": [
    {"source": "Reuters", "url": "...", "published": "2025-10-28"},
    {"source": "SEC Filing 10-Q", "url": "...", "published": "2025-10-30"}
  ],
  "tokens_used": {"input": 4500, "output": 1200}
}
```

### Streaming vs Historical
**Both are available.** The Search API supports date ranges for historical queries and can be polled for near-real-time updates. The Structured Data APIs serve both historical and current financial data.

### Connectors / Documentation
- Full API docs: https://docs.bigdata.com/
- Python SDK docs: https://sdk.bigdata.com/en/latest/getting_started/
- Workflows API for templated, reproducible research pipelines
- REST endpoints exportable as cURL, Python, JavaScript

---

## C. Pricing & Cost Concerns

> "How much is this?" — Alex

> Andy's startup "ran a day's worth of BigData queries and racked up a $10K bill" — Martin

> "You could easily misconfigure something and end up with a very large bill" — Martin

> "Are there natural limits built into this or how easy is it to keep yourself out of trouble?" — Seth

### Full Pricing Breakdown

| API | Mode | Cost |
|---|---|---|
| **Search API** | Fast | $0.015 / query |
| **Search API** | Smart (auto-filters) | $0.03 / query |
| **Search API** | Batch (async, ~24h) | $0.0075 / query |
| **Research Agent** | Input tokens | $3.00 / million |
| **Research Agent** | Output tokens | $9.00 / million |
| **Research Agent** | Web searches | $30.00 / 1,000 searches |
| **Content Upload** | TXT pages | $12.00 / 1,000 pages / year |
| **Content Upload** | PDF pages | $42.00 / 1,000 pages / year |

### Free Tier
A free tier **does exist** (confirmed in their Terms & Conditions, section 4.4.5). Specific limits aren't published — you need to sign up to discover them. Caveat: free tier data is used to improve their services; paid tier data is not.

### Why Andy's Startup Hit $10K/Day
Almost certainly the **Research Agent API**. At $9/million output tokens, if you're running autonomous research agents that generate long reports across hundreds of entities without output limits, costs compound fast:
- 1 research query generating ~5,000 output tokens = ~$0.045
- Running that across 500 entities = $22.50
- Running it 10x/day with retries and expanded context = $225/day
- With multiple agents, web searches ($30/1K), and no caching = easily $10K/day

### Built-In Cost Controls
**There are none.** BigData.com has:
- No spending caps
- No published rate limits
- No self-service budget controls
- Terms state they can "modify prices at will"

**You must build your own.** Our POC includes a cost tracking wrapper with daily budget enforcement. For production, negotiate spending caps in your enterprise contract.

### Scaling Economics

> "Is this one of these things where your costs go down the larger you get?" — Seth

**Partially.** Static data (earnings transcripts, SEC filings, company profiles) you fetch once and cache locally. Those costs don't scale with users — you amortize them.

**Where costs explode:** Real-time monitoring of high-volume sources (Reddit, Twitter, streaming news). That's the inflection point where you tell the client: "We should build you custom NLP infrastructure instead of routing through BigData."

### Batch Mode

> Batch search at 50% discount — "is that the way we would use it?" — Alex

Batch = $0.0075/query (half price) but asynchronous with ~24h turnaround. Good for:
- Historical analysis / backtesting
- End-of-day summary reports
- Long-term trend analysis

Not good for:
- Real-time alerting
- Intraday signals
- "What's happening right now?" queries

**For our POC:** Use fast mode ($0.015) for the live dashboard, batch for any historical backfill.

---

## D. Workflow & Integration Capabilities

> "How does it connect to potential workflows?" — Alex

> "It sounds like BigData is going to be like MCP tooling or custom skill sets for LLM agents" — Martin

> "It has a workflows API" — Alex

### Three Integration Paths

1. **Search API** — Query billions of documents with entity, source, time, and sentiment filters. Millisecond responses. This is your primary data pipe.

2. **Research Agent API** — Autonomous multi-step reasoning. Give it a question, it reads documents, synthesizes, and returns analysis with citations. Think of it as an analyst-on-demand. Streaming supported.

3. **Structured Data APIs** — Direct access to financials, prices, estimates, ESG. No NLP involved — just structured financial data.

### Workflows API
BigData has a dedicated **Workflows API** for templated, reproducible research. You define a research template once (e.g., "weekly earnings sentiment brief for my watchlist") and execute it on schedule. This is the "automations" piece Martin was asking about.

### How to Wire It Into Your Stack
```
BigData Search API  →  Your Python Script  →  Any destination:
                                               ├── Slack webhook
                                               ├── Email alerts
                                               ├── TradeStation (via their API)
                                               ├── Custom React dashboard
                                               ├── Jupyter notebook
                                               └── SMS/Telegram
```

The Python SDK (`bigdata-client`) handles auth and pagination. You write the glue logic and the "what to do with the signal" part.

---

## E. Partner Network & Consulting Opportunity

> "Does it say anything about implementation partners or service partners?" — Seth

> "I don't see anything explicitly on RavenPack's site about here's our partner network" — Alex

> Crux Informatics — "data supplier or RavenPack implementer?" — Alex

### What Exists

| Partner | Role |
|---|---|
| **Crux Informatics** | Data delivery/onboarding platform. Feeds data TO RavenPack. Not an implementer. |
| **Synechron** | Financial services consulting firm. Integrates RavenPack into ESG/InvestTech solutions for buy-side firms. **Closest analog to what you'd do.** |
| **Dow Jones, FactSet, Benzinga** | Data providers — supply content into the platform |
| **Financial Times** | Strategic investor + content integration |

### No Formal Partner Program
RavenPack does **not** have a public partner application process, partner tiers, or a reseller program. The partner ecosystem is essentially empty.

### This Is an Opportunity
- Very few people are implementing BigData.com for clients
- Synechron is the only known consulting partner, focused on ESG
- No one is doing what you're proposing: "we set you up with BigData for NLP signals, and when you outgrow it, we build custom"
- Direct outreach to RavenPack (info@ravenpack.com) could establish you as an implementation partner

---

## F. Market Landscape & Alternatives

> "There are millions of them who are similar" / "No dearth of options here" — Alex & Seth

> "Are all the business models the same?" — Seth

> "At what point do we push people towards Adaptive's platform?" — Alex

### Competitive Landscape

| Platform | Pricing Model | Approx. Cost | Best For |
|---|---|---|---|
| **BigData.com (RavenPack)** | Usage-based (per query/token) | $0.015–$9/unit | API-first NLP research, sentiment |
| **AlphaSense** | Per-seat license | ~$30K/seat/year | Analyst research, document search |
| **Bloomberg Terminal** | Per-seat license | ~$24K/seat/year | Everything (but walled garden) |
| **Refinitiv (LSEG)** | Enterprise contract | Varies widely | News, pricing, fundamentals |
| **Accern** | Usage-based | Not public | NLP sentiment for quant |
| **Amenity Analytics** | Enterprise | Not public | Earnings call NLP |
| **Sentieo** | Acquired by AlphaSense | N/A | Was similar to AlphaSense |

### Business Models Are NOT the Same
- **Per-seat licensing** (AlphaSense, Bloomberg): fixed cost, good for firms with dedicated analysts
- **Usage-based** (BigData, Accern): pay for what you use, scales up AND down
- **Enterprise contracts** (Refinitiv, Amenity): negotiated, typically $100K+/year

BigData.com is uniquely positioned as **usage-based + API-first** — lowest barrier to entry, most flexible for integration.

### When to Push Clients Up

| Client Need | Recommendation | Why |
|---|---|---|
| Basic NLP signals, < 15 entities | BigData.com free/cheap tier | Under $50/month |
| Moderate usage, custom dashboards | BigData.com + our implementation | $200–2,000/month |
| High-volume streaming (Reddit, Twitter, 1000s of entities) | **Build custom NLP infrastructure** | BigData costs explode here |
| Full-service platform with compliance, risk, trading | **Adaptive's platform** ($200K+ baseline) | When they need the whole stack |

The pitch: "We'll start you on BigData for cheap. When you outgrow it, we build the same thing custom and you own it."
