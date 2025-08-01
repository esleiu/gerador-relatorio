# Sistema de Processamento Assíncrono com RabbitMQ

## Visão Geral

Este projeto demonstra um sistema baseado em filas utilizando RabbitMQ como Message-Oriented Middleware (MOM). O sistema é composto por três componentes principais:

- **API Gateway (Flask):** Recebe solicitações de geração de relatório e publica mensagens na fila de solicitações.
- **Worker de Relatório:** Consome as solicitações, gera um relatório (.txt) e publica uma notificação de conclusão em outra fila.
- **Worker de Notificação:** Consome as notificações e simula o envio de um aviso ao usuário (ex: email, push).

---

## Arquitetura

1. O usuário faz uma requisição HTTP POST para a API solicitando a geração de um relatório.
2. A API publica uma mensagem na fila `fila_solicitacoes_relatorios` do RabbitMQ.
3. O worker de relatório consome essa mensagem, gera o arquivo do relatório e publica uma mensagem de conclusão na fila `fila_notificacoes_relatorios`.
4. O worker de notificação consome as mensagens dessa segunda fila e simula o envio da notificação ao usuário.

---

## Estrutura dos Arquivos

```
projeto-mom/
│
├── api_produtora.py              # API Flask para envio das solicitações
├── trabalhador_relatorio.py      # Worker que processa as solicitações e gera relatório
├── trabalhador_notificacao.py    # Worker que envia avisos ao usuário
├── requirements.txt              # Dependências Python
└── README.md                     # Este arquivo
```

---

## Pré-requisitos e Configuração

Para rodar este projeto, você precisará de:

- **Python 3.8+** instalado.
- **Uma instância do RabbitMQ acessível.**
  Recomendado o [CloudAMQP](https://www.cloudamqp.com/), que oferece plano gratuito.  
  Substitua a URL de conexão do exemplo pela sua própria nos arquivos do projeto.
- **Instalar as dependências do Python** listadas em `requirements.txt`:
  ```bash
  pip install -r requirements.txt
  ```

---

## Como Rodar o Projeto

1. **Configure a URL do RabbitMQ:**

   Nos arquivos `api_produtora.py`, `trabalhador_relatorio.py` e `trabalhador_notificacao.py`, substitua a URL de conexão do RabbitMQ pela sua.

2. **Execute os componentes em terminais separados:**

   - Inicie o Worker de Relatório:
     ```bash
     python trabalhador_relatorio.py
     ```
   - Inicie o Worker de Notificação:
     ```bash
     python trabalhador_notificacao.py
     ```
   - Inicie a API Gateway:
     ```bash
     python api_produtora.py
     ```

3. **Teste a aplicação:**

   Abra um novo termial
   copie e envie todos os curls com enter para a API com um corpo JSON.

   Exemplo usando `curl`:
   ```bash
   curl -X POST http://127.0.0.1:5000/solicitar-relatorio      -H "Content-Type: application/json"      -d '{"id_usuario": "usuario123"}'
   curl -X POST http://127.0.0.1:5000/solicitar-relatorio -H "Content-Type: application/json" -d '{"id_usuario": "usuario01"}'
   curl -X POST http://127.0.0.1:5000/solicitar-relatorio -H "Content-Type: application/json" -d '{"id_usuario": "usuario02"}'
   curl -X POST http://127.0.0.1:5000/solicitar-relatorio -H "Content-Type: application/json" -d '{"id_usuario": "usuario03", "filtros": {"ano": 2022, "tipo": "financeiro"}}'
   curl -X POST http://127.0.0.1:5000/solicitar-relatorio -H "Content-Type: application/json" -d '{"id_usuario": "admin", "filtros": {"setor": "RH"}}'
   curl -X POST http://127.0.0.1:5000/solicitar-relatorio -H "Content-Type: application/json" -d '{"id_usuario": "teste", "filtros": {"periodo": "2023-01", "categoria": "vendas"}}'

   ```
   

   O terminal da API mostrará que a solicitação foi enviada para a fila.  
   O terminal do trabalhador_relatorio.py mostrará o processamento e a geração do arquivo.  
   O terminal do trabalhador_notificacao.py mostrará o envio da notificação.



## Observações

- O sistema pode ser testado com múltiplas requisições simultâneas para demonstrar o uso de filas.

---
