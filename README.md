# NyaySetu(Turn2Law-Clone)

NyaySetu is a legal-tech monorepo for Indian users. It combines a Next.js frontend, a FastAPI backend, shared packages, and early AI-assisted legal workflows for document drafting, legal navigation, and guided user support.

The UI and most packages use the name `NyaySetu`. A few backend/report files still reference `Turn2Law`, so you may see both names in the codebase while the project is being cleaned up.

## What this repository includes

- Marketing pages and product shell built with Next.js
- FastAPI backend with modular API routes under `/api/v1`
- Shared packages for UI, types, AI interfaces, and frontend utilities
- Early document-generation flows for templates such as NDA, service agreement, employment agreement, rental agreement, and custom contracts
- AI workflow scaffolding for legal reasoning, extraction, clause planning, and PDF generation
- Database models, service layers, and baseline Alembic migration support

## Monorepo structure

```text
.
|-- apps/
|   |-- web/       Next.js 15 frontend
|   |-- api/       FastAPI backend
|   `-- worker/    Placeholder area for async/background jobs
|-- packages/
|   |-- ai/        Shared AI contracts
|   |-- types/     Shared TypeScript types
|   |-- ui/        Shared UI primitives and brand tokens
|   |-- utils/     Shared frontend helpers
|   `-- config/    Config notes/placeholders
|-- scripts/
|   `-- dev.mjs    Local dev runner
`-- docker-compose.yml
```

## Tech stack

- Frontend: Next.js 15, React 19, TypeScript
- Backend: FastAPI, SQLAlchemy 2, Pydantic Settings, Alembic
- AI: Google Gemini SDK, LangChain Core, LangGraph
- Database and infra: PostgreSQL, Redis, MinIO
- Workspace tooling: `pnpm`

## Prerequisites

Install these before starting:

- Node.js 22+
- `pnpm` 10+
- Python 3.12+

Optional for the full containerized stack:

- Docker Desktop

## Local development

### 1. Install JavaScript dependencies

```bash
pnpm install
```

### 2. Create a Python virtual environment

From the repository root:

```powershell
py -3.12 -m venv .venv
.venv\Scripts\Activate.ps1
Set-Location apps/api
pip install -e ".[dev]"
Set-Location ../..
```

Notes:

- The root `pnpm dev` script expects the Python interpreter at `.venv\Scripts\python.exe`.
- The provided dev runner is currently Windows-oriented because it uses `cmd.exe` and the Windows virtualenv path.

### 3. Configure environment variables

Create a root `.env` file from the example:

```bash
cp .env.example .env
```

On Windows PowerShell:

```powershell
Copy-Item .env.example .env
```

You can also place backend-only overrides in `apps/api/.env`. The backend reads both:

- `.env`
- `apps/api/.env`

Important variables:

- `NEXT_PUBLIC_API_BASE_URL`: frontend-to-API URL for the browser
- `DATABASE_URL`: database connection string
- `REDIS_URL`: Redis connection string
- `GOOGLE_AI_API_KEY`: enables Gemini-powered AI flows
- `USE_LLM`: enables or disables LLM-backed behavior

### 4. Start the app

From the repository root:

```bash
pnpm dev
```

This starts:

- the Next.js app on `http://localhost:3000`
- the FastAPI app on `http://localhost:8000`

### Local database behavior

The root `pnpm dev` script automatically falls back to SQLite if `DATABASE_URL` is not set:

```text
sqlite:///./storage/dev.db
```

That makes it the quickest way to get the project running locally without PostgreSQL.

## Running services separately

Use these if you do not want the combined dev runner:

Frontend:

```bash
pnpm dev:web
```

Backend:

```bash
pnpm dev:api
```

Important:

- `pnpm dev:api` does not inject the SQLite fallback from `scripts/dev.mjs`.
- If you run the API separately, make sure `DATABASE_URL` is configured in `.env` or `apps/api/.env`.

## Docker development

To run the full stack with containers:

```bash
docker compose up --build
```

This starts:

- `web` on `http://localhost:3000`
- `api` on `http://localhost:8000`
- PostgreSQL on `localhost:5432`
- Redis on `localhost:6379`
- MinIO on `http://localhost:9000`
- MinIO console on `http://localhost:9001`

Docker uses environment values from:

- `.env.example`
- `apps/api/.env`

## Useful URLs

- Frontend: `http://localhost:3000`
- API health check: `http://localhost:8000/health`
- Swagger docs: `http://localhost:8000/docs`
- ReDoc: `http://localhost:8000/redoc`

## Useful commands

```bash
pnpm dev
pnpm dev:web
pnpm dev:api
pnpm build
pnpm lint
pnpm typecheck
pytest apps/api/tests
```

## API areas currently scaffolded

The backend already includes route groups for:

- `auth`
- `cases`
- `consultations`
- `chat`
- `navigator`
- `documents`
- `messages`
- `public`
- `lawyers`
- `admin`

## Current status

This repository is a strong foundation rather than a fully production-ready product. A lot of the structure is already in place:

- frontend routes and shells
- backend routing and service layers
- document generation pipeline pieces
- AI integration hooks
- schema and model groundwork

Some parts are still scaffolded or evolving, especially around background workers, operational hardening, and naming consistency.

## Security note

Treat all `.env` files as private. Do not commit real API keys, secrets, or production credentials to the repository.
