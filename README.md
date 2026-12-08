
# Projeto de Bloco - TP5

Projeto desenvolvido por Junior, Matheus e Paulo para a disciplina Projeto de Bloco do curso de Análise e Segurança de Agentes de IA do Instituto Infnet.

## Objetivo

O projeto utiliza o [Customer Support Ticket Dataset](https://www.kaggle.com/datasets/suraj520/customer-support-ticket-dataset) como base para um sistema de atendimento ao cliente. A variável `Ticket Type` representa a intenção do usuário e `Ticket Description` é o texto usado como entrada.

## Evolução do Projeto

### TP2

O TP2 reuniu a análise exploratória completa dos dados e uma API FastAPI com persistência em SQLite, autenticação JWT, controle de acesso por proprietário, validação de entrada, rate limiting e headers HTTP de segurança.

### TP3

No TP3, o notebook recebeu uma regressão linear com análise de resíduos e a formalização do problema de classificação. A API passou a contar com testes de segurança executados no GitHub Actions, rotas documentadas em `/docs` e uma auditoria com OWASP ZAP. O planejamento da etapa seguinte foi registrado em `others/planejamento.md`.

### TP4

No TP4, foi implementado o classificador de intenções com TF-IDF e LogisticRegression, integrado à API e ao agente de atendimento. Posteriormente, foi acrescentado o controle de acesso baseado em papéis (RBAC), diferenciando usuários comuns e administradores.

### TP5

O TP5 dá continuidade ao desenvolvimento do agente de atendimento, aprimorando a integração de ferramentas com a API FastAPI por meio do OpenAI Agents SDK.

Nesta etapa, foram implementados:

- Validação dos dados de entrada da ferramenta com modelos Pydantic tipados.
- Integração da ferramenta de classificação com a API FastAPI via requests e autenticação JWT.
- Controle do ciclo de execução do agente com `tool_use_behavior`.
- Uso obrigatório de ferramentas específicas com `tool_choice`.
- Testes comparativos entre os diferentes comportamentos do agente.

O TP5 também contempla uma etapa de avaliação de segurança envolvendo as aplicações desenvolvidas pelas equipes adversárias, buscando identificar e documentar possíveis vulnerabilidades.

## Onde está cada exercício do TP3

1. Regressão linear e análise do modelo: seção 9 de `eda/eda_tp3.ipynb`.
2. Formalização do problema de classificação: seção 10 de `eda/eda_tp3.ipynb`.
3. Testes automatizados de segurança: `tests/test_security.py`.
4. Integração dos testes com GitHub Actions: `.github/workflows/testes.yml`.
5. Auditoria final com OWASP ZAP: `zap/scan_passivo_zap_TP3.md` e `zap/relatorio_zap_TP3.html`. A documentação das rotas em `/docs` está em `fastapi/routes/` e `fastapi/main.py`.
6. Planejamento do modelo de classificação e do teste adversarial: `others/planejamento.md`, incluindo a URL da API da equipe.

## Estrutura

```text
.github/workflows/testes.yml  Pipeline de CI com os testes
data/                         Dataset em CSV
eda/eda_tp3.ipynb             Notebook com o EDA completo do TP1, TP2 e TP3
eda/classificacao_tp4.ipynb   Classificação, avaliação e documentação do TP4
agente/                       Agente de atendimento e dependências
fastapi/
  main.py                     Entrada da aplicação
  database.db                 Banco SQLite com dados de exemplo
  sqlite_database.py          Criação das tabelas e população inicial do banco
  sqlite_populate.py          População do banco com os dados de exemplo
  models/                     Modelos Pydantic e SQLModel
  routes/                     Rotas da API
    classificacao.py          Classificação de intenções
    administracao.py          Endpoint administrativo protegido
  ml/classificador.joblib     Pipeline treinado
  security/                   JWT, senhas e rate limiting
others/                       DFD da API e planejamento da próxima etapa
tests/                        Testes automatizados de segurança
zap/                          Relatório e análise do scan passivo
```

## Instalação

Recomendamos Python 3.12, versão utilizada no desenvolvimento do TP4.

```bash
python3.12 -m venv .venv
source .venv/bin/activate
pip install -r fastapi/requirements.txt -r eda/requirements.txt -r agente/requirements.txt
```

No Windows, a ativação do ambiente é feita com:

```powershell
.venv\Scripts\activate
```

## Configuração da chave JWT

A chave de assinatura não fica armazenada no código. Antes de iniciar a API, defina `JWT_SECRET` com pelo menos 32 caracteres:

```bash
export JWT_SECRET="$(python -c 'import secrets; print(secrets.token_urlsafe(48))')"
```

Em PowerShell:

```powershell
$env:JWT_SECRET = (python -c "import secrets; print(secrets.token_urlsafe(48))")
```

O arquivo `.env.example` mostra o nome esperado da variável. Quando ela não é definida, a aplicação gera uma chave temporária válida somente durante o processo atual.

## Banco de dados

O repositório contém `fastapi/database.db`. Para atualizar o esquema e popular os dados fictícios, preservando os registros existentes:

```bash
cd fastapi
python sqlite_database.py
```

O `sqlite_database.py` cria as tabelas, adiciona a coluna `role` quando necessário e chama `sqlite_populate.py` para popular os dados de exemplo. A população redefine as credenciais das contas fictícias. Utilize esses scripts apenas no ambiente de laboratório.

Para recriar o banco do zero, faça um backup antes e execute `python sqlite_database.py --recriar` dentro de `fastapi/`. Essa opção apaga o banco existente.

O banco contém três usuários e predictions pertencentes a proprietários diferentes. As senhas são armazenadas com PBKDF2-SHA256.

| Usuário | Senha de teste | Papel |
| --- | --- | --- |
| `admin` | `infnet` | Administrador |
| `usuario2` | `teste123` | Usuário comum |
| `usuario3` | `teste456` | Usuário comum |

As credenciais acima são exclusivamente fictícias, destinadas ao laboratório acadêmico. Não utilize essas contas em produção nem exponha a API sem controle de acesso externo.

O script de criação usa `sqlite3`, conforme solicitado. As consultas feitas pelas rotas usam SQLModel.

## Execução da API

Dentro de `fastapi/`, execute:

```bash
uvicorn main:app --reload
```

A documentação interativa fica disponível em `http://127.0.0.1:8000/docs`. Cada rota possui descrição, corpo ou parâmetros esperados, respostas possíveis e indicação de autenticação. As rotas protegidas podem ser testadas pelo botão **Authorize**.

### Rotas principais

| Método | Rota | Proteção | Finalidade |
| --- | --- | --- | --- |
| GET | `/health` | Pública | Verifica se a API está ativa |
| POST | `/auth/token` | Credenciais | Retorna um token JWT |
| POST | `/predict` | Bearer token | Cria uma prediction para o usuário autenticado |
| GET | `/predictions/{id}` | Bearer token e ownership | Retorna apenas recursos do próprio usuário |
| POST | `/classify` | Bearer token | Classifica a intenção e retorna a probabilidade |
| GET | `/admin/users` | Bearer token e papel admin | Lista ID, nome e papel dos usuários, sem senhas ou hashes |

O endpoint de autenticação aceita no máximo dez requisições por minuto por cliente.

## Controles de segurança

- autenticação com OAuth2 Password Bearer e JWT HS256 com expiração de 30 minutos;
- senhas armazenadas com salt e PBKDF2-SHA256;
- validação de entrada com Pydantic; os modelos anteriores que utilizam `extra="forbid"` rejeitam campos adicionais;
- consultas da API com SQLModel;
- verificação de ownership contra BOLA;
- controle de acesso por papéis (RBAC) no endpoint administrativo, como proteção contra BFLA;
- CORS limitado às origens locais configuradas;
- HSTS, X-Frame-Options, X-Content-Type-Options e Content-Security-Policy;
- rate limiting de 10 requisições por minuto em `/auth/token`;
- foreign keys habilitadas nas conexões SQLite.

## Testes

Na raiz do projeto, execute:

```bash
pytest tests/ -v
```

Os testes usam um banco temporário e cobrem:

- autenticação com credenciais válidas e inválidas;
- tentativa de acessar `/predict` sem token;
- tentativa de acessar uma prediction de outro usuário (BOLA);
- envio de campo extra no corpo da requisição;
- bloqueio por rate limiting após 10 requisições por minuto em `/auth/token`.

O workflow `.github/workflows/testes.yml` executa a mesma suíte no GitHub Actions a cada push e falha caso algum teste falhe.

### Testes manuais de RBAC

O endpoint `GET /admin/users` foi validado manualmente pelo Swagger:

| Cenário | Resultado observado |
| --- | --- |
| Sem autenticação | 401 Unauthorized |
| Usuário comum autenticado | 403 Forbidden |
| Administrador autenticado | 200 OK |

A autorização administrativa consulta o papel do usuário.

Após a implementação do RBAC, executamos novamente
a suíte de testes automatizados, obtendo 5 testes
aprovados, nenhuma falha e um aviso de depreciação.

Os testes específicos de RBAC foram realizados
manualmente pelo Swagger.

## EDA

Para abrir o notebook:

```bash
cd eda
jupyter notebook eda_tp3.ipynb
```

O notebook contém inspeção, qualidade, limpeza, análises univariada e multivariada, correlações, associações categóricas, outliers, dois testes de hipótese Mann-Whitney e conclusões. No TP3, foram adicionadas a regressão linear com R², RMSE, Residual Plot e Q-Q Plot (seção 9) e a formalização do problema de classificação (seção 10).

## OWASP ZAP

Os artefatos do scan passivo ficam em `zap/`. A auditoria final do TP3 cobriu todas as rotas da API e a documentação `/docs`, e não encontrou findings Medium ou High. O arquivo `scan_passivo_zap_TP3.md` registra a execução, o resultado e como reproduzir o scan; o relatório exportado é `relatorio_zap_TP3.html`.

## Planejamento

O arquivo `others/planejamento.md` registra o planejamento original com CountVectorizer e o alvo autorizado para o teste adversarial do TP4/TP5. Na implementação do TP4, adotamos TF-IDF conforme o enunciado. A URL e o escopo do teste adversarial devem ser confirmados com o grupo antes da execução.

## DFD

O diagrama de fluxo de dados está em `others/dfd_api.png`. O arquivo editável `others/dfd_api.drawio` também foi mantido no repositório.


---

## TP4 – Classificação de Intenções e Agente de IA

O TP4 dá continuidade ao projeto desenvolvido nas etapas
anteriores, integrando um modelo de classificação de
intenções à API FastAPI e a um agente de atendimento
utilizando o OpenAI Agents SDK.

### Exercícios desenvolvidos

1. Treinamento e avaliação do classificador de intenções.
2. Integração do modelo à API FastAPI com autenticação JWT.
3. Otimização de hiperparâmetros com GridSearchCV.
4. Desenvolvimento do agente de atendimento com OpenAI Agents SDK.

### Estrutura adicionada no TP4

- `eda/classificacao_tp4.ipynb`: treinamento, avaliação e documentação.
- `fastapi/ml/classificador.joblib`: pipeline treinado.
- `fastapi/routes/classificacao.py`: endpoint de classificação.
- `agente/agente_atendimento.py`: agente de atendimento.
- `agente/requirements.txt`: dependências do agente.
- `fastapi/routes/administracao.py`: funcionalidade administrativa com RBAC.

### Resultados do modelo

| Métrica | Baseline | LogisticRegression | GridSearchCV |
|---|---:|---:|---:|
| Acurácia | 20,72% | 19,48% | 19,48% |
| F1-score Macro | 0,0687 | 0,1944 | 0,1944 |
| ROC-AUC | 0,5000 | 0,4937 | 0,4937 |

O GridSearchCV avaliou nove combinações de hiperparâmetros,
utilizando validação cruzada com cinco folds.

A melhor configuração encontrada foi C=1 e
ngram_range=(1,1), equivalente à configuração original.

Não houve ganho de desempenho com a otimização.

### Endpoint de classificação

POST /classify

Requer autenticação JWT.

Exemplo de entrada:

```json
{
  "texto": "I would like to cancel my subscription."
}
```

A API retorna a intenção prevista e a probabilidade
atribuída pelo modelo.

### Executando o agente de atendimento

Com a API em execução, abra outro terminal na pasta
principal do projeto e ative o ambiente virtual.

Configure a variável OPENAI_API_KEY com sua própria
chave da API OpenAI.

```bash
source .venv/bin/activate

read -rs "OPENAI_API_KEY?Cole sua chave OpenAI: "
export OPENAI_API_KEY
echo

python agente/agente_atendimento.py
```

Os comandos acima utilizam o Zsh no macOS.
Em outros sistemas, configure a variável de ambiente
de acordo com o terminal utilizado.

O agente solicita as credenciais da API e executa
uma conversa de três turnos, consultando o endpoint
de classificação em cada etapa.

A utilização da API OpenAI pode gerar custos.

### Segurança

- Autenticação JWT preservada.
- Chaves configuradas por variáveis de ambiente.
- Credenciais privadas não armazenadas no código.
- Endpoint de classificação protegido.
- Ambiente virtual excluído do controle de versão.

### Conclusão

O TP4 demonstrou a integração entre Machine Learning,
FastAPI, autenticação JWT e agentes de inteligência
artificial.

Apesar do desempenho limitado do classificador,
o agente conseguiu interpretar as mensagens e
fornecer respostas coerentes, utilizando as previsões
do modelo como informações auxiliares.

A implementação do RBAC acrescentou uma função administrativa protegida e uma segunda conta comum com recurso próprio, permitindo avaliar BFLA, BOLA e IDOR no pentest cruzado autorizado. O cenário clássico de Algorithm Confusion RS256 → HS256 não se aplica à configuração exclusivamente HS256 da API.


# TP5 - Ferramentas e Controle de Comportamento do Agente

## Tarefa 1 - Implementação de Function Tool

A ferramenta `classificar_intencao` foi adaptada utilizando o
decorador `@function_tool` do OpenAI Agents SDK e um modelo
Pydantic tipado para validação dos dados de entrada.

A ferramenta realiza uma requisição HTTP POST ao endpoint
`/classify` da API FastAPI local, utilizando a biblioteca
`requests` e autenticação JWT.

O modelo Pydantic valida o texto recebido, estabelecendo
um limite entre 1 e 5000 caracteres.

A API retorna a intenção identificada pelo modelo de
Machine Learning e sua respectiva probabilidade.

### Evidência

![Modelo Pydantic](evidencias/tp5/01_function_tool_pydantic1.png)

![Function Tool](evidencias/tp5/01_function_tool_pydantic2.png)

## Tarefa 2 - Tool Use Behavior e Tool Choice

Foram implementadas diferentes configurações do agente para
demonstrar o controle sobre a utilização das ferramentas
e o encerramento do ciclo de execução.

![Configuração dos agentes](evidencias/tp5/02_configuracao_agentes.png)

### Cenário 1 - Comportamento padrão

O agente executou a ferramenta de classificação e utilizou
o resultado retornado pela API para elaborar uma resposta
conversacional ao cliente.

Foram realizados três turnos de atendimento, preservando
o histórico da conversa.

![Comportamento padrão](evidencias/tp5/03_comportamento_padrao.png)

### Cenário 2 - stop_on_first_tool

Foi utilizada a configuração:

`tool_use_behavior="stop_on_first_tool"`

Após executar a ferramenta de classificação, o agente
encerrou automaticamente o ciclo, retornando diretamente
o JSON da API, sem gerar uma nova resposta conversacional.

![Stop on first tool](evidencias/tp5/04_stop_on_first_tool.png)

### Cenário 3 - Tool Choice

Foram comparadas duas configurações utilizando a mesma
mensagem de entrada: "Hello, how are you?".

Com `tool_choice="auto"`, o agente respondeu à saudação
sem utilizar a ferramenta de classificação.

Com `tool_choice="classificar_intencao"`, o agente foi
obrigado a executar a ferramenta antes de elaborar
a resposta final.

![Comparação Tool Choice](evidencias/tp5/05_tool_choice_comparacao.png)

### Comparação dos resultados

| Configuração | Uso da ferramenta | Resposta conversacional |
|---|---|---|
| Padrão | Sim | Sim |
| stop_on_first_tool | Sim | Não |
| Tool choice automático | Não, neste teste | Sim |
| Tool choice forçado | Sim | Sim |

### Conclusão

Os testes demonstraram que o agente consegue utilizar
ferramentas integradas à API FastAPI e que seu comportamento
pode ser controlado pelas configurações tool_use_behavior
e tool_choice.

A autenticação JWT e os mecanismos de segurança existentes
no TP4 foram preservados.

Apesar de algumas classificações apresentarem baixa
probabilidade ou divergência em relação à intenção esperada,
a integração e o controle de execução funcionaram conforme
os requisitos propostos.

