# GA Reports

Python job that emails each client of a web agency their monthly
Google Analytics 4 report, on the 5th of every month. Runs on
Cloud Run Jobs, triggered by Cloud Scheduler.

In progress (phase 2): an internal web interface for the agency team.
`web/` (Next.js) talks to `api/` (FastAPI), which reuses the `app/` package.

- Interface users: agency team only. No public sign-up.
  Login with Google + an allowlist of emails.
- One isolated install per agency (own database, job and infra).
  Never multi-tenant.

Design: Figma file https://www.figma.com/design/iicnwW9sPEh3je95PKxY9M/GA-Reports
Screens (frame names): Login, Clientes, Cliente, Histórico, Pré-visualizar.
States are extra frames named "<Screen> / <State>".

## Commands

Run everything from the repo root, with the venv active
(`source .venv/bin/activate`, Python 3.12).

- Install: `pip install -r requirements.txt`
- Tests: `pytest` (no database or network needed)
- Check a report without sending: `python -m app.main --dry-run`
  (saves HTML to `output/dry-run/`; options: `--month 2026-11`, `--client <slug>`)
- Apply migrations: `alembic upgrade head`
- Demo data: `python -m scripts.seed_demo`
- Run the API: `uvicorn api.main:app --reload` (interactive docs at
  http://127.0.0.1:8000/docs; needs `WEB_ORIGIN` in `.env`)

Web app (Node 22, from `web/`):

- Install and run: `cd web && npm install && npm run dev` (http://localhost:3000)
- Lint: `npm run lint`
- Build: `npm run build`

The local `.env` points to the Neon `development` branch. Never point it at `production`.
Prefer `--dry-run`: a real run records rows in `report_runs`,
and the next run skips those clients.

## Architecture

`app/` is a Python package with one piece per responsibility.
`ReportRunner` (`app/runner.py`) only calls the pieces in order.

- `app/main.py`: entry point (argparse, picks the pieces)
- `app/wiring.py`: builds the real sending pieces (`build_report_runner`), with the
  `EMAIL_OVERRIDE` rule in `build_mailer`. Used by the job and the API; never build
  a `Mailer` anywhere else
- `app/analytics/`: the `AnalyticsProvider` contract (`base.py`) and its
  implementations; `get_provider()` picks one from `ANALYTICS_BACKEND`
- `app/reporting/`: periods, pt-BR formatting, email rendering (Jinja2 + css-inline)
- `app/db/`: SQLAlchemy models, queries, `ReportHistory` and `ResendHistory`
  (a failed resend from the web never erases a month already sent)
- `migrations/`: Alembic
- `tests/`: pytest with fakes (`SpyMailer`, `FakeHistory`)

Dependencies are injected: `ReportRunner` receives the mailer, the provider
and the history. To change behavior, write a new implementation of the
contract (like `FileMailer` or `NoHistory`); don't add `if`s inside the runner.

Phase 2: `api/` imports from `app/` and never duplicates its logic.
Endpoints in `api/main.py`, response schemas in `api/schemas.py`,
shared dependencies (database session, later the login check) in `api/deps.py`.
Queries always live in `app/db/queries.py`.
`web/` never talks to the database; it only calls `api/`.

`web/` is a Next.js app (App Router, Tailwind, shadcn/ui; dark theme only,
tokens from the Figma "Design system" page in `web/app/globals.css`):

- `web/app/(app)/`: the pages behind the sidebar (login lives outside it)
- `web/components/`: UI; `web/components/ui/` is shadcn
- `web/lib/`: server-side helpers
- `web/` only reaches the API through `web/lib/api.ts`, server-side (added in #37)

### Authentication

- Google login with Better Auth, no database: the session lives in an encrypted
  httpOnly cookie (`web/lib/auth.ts` server, `web/lib/auth-client.ts` browser,
  routes in `web/app/api/auth/[...all]`).
- `ALLOWED_EMAILS` is checked twice: `user.validateUserInfo` at sign-in (web) and
  `require_user` in `api/deps.py` (API). Both `.env` files need the same list.
- `web/proxy.ts` validates the session on every page except `/login` and `/api/auth`.
- Pages get data only through `apiFetch` / `apiFetchText` (`web/lib/api.ts`, server-only), which signs
  a 5-minute HS256 JWT with `API_JWT_SECRET`; the API checks it in `require_user`.
  Every API endpoint except `/health` is behind `require_user`.
- Never call the API from the browser and never use `NEXT_PUBLIC_*` for secrets.

## Conventions

- Code, commits, branches and PRs in English. UI text in Brazilian Portuguese.
- One branch per issue, from an up-to-date `main`:
  `git switch main && git pull && git switch -c <type>/<N>-<short-description>`
  (types: feat, fix, docs, ci, build, refactor, test, chore)
- Small commits, one subject each, Conventional Commits: `feat(api): add GET /clients`
- PR title in Conventional Commits; body with **What**, **How to test** and `Closes #N`.
- `main` is protected: PR required, the `tests` check must pass, squash merge.
- No AI attribution lines (`Co-Authored-By`, "Generated with") in commits, PRs or issues.

## Rules

Always:
- Run `pytest` before saying a task is done. All tests must pass.
- Commit every change before pushing (`git status` must be clean).
- Follow the issue's acceptance criteria. If something is unclear
  or out of scope, stop and ask.

Never:
- Merge PRs or push to `main`. Only Bernardo merges.
- Create or edit Alembic migrations without asking first. Alembic is
  the only owner of the database schema.
- Change `app/` unless the issue asks for it.
- Run `gcloud` commands that change infrastructure, or connect to
  the `production` database.
- Run `python -m app.main` without `--dry-run`.
- Put secrets in code, in `NEXT_PUBLIC_*` variables or in commits.
- Build SQL with string formatting. Use SQLAlchemy parameters.
- Add a dependency without explaining why in the PR.

Security (phase 2): every `api/` endpoint requires a valid login,
except the health check. Protecting a page in `web/` is not enough.

## Working on an issue

1. Read it: `gh issue view <N>`. If it names a screen, read that frame
   in the Figma file linked at the top of this file, using the Figma MCP.
2. Write a short plan (files to change, approach, tests) and
   wait for approval before changing any file.
3. Create the branch (see Conventions).
4. Implement in small commits. Each acceptance criterion
   gets at least one test.
5. Verify: `pytest` passes and every acceptance criterion is met.
6. Push, open the PR, and run `gh pr checks --watch` until `tests` is green.
7. Report: what changed, what was left out, open questions.