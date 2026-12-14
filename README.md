# GA Reports

Automation that emails each client of a web agency a monthly Google Analytics 4 report, plus an internal web app where the agency team manages it all.

## How it works

On the 5th of every month, at 9 a.m., a job on Google Cloud fetches the clients from the database, pulls last month's numbers from Google Analytics, builds an HTML email with a PDF attached and sends it. At the end, the agency gets a summary of who received it and who failed.

Through the web app, the team manages clients, sees the history of every send, opens the PDFs, and previews and resends a report.

```mermaid
flowchart LR
    Team["Agency team"] --> Web["Web app<br/>Vercel"]
    Web --> API["API<br/>Cloud Run service"]
    Scheduler["Cloud Scheduler<br/>5th, 9 a.m."] --> Job["Cloud Run Job<br/>Docker image"]
    Secrets["Secret Manager"] -.-> Job
    Secrets -.-> API
    Job --> DB[("Postgres<br/>Neon")]
    API --> DB
    Job --> GA4["Google Analytics<br/>Data API"]
    Job --> Resend["Resend<br/>email sending"]
    Job --> Storage["Cloud Storage<br/>PDFs"]
    API --> Storage
    GitHub["GitHub Actions<br/>CI/CD"] -->|new image| Registry["Artifact Registry"]
    Registry --> Job
    Registry --> API
```

## Highlights

- **No duplicate sends:** every send is recorded in the database; running the job again only retries the ones that failed.
- **Isolated failures:** one client with an error doesn't stop the others from getting their report.
- **Safe to test:** outside production, every email is redirected to a test address, and `--dry-run` builds the emails without sending anything.
- **Pluggable data source:** the system depends on an interface, not on Google Analytics directly, so it can be tested with fake data.
- **No stored keys:** passwords live in Secret Manager, and GitHub Actions deploys with Workload Identity Federation.
- **CI/CD:** tests on every pull request and automatic deploy on every merge.
- **Google login with an allowlist:** only listed emails get in, and there is no user table.
- **The browser never calls the API:** the Next.js server calls it with a short-lived signed JWT.
- **Private PDFs:** they live in a private bucket and open through signed URLs that expire in minutes.
- **One image:** the job and the API run from the same Docker image.

## Stack

Python 3.12 · FastAPI · SQLAlchemy · Alembic · Jinja2 · WeasyPrint · PostgreSQL (Neon) · Resend · Next.js (App Router, TypeScript) · Tailwind · shadcn/ui · Better Auth · Docker · Google Cloud Run · Cloud Storage · Vercel · GitHub Actions

## Running locally

```bash
python3.12 -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt
cp .env.example .env           # fill in the variables
alembic upgrade head
python -m scripts.seed_demo
python -m app.main --dry-run   # builds the emails in output/dry-run/, without sending
pytest
```

API and web app (in two terminals; `web/.env.example` lists the web variables):

```bash
uvicorn api.main:app --reload             # http://127.0.0.1:8000/docs
cd web && npm install && npm run dev      # http://localhost:3000
```

Deploying to Google Cloud and Vercel is described in [`docs/deploy.md`](docs/deploy.md).
