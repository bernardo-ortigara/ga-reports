# Deploying to Google Cloud and Vercel

## Architecture

- **Artifact Registry** (`us-east1`, repository `ga-reports`): stores the Docker image
- **Cloud Build**: builds the image in the cloud (amd64), for manual deploys
- **Secret Manager**: `database-url`, `resend-api-key` and `api-jwt-secret`
- **Cloud Run Job** `ga-reports`: runs `python -m app.main`
- **Cloud Run service** `ga-reports-api`: the API, from the same image, with a `uvicorn api.main:app` command
- **Cloud Scheduler** `ga-reports-monthly`: triggers the job on the 5th of every month, at 9 a.m. (America/Sao_Paulo)
- **Cloud Storage**: private bucket with the report PDFs; the job writes them, the API opens them through signed URLs
- **Service account** `ga-reports@...`: identity of the job and the API (reads the secrets, runs the job, signs the PDF links and, later, reads GA4, with no key file)
- **Vercel**: the web app, Root Directory `web`, deployed from `main`
- **Neon**: `production` branch for the cloud, `development` branch for the local machine

## Updating the code in production

GitHub Actions does it on every merge to `main`: it builds and pushes the image, updates the `ga-reports` job and then the `ga-reports-api` service. Vercel deploys the web app from `main` on its own.

To do it by hand:

```bash
gcloud builds submit --tag us-east1-docker.pkg.dev/PROJECT_ID/ga-reports/ga-reports:latest .
gcloud run jobs update ga-reports --region=us-east1 --image=us-east1-docker.pkg.dev/PROJECT_ID/ga-reports/ga-reports:latest
gcloud run services update ga-reports-api --region=us-east1 --image=us-east1-docker.pkg.dev/PROJECT_ID/ga-reports/ga-reports:latest
```

The `update` is needed because the job and the service keep the exact image version from when they were created or last updated.

## Running manually

```bash
gcloud run jobs execute ga-reports --wait
```

## Viewing the logs

```bash
gcloud logging read 'resource.type="cloud_run_job" AND resource.labels.job_name="ga-reports"' --freshness=1h --limit=50 --format="value(textPayload)"
gcloud logging read 'resource.type="cloud_run_revision" AND resource.labels.service_name="ga-reports-api"' --freshness=1h --limit=50 --format="value(textPayload)"
```

## Migrations on the production database

```bash
DATABASE_URL="<production branch url>" alembic upgrade head
```

## Production settings

Names only; the values live in the places below, never in the repository.

| Name | Where it lives | What it does |
| --- | --- | --- |
| `DATABASE_URL` | Secret Manager (`database-url`), on the job and the service | Connection to the Neon `production` branch |
| `RESEND_API_KEY` | Secret Manager (`resend-api-key`), on the job and the service | Sends the emails through Resend |
| `API_JWT_SECRET` | Secret Manager (`api-jwt-secret`) on the service; Vercel Production env | Signs (web) and checks (API) the short token on every API call |
| `ENVIRONMENT` | Cloud Run job env and service env | `production` lets emails reach the real clients |
| `ANALYTICS_BACKEND` | Cloud Run job env and service env | Picks the data source (`fake` for now, `ga4` after issue #10) |
| `EMAIL_OVERRIDE` | Cloud Run job env and service env | Outside production, every email goes to this address |
| `EMAIL_FROM` | Cloud Run job env and service env | Sender of the reports |
| `ADMIN_EMAIL` | Cloud Run job env | Receives the summary at the end of each run |
| `REPORTS_BUCKET` | Cloud Run job env and service env | Bucket where the PDFs are stored |
| `SIGNER_SERVICE_ACCOUNT` | Cloud Run service env | Service account that signs the PDF links |
| `ALLOWED_EMAILS` | Cloud Run service env; Vercel Production env | Emails allowed to use the web app |
| `WEB_ORIGIN` | Cloud Run service env | Web app address the API accepts (CORS) |
| `API_URL` | Vercel Production env | API address, called by the Next.js server |
| `BETTER_AUTH_URL` | Vercel Production env | Public web app address, used by the login |
| `BETTER_AUTH_SECRET` | Vercel Production env | Encrypts the session cookie |
| `GOOGLE_CLIENT_ID` | Vercel Production env | Google OAuth client for the login |
| `GOOGLE_CLIENT_SECRET` | Vercel Production env | Google OAuth client for the login |

`API_JWT_SECRET` and `ALLOWED_EMAILS` must be the same on the API and on Vercel: with different secrets the API rejects every call, and with different lists someone can log in and then get no data.

## Changing the web address

Add the new address first and remove the old one only after testing.

- [ ] Vercel: add the domain and update `BETTER_AUTH_URL`, then redeploy
- [ ] Google OAuth client: add the new address to the authorized JavaScript origins and `<new address>/api/auth/callback/google` to the redirect URIs
- [ ] API: update `WEB_ORIGIN` on `ga-reports-api`
- [ ] Test the login and a page with data, then remove the old address from all three

## Giving someone access

- [ ] Add the email to `ALLOWED_EMAILS` on Vercel, then redeploy
- [ ] Add the same email to `ALLOWED_EMAILS` on `ga-reports-api`
- [ ] Add it as a test user on the Google consent screen

## Before going to production for real

- [ ] Real GA4 implemented (issue #10)
- [ ] Demo clients removed from the `production` database and real clients added
- [ ] Domain verified on Resend and `EMAIL_FROM` updated
- [ ] `gcloud run jobs update ga-reports --update-env-vars=ENVIRONMENT=production,ANALYTICS_BACKEND=ga4 --remove-env-vars=EMAIL_OVERRIDE`
- [ ] `gcloud run services update ga-reports-api --update-env-vars=ENVIRONMENT=production,ANALYTICS_BACKEND=ga4 --remove-env-vars=EMAIL_OVERRIDE`
