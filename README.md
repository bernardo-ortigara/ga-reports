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
