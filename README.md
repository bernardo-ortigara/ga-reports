# GA Reports

Automação que envia, todo mês, um relatório do Google Analytics 4 para cada cliente de uma agência de sites.

## O problema

Na agência, todo dia 5 alguém precisava abrir o Google Analytics de cada cliente, copiar os números do mês anterior, montar um email e enviar. Com 10 clientes, isso já tomava horas. Com 100, seria inviável, e um cliente esquecido ou um número copiado errado passaria despercebido.

## A solução

Um job que roda sozinho no Google Cloud, todo dia 5 às 9h:

1. busca os clientes ativos no banco de dados;
2. para cada um, consulta os números do mês anterior no Google Analytics;
3. monta um email em HTML com o layout da agência, comparando com o mês anterior;
4. envia para os contatos de cada cliente;
5. manda para a agência um resumo com quem recebeu e quem falhou, e por quê.

Se um cliente falhar, os outros continuam recebendo. Se o job rodar duas vezes, ninguém recebe o relatório repetido.

## Arquitetura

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

### Organização do código

| Pasta / arquivo | Responsabilidade |
|---|---|
| `app/main.py` | Ponto de entrada: lê as opções de terminal e monta as peças |
| `app/runner.py` | Orquestra o envio: um cliente por vez, com falhas isoladas |
| `app/analytics/` | De onde vêm os números: um contrato (`AnalyticsProvider`) e as implementações |
| `app/reporting/` | Período, formatação e o template do email (Jinja2) |
| `app/db/` | Modelos, consultas e o histórico de envios |
| `app/mailer.py` | Envio pelo Resend, com o redirecionamento de testes |

## Decisões técnicas

**Nunca enviar o mesmo relatório duas vezes.** Cada envio fica registrado na tabela `report_runs`, com uma restrição única por cliente e mês. Antes de enviar, o sistema confere o histórico: quem já recebeu é pulado, e quem falhou é tentado de novo. Rodar o job duas vezes tem o mesmo efeito que rodar uma vez (idempotência). Para reenviar de propósito, existe o `--force`.

**Uma falha não derruba as outras.** Cada cliente é processado dentro do seu próprio `try/except`. No fim, a agência recebe um resumo com o motivo de cada falha, e o programa termina com código de erro, o que faz o Cloud Run marcar a execução como falha.

**Fonte de dados plugável.** O resto do sistema depende só do contrato `AnalyticsProvider` (uma classe abstrata), e não do Google Analytics diretamente. Em desenvolvimento e nos testes, um provedor falso gera os números; em produção, o provedor do GA4. A troca é feita por uma variável de ambiente.

**Testes sem banco, sem email e sem rede.** O runner recebe o provedor, o mailer e o histórico de fora (injeção de dependência). Nos testes, eles são substituídos por versões falsas que só registram o que aconteceu.

**Impossível mandar email de teste para um cliente real.** Fora de produção, a variável `EMAIL_OVERRIDE` é obrigatória e redireciona todos os envios para um endereço só. Para conferir um relatório sem enviar nada, existe o `--dry-run`, que salva os emails como arquivos HTML.

**Nenhuma chave guardada.** Em produção, o job roda como uma service account, que lê as senhas do Secret Manager. O GitHub Actions faz o deploy por Workload Identity Federation: a cada execução, troca um token temporário do GitHub por uma permissão que expira em uma hora. Cada identidade tem só as permissões de que precisa.

**Banco de testes separado do de produção.** A máquina local usa o branch `development`, e o Google Cloud usa o `production`. A estrutura do banco é versionada com migrations do Alembic.
