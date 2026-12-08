# GA Reports

Automação que envia, todo mês, um relatório do Google Analytics 4 para cada cliente de uma agência de sites.

## Como funciona

Todo dia 5, às 9h, um job no Google Cloud busca os clientes no banco, consulta os números do mês anterior no Google Analytics, monta um email em HTML e envia. No fim, a agência recebe um resumo com quem recebeu e quem falhou.

```mermaid
flowchart LR
    Scheduler["Cloud Scheduler<br/>dia 5, às 9h"] --> Job["Cloud Run Job<br/>imagem Docker"]
    Secrets["Secret Manager"] -.-> Job
    Job --> DB[("Postgres<br/>Neon")]
    Job --> GA4["Google Analytics<br/>Data API"]
    Job --> Resend["Resend<br/>envio de email"]
    GitHub["GitHub Actions<br/>CI/CD"] -->|imagem nova| Registry["Artifact Registry"]
    Registry --> Job
```

## Destaques

- **Sem envios duplicados:** cada envio fica registrado no banco; rodar o job de novo só tenta quem falhou.
- **Falhas isoladas:** um cliente com erro não impede os outros de receberem.
- **Seguro para testar:** fora de produção, todos os emails são redirecionados para um endereço de teste, e o `--dry-run` gera os emails sem enviar nada.
- **Fonte de dados plugável:** o sistema depende de uma interface, e não do Google Analytics diretamente, o que permite testar com dados falsos.
- **Sem chaves guardadas:** senhas no Secret Manager, e deploy pelo GitHub Actions com Workload Identity Federation.
- **CI/CD:** testes em todo pull request e deploy automático a cada merge.

## Stack

Python 3.12 · SQLAlchemy · Alembic · Jinja2 · PostgreSQL (Neon) · Resend · Docker · Google Cloud Run · GitHub Actions

## Rodando localmente

```bash
python3.12 -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt
cp .env.example .env           # preencha as variáveis
alembic upgrade head
python -m scripts.seed_demo
python -m app.main --dry-run   # gera os emails em output/dry-run/, sem enviar
pytest
```

O deploy no Google Cloud está descrito em [`docs/deploy.md`](docs/deploy.md).