# BusinessAsses — AI Opportunity Studio

Flask / HTML / Python local-first consulting application for small-business AI opportunity assessments.

## Included in first MVP

- Discovery form for business domain, processes, pain points, manual tasks, software, staffing and currency.
- OpenAI-powered opportunity analysis, including hidden overhead and agent recommendations.
- Select/customize solutions, costs and pricing, with deterministic client ROI and provider gross-profit calculations.
- Saved Markdown assessments, PowerPoint sales pitches and Mermaid relationship graphs.
- SQLite cases and opt-in reusable Markdown industry knowledge, retrieved by domain in subsequent analyses (lightweight domain RAG, not embedding search).

## Run

```sh
python -m venv .venv
# Windows: .venv\Scripts\Activate.ps1
# Linux/macOS: source .venv/bin/activate
pip install -r requirements.txt
cp .env.example .env  # Windows: copy .env.example .env
# Configure OPENAI_API_KEY and FLASK_SECRET_KEY in .env
python app.py
```

Then open http://127.0.0.1:5000. Tests: `python -m pytest -q`.

**Security:** This is a single-consultant, local-machine MVP. Do not publicly deploy without login, CSRF protection, rate limits, encryption, backups and production hosting configuration. `data/` and `.env` are gitignored. Only opt-in, generalized industry notes should be reused, and these should be reviewed for confidentiality. LLM-inferred savings are unverified estimates, not guaranteed cash reductions. Gross profit excludes taxes, customer acquisition and unmodeled overhead.

## Planned enhancements

Evidence-backed ROI scenarios and uncertainty ranges; real embedding-based RAG with citations and tenant isolation; editable process knowledge graphs; PDF and branded pitch themes; interview wizard and proposal/SOW generation; deployment/security hardening.
