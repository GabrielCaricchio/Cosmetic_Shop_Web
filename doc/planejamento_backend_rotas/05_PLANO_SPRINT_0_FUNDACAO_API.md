# Sprint 0 — Fundação da API e contrato HTTP

> **Para agentes de implementação:** use execução orientada a tarefas pequenas; marque cada checkbox após executar teste e registrar evidência. Não implementar itens bloqueados em `02_DECISOES_PENDENTES.md`.

**Goal:** estabelecer uma API FastAPI inicial, testável, com contrato HTTP, dependências montadas e verificações operacionais.  
**Architecture:** monólito modular; routers finos; composição de dependências no limite da aplicação.  
**Tech Stack:** Python 3.14, FastAPI, Pydantic v2, SQLAlchemy 2.0, PostgreSQL, Redis.  
**Spec:** `01_VISAO_GERAL_E_ARQUITETURA.md`; `03_CATALOGO_DE_ROTAS.md`.

## Restrições globais

- Python `3.14.x`; registrar patch exato.
- Rota não executa SQL nem regra de negócio.
- Não usar Pydantic v1.
- Configurações/secrets externos; nunca hardcode.
- Banco primário e réplica são funções distintas; não simular réplica como primária sem registrar isso no ambiente local.
- Health check não expõe dados internos.

## Review Focus

1. Inicialização incompleta por dependência ausente: teste de import/startup.
2. Router não incluído na aplicação: teste de OpenAPI e rota.
3. Dependência de sessão vazando conexão: teste com exceção e verificação de fechamento.
4. Erro de validação inconsistente: teste do envelope 422.
5. Configuração inválida expondo segredo: teste de falha de startup sem valor secreto em logs.

---

### TASK-S0-01 — Resolver contrato mínimo da API

**Arquivos:** modificar `02_DECISOES_PENDENTES.md`, `03_CATALOGO_DE_ROTAS.md`; criar/atualizar `docs/api/openapi.yaml` somente depois da aprovação.

**Consome:** RF-01 a RF-09, arquitetura e matriz de rotas.  
**Produz:** prefixo aprovado, métodos, autenticação, payload e status para endpoints P0.

- [ ] Registrar decisão DEC-001 e confirmar `/api/v1` ou prefixo alternativo.
- [ ] Resolver DEC-002/003/006/014/015/020/021/023/024/025/027 em nível suficiente para os contratos das sprints correspondentes; se não houver resposta, marcar como bloqueio.
- [ ] Fazer revisão de contrato com responsável do React; confirmar nomes de campos e respostas.
- [ ] Gerar OpenAPI inicial a partir do FastAPI ou documento YAML aprovado; não manter duas fontes divergentes.
- [ ] Conferir que exemplos do documento e OpenAPI usam o mesmo path e status.

**Aceite:** nenhuma rota P0 possui método/path/body/auth indefinido sem marcação explícita de bloqueio.

### TASK-S0-02 — Inicializar aplicação e registrar routers

**Arquivos:** `app/main.py`, `app/api/routes/__init__.py`, `app/core/config.py`; testes em `tests/integration/api/test_app_startup.py`.

- [ ] Criar `FastAPI` com título/versão e docs desativáveis por ambiente conforme política de implantação.
- [ ] Implementar lifespan para inicialização/encerramento de recursos compartilhados.
- [ ] Registrar routers com prefixo acordado e tags por módulo.
- [ ] Incluir rotas de health apenas quando seus critérios forem definidos.
- [ ] Confirmar que importar `app.main` não abre conexão externa inesperadamente.
- [ ] Executar `pytest tests/integration/api/test_app_startup.py -q`.

**Aceite:** aplicação inicia localmente e OpenAPI mostra os routers esperados.

### TASK-S0-03 — Definir dependências e composição

**Arquivos:** `app/api/dependencies.py`, `app/infra/database/connection.py`, `app/infra/redis.py`; testes de dependência.

- [ ] Criar tipos/aliases de dependências sem colocar regra comercial.
- [ ] Criar `DeclarativeBase` SQLAlchemy 2.0 e configuração Alembic; migrations devem executar contra a primária.
- [ ] Criar sessão primária e sessão de leitura separadas, com factories e pools configuráveis.
- [ ] Definir Unit of Work/transaction boundary para que commit/rollback não fique na rota.
- [ ] Criar cliente Redis no lifespan e fechar conexões no encerramento.
- [ ] Criar dependência com ciclo de vida correto (`yield`/context manager) para cada recurso usado por request.
- [ ] Criar factories de casos de uso; router recebe o caso de uso por `Depends`.
- [ ] Não implementar ainda dependências de autenticação sem os contratos de claims/identidade aprovados.
- [ ] Testar upgrade/downgrade de migration em banco limpo, criação/fechamento de sessão, rollback e erro de conexão.
- [ ] Testar que escrita e read-after-write usam a primária; leitura não crítica pode usar réplica somente após política aprovada.
- [ ] Testar que indisponibilidade da réplica aciona apenas o fallback aprovado e gera métrica/log.

**Aceite:** rotas não importam classes de repositório/adaptador concreto; migrations, sessions e ciclo de vida Redis estão reproduzíveis.

### TASK-S0-04 — Padronizar erros e correlação

**Arquivos:** `app/main.py`, novo módulo em `app/core/` se o projeto justificar, schemas de erro e testes.

- [ ] Definir classes de exceção de domínio/aplicação já previstas em `domain/exceptions.py`.
- [ ] Mapear `ProductNotFound`, `InsufficientStock`, `InvalidCart`, `InvalidStateTransition`, `PermissionDenied` e conflitos para códigos HTTP aprovados.
- [ ] Implementar handlers globais de validação, domínio e erro inesperado.
- [ ] Gerar/propagar `request_id` e incluí-lo em log/resposta de erro.
- [ ] Não expor traceback, DSN, segredo, token, payload bruto de pagamento ou dados pessoais.
- [ ] Testar 401/403/404/409/422/500/503 de acordo com o catálogo.

**Aceite:** mesmo formato de erro para todas as rotas e nenhum detalhe interno no response.

### TASK-S0-05 — Health e documentação OpenAPI

**Arquivos:** `app/api/routes/health.py` (proposta), `app/main.py`, testes `test_health_routes.py` e contract.

- [ ] Implementar `/health/live` como teste do processo sem depender de consultas caras.
- [ ] Implementar `/health/ready` para dependências críticas, com timeout curto e resposta `503` quando indisponível.
- [ ] Não retornar URL, nome de host, credenciais, versão de segredo ou query interna.
- [ ] Adicionar exemplos/status/responses às rotas existentes.
- [ ] Testar extração de `app.openapi()` contra contrato esperado.

**Aceite:** liveness e readiness são distintos; contrato OpenAPI não contém schema ORM.

### TASK-S0-06 — Gates de Sprint 0

- [ ] `ruff check .` sem erros.
- [ ] `ruff format --check .` sem diferenças.
- [ ] `pytest -q` dos testes existentes passa.
- [ ] Integração com PostgreSQL/Redis executa com configuração local segura.
- [ ] Docker/local têm caminho de inicialização reproduzível.
- [ ] Contrato HTTP versionado aprovado pelo frontend.
- [ ] Atualizar `PROGRESSO.md` e `HANDOFF_IA.md`.

**Entrega esperada:** ambiente de API funcionando e contrato inicial disponível para o React, conforme Sprint 0 do planejamento de sprints.
