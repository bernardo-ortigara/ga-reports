# Deploy no Google Cloud

## Arquitetura

- **Artifact Registry** (`us-east1`, repositório `ga-reports`): guarda a imagem Docker
- **Cloud Build**: monta a imagem na nuvem (amd64)
- **Secret Manager**: `database-url` e `resend-api-key`
- **Cloud Run Job** `ga-reports`: roda `python -m app.main`
- **Cloud Scheduler** `ga-reports-monthly`: dispara o job todo dia 5, às 9h (America/Sao_Paulo)
- **Service account** `ga-reports@...`: identidade do job (lê os segredos, roda o job e, no futuro, lê o GA4, sem arquivo de chave)
- **Neon**: branch `production` para a nuvem, branch `development` para a máquina local

## Atualizar o código em produção

Depois de um merge na `main`:

```bash
gcloud builds submit --tag us-east1-docker.pkg.dev/PROJECT_ID/ga-reports/ga-reports:latest .
gcloud run jobs update ga-reports --image=us-east1-docker.pkg.dev/PROJECT_ID/ga-reports/ga-reports:latest
```

O `update` é necessário porque o job guarda a versão exata da imagem no momento em que foi criado ou atualizado.

## Rodar manualmente

```bash
gcloud run jobs execute ga-reports --wait
```

## Ver os logs

```bash
gcloud logging read 'resource.type="cloud_run_job" AND resource.labels.job_name="ga-reports"' --freshness=1h --limit=50 --format="value(textPayload)"
```

## Migrations no banco de produção

```bash
DATABASE_URL="<url do branch production>" alembic upgrade head
```

## Antes de ir para produção de verdade

- [ ] GA4 real implementado (issue #10)
- [ ] Clientes de demonstração removidos do banco `production` e clientes reais cadastrados
- [ ] Domínio verificado no Resend e `EMAIL_FROM` atualizado
- [ ] `gcloud run jobs update ga-reports --update-env-vars=ENVIRONMENT=production,ANALYTICS_BACKEND=ga4 --remove-env-vars=EMAIL_OVERRIDE`