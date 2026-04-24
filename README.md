# LlamaParse — Regulatory Compliance Document Monitor

Automatically ingests regulatory documents, extracts compliance obligations, detects changes between versions, and alerts your team to material updates.

## What it does
- Scheduled re-ingestion of regulation PDFs (SEC, GDPR, FDA, ISO)
- Semantic diff between document versions: highlights new or changed obligations
- Obligation extraction: who, what, by when, under what condition
- Impact tagging: which internal teams are affected by each change
- Searchable obligation registry with full version history

## Stack
- **Parser:** LlamaParse (PDF — versioned, scheduled ingestion)
- **Orchestration:** LlamaIndex Python
- **Vector store:** Weaviate (per-regulation namespace, versioned)
- **LLM:** Claude Sonnet 4.6
- **Alerts:** Slack webhook / email
- **Storage:** PostgreSQL (obligation registry)

## Quickstart

```bash
pip install -r requirements.txt
cp .env.example .env   # add LLAMA_CLOUD_API_KEY, ANTHROPIC_API_KEY, SLACK_WEBHOOK_URL
python ingest.py --url https://example.com/regulation.pdf --name "GDPR-2025"
python monitor.py   # run scheduler (checks for updates weekly)
```

## Project structure
```
.
├── ingest.py            # Parse + extract obligations from a regulation
├── monitor.py           # Scheduler + change detection
├── differ.py            # Semantic diff between doc versions
├── registry.py          # Obligation registry (PostgreSQL)
├── notifier.py          # Slack / email alerting
├── requirements.txt
└── .env.example
```
