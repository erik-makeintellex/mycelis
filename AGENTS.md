# Mycelis Repository Guidelines & Quick Start

## Core Orientation
- Primary focus: empower operators to define recurring AI teams (mission, cadence, lead charter, guardrails) while backend meta agents generate personas/workflows. Meta agents stay backend-managed; UI only triggers them.
- MCP tooling, licensing tiers, and RBAC determine which controls appear—consult the docs below for current scope.

## Documents to Review Before Any Work
- `.build/team_composer_revamp_prd.md` – product vision, personas, guardrail principles.
- `.build/team_composer_revamp_plan.md` – phased roadmap and milestone breakdown.
- `.build/team_composer_pricing_strategy.md` – tier/licensing rules for RBAC and connectors.
- `.build/agent_state.md` & `.build/agent_log.yml` – current status and operational notes (update after each session).

## Fresh Session Checklist
1. Read the documents above to align on objectives, constraints, and latest progress.
2. Verify build health (`npm run build`; backend tests with `uv run pytest` as needed).
3. Choose the next task from the roadmap/state logs (wizard steps, meta-agent integration, licensing hooks, etc.).
4. Record outcomes or blockers in `.build/agent_state.md` / `.build/agent_log.yml`.
5. Use Conventional Commits; add `.build` updates with `git add -f` (directory is ignored).

## Tooling Conventions
- Python workflows use `uv` / `uvx` (including Docker Compose wrappers).
- Backend migrations may require DB access; log attempts if the sandbox cannot reach Postgres.
- Keep TypeScript lint/build green; run `npm run lint` / `npm run build` before committing.

## Project Structure & Module Organization
The FastAPI backend lives in `backend/app` with database migrations in `backend/alembic`, while backend tests sit in `backend/tests`. The React + TypeScript client is under `frontend/src`, with shared UI primitives in `frontend/src/components` and API hooks in `frontend/src/features`. Docker assets (`docker-compose.yml`, per-service `Dockerfile`s) and Kubernetes manifests (`kubernetes/`) enable local or cluster deployments; reusable operational helpers reside in `scripts/` and additional product context in `docs/`. When touching API contracts, update `openapi.yml` and the paired documentation stubs.

## Build, Test, and Development Commands
Use `make up` or `make up-dev` to boot the full stack; `make status` and `make health` confirm service readiness. For isolated work, run `uv run pytest` from `backend/` or `npm run dev` and `npm run build` from `frontend/`. Repository-wide linting and typing checks are wrapped by `make lint`; `make validate-frontend` executes the Vite build plus type verification. Prefer `docker compose logs -f mycelis-command` or service-specific `make logs-*` targets while debugging. Backend tooling expects the DSN `postgresql+asyncpg://mycelis:mycelis_dev_password@localhost:5432/mycelis`; export `POSTGRES_PASSWORD=mycelis_dev_password` when running migrations or tests locally.

## Coding Style & Naming Conventions
Python follows Black formatting (88-char lines) with `isort` imports and Ruff enforcing lint rules; keep modules and functions in `snake_case` and ORM models in `PascalCase`. Run `uv run black app tests` and `uv run isort app tests` before committing. Frontend code is linted by ESLint with the TypeScript plugin—use two-space indents, PascalCase for components, camelCase for hooks/utilities, and colocate component styles beside their implementation. Avoid committing generated artifacts (`dist/`, coverage reports) or secrets.

## Testing Guidelines
Backend suites use strict `pytest` markers (`slow`, `integration`); mirror them in new tests and keep coverage from regressing by running `make test` or `uv run pytest --cov=app`. Frontend unit tests run with `npm run test` and coverage via `npm run test:coverage`; Playwright end-to-end checks live in `frontend/e2e` and execute with `npm run test:e2e`. Add fixtures or mock data under `frontend/tests` or `backend/tests/fixtures`, and document complex scenarios in the PR description when automated coverage is impractical.

## Commit & Pull Request Guidelines
Follow Conventional Commits (`feat:`, `fix:`, `chore:`, optional scopes) as seen in history, keeping messages imperative and under 72 characters. Each pull request should summarize intent, list validation commands run, reference related issues, and include UI screenshots or API samples when behavior changes. Request review once CI is green and assign domain reviewers (backend, frontend, or infrastructure) matching the files you touched.
