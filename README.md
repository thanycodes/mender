# Mender

Self-healing web scrapers. You describe the data you want from a page, an LLM writes CSS-selector extraction rules **once**, and cheap deterministic code runs them on a schedule. The model is called again only when validation detects that the rules broke.

> Status: **Phases 1 and 2, in progress.** Llama writes the extraction rules, you preview and approve them in the web app, and runs save records to Postgres. No scheduling or self-healing yet.

The full design is in [`docs/MENDER_PROJECT_PLAN.md`](docs/MENDER_PROJECT_PLAN.md).

## Stack
Next.js · TypeScript · Tailwind | FastAPI · Pydantic · SQLAlchemy · Alembic | Postgres 17 | Redis + RQ (Phase 3) | httpx · Playwright · selectolax | Llama 4 (Phase 2)

## Roadmap
- [ ] Phase 1: plain scraper with a web page
- [ ] Phase 2: AI writes the rules
- [ ] Phase 3: scheduling and background workers
- [ ] Phase 4: validation and self-healing
- [ ] Phase 5: evals, auth, deploy

## Running locally

Database (Postgres in Docker; [OrbStack](https://orbstack.dev) or Docker Desktop):

```bash
cp .env.example .env                     # once; .env is gitignored
docker compose up -d --wait              # Postgres on localhost:5432 (+ a mender_test DB for pytest)
cd backend && uv run alembic upgrade head   # create/upgrade the tables
```

Backend (Python 3.12, [uv](https://docs.astral.sh/uv/)):

```bash
cd backend
uv sync                                  # create .venv and install deps
uv run uvicorn app.main:app --reload     # API on http://localhost:8000 (docs at /docs)
uv run --env-file ../.env python -m app.worker   # worker: Llama calls + runs (needs LLAMA_API_KEY)
uv run ruff check . && uv run pytest     # lint + tests (DB tests need Postgres running)
```

Test site (a page to scrape; the API only accepts http(s) URLs):

```bash
python3 -m http.server 8001 -d testsite   # http://localhost:8001/books/index.html
```

Web app (Next.js, on http://localhost:3000; talks to the API on :8000):

```bash
cd web && cp .env.example .env.local && npm install && npm run dev
```
