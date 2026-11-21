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

- [x] Registrar decisão DEC-001 e aprovar `/api/v1`.
- [x] Resolver DEC-002/003/006/014/015/020/021/023/024/025/027 em nível suficiente para a fundação; pendências de detalhe estão registradas por sprint.
- [ ] Fazer revisão de contrato com responsável do React; ainda não executada.
- [x] Gerar OpenAPI a partir do FastAPI, mantendo uma única fonte.
- [x] Conferir os paths/status das rotas implementadas de health com os documentos.

**Aceite:** nenhuma rota P0 possui método/path/body/auth indefinido sem marcação explícita de bloqueio.

### TASK-S0-02 — Inicializar aplicação e registrar routers

**Arquivos:** `app/main.py`, `app/api/routes/__init__.py`, `app/core/config.py`; testes em `tests/integration/api/test_app_startup.py`.

- [x] Criar `FastAPI` com título/versão e docs desativáveis por ambiente.
- [x] Implementar lifespan para inicialização/encerramento de recursos compartilhados.
- [x] Registrar routers com prefixo acordado e tags por módulo.
- [x] Incluir liveness/readiness com critérios seguros.
- [x] Confirmar que importar `app.main` não abre conexão externa inesperadamente.
- [x] Executar os testes de startup/health/OpenAPI.

**Aceite:** aplicação inicia localmente e OpenAPI mostra os routers esperados.

### TASK-S0-03 — Definir dependências e composição

**Arquivos:** `app/api/dependencies.py`, `app/infra/database/connection.py`, `app/infra/redis.py`; testes de dependência.

- [x] Criar tipos/aliases de dependências sem colocar regra comercial.
- [x] Criar `DeclarativeBase` SQLAlchemy 2.0 e configuração Alembic.
- [x] Criar sessão primária e sessão de leitura separadas; fallback local para primária é registrado em log.
- [x] Definir Unit of Work/transaction boundary para que commit/rollback não fique na rota.
- [x] Criar cliente Redis no lifespan e fechar conexões no encerramento.
- [x] Criar dependências com ciclo de vida correto (`yield`/context manager).
- [ ] Criar factories de casos de uso quando houver casos de uso concretos; nenhum caso de uso pertence à Sprint 0 atual.
- [x] Não implementar dependências de autenticação antes dos contratos de identidade.
- [x] Testar Alembic upgrade/downgrade em PostgreSQL limpo e fechamento/rollback de sessões; ainda não há revisões de negócio.
- [x] Testar engines/factories separados e fallback explícito para a primária.
- [ ] Definir fallback/observabilidade de réplica depois da política operacional DEC-031.

**Aceite:** rotas não importam classes de repositório/adaptador concreto; migrations, sessions e ciclo de vida Redis estão reproduzíveis.

### TASK-S0-04 — Padronizar erros e correlação

**Arquivos:** `app/main.py`, novo módulo em `app/core/` se o projeto justificar, schemas de erro e testes.

- [x] Definir classes de exceção de domínio/aplicação previstas em `domain/exceptions.py`.
- [x] Mapear erros de domínio para códigos HTTP.
- [x] Implementar handlers globais de validação, HTTP, domínio e erro inesperado.
- [x] Gerar `request_id` e incluí-lo no header/resposta de erro e no log seguro.
- [x] Não expor traceback, DSN, segredo, token, payload bruto de pagamento ou dados pessoais.
- [x] Testar 401/403/404/409/422/500/503.

**Aceite:** mesmo formato de erro para todas as rotas e nenhum detalhe interno no response.

### TASK-S0-05 — Health e documentação OpenAPI

**Arquivos:** `app/api/routes/health.py` (proposta), `app/main.py`, testes `test_health_routes.py` e contract.

- [x] Implementar `/health/live` sem depender de consultas externas.
- [x] Implementar `/health/ready` com timeout e `503` quando serviço estiver ausente/indisponível.
- [x] Não retornar URL, nome de host, credenciais, versão de segredo ou query interna.
- [x] Documentar responses e status das rotas health.
- [x] Testar extração de `app.openapi()` contra o contrato da Sprint 0.

**Aceite:** liveness e readiness são distintos; contrato OpenAPI não contém schema ORM.

### TASK-S0-06 — Gates de Sprint 0

- [x] `ruff check .` sem erros.
- [x] `ruff format --check .` sem diferenças.
- [x] `pytest -q` passa.
- [x] Integração temporária com PostgreSQL/Redis executada em rede Docker isolada.
- [x] Docker/local têm caminho de inicialização reproduzível; imagem construída.
- [ ] Contrato HTTP versionado revisado com o frontend.
- [x] Atualizar `PROGRESSO.md` e `HANDOFF_IA.md`.

**Entrega esperada:** ambiente de API funcionando e contrato inicial disponível para o React, conforme Sprint 0 do planejamento de sprints.
