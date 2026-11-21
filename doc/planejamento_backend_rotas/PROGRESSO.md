# Progresso da implementação

**Estado do projeto:** Sprint 0 concluída; implementação da Sprint 1 em validação final.
**Última atualização:** 21/11/2026  
**Sprint atual:** Sprint 1 — Autenticação/RBAC
**Próximo passo:** validar migrations em PostgreSQL limpo e fechar o gate externo da Sprint 1.

## Estado das sprints

| Sprint | Estado | Evidência |
|---|---|---|
| 0 — Fundação | IMPLEMENTADA; gate externo pendente | Testes, lint, Docker build e integração local registrados no checkpoint. |
| 1 — Autenticação | IMPLEMENTADA | Rotas, entidades, segurança, repositórios, migration e revisão pós-implementação concluídos. |
| 2 — Catálogo | NÃO_INICIADA | Campos e busca ainda requerem detalhamento. |
| 3 — Carrinho | NÃO_INICIADA | Política de colisão de quantidades pendente. |
| 4 — Checkout/estoque | NÃO_INICIADA | DEC-019 a DEC-024 aprovadas; implementação não iniciada. |
| 5 — Pix | NÃO_INICIADA | Mercado Pago escolhido; integração não iniciada. |
| 6 — Administração | NÃO_INICIADA | Provisionamento inicial aprovado; rotas ainda não implementadas. |
| 7 — Qualidade | NÃO_INICIADA | Plano disponível. |
| 8 — Refinamentos | NÃO_INICIADA | Não iniciado. |
| 9 — Pós-MVP | NÃO_APLICÁVEL | Fora do escopo inicial. |

## Escopo concluído na Sprint 0

- Configuração por ambiente, `uv.lock`, aplicação FastAPI e prefixo `/api/v1`.
- Routers existentes registrados; somente liveness/readiness estão implementados.
- Lifespan para PostgreSQL/SQLAlchemy assíncrono e Redis; leitura e escrita têm factories distintas.
- Sem `DATABASE_READ_URL`, leitura usa a primária com log explícito; não há fallback silencioso de réplica.
- Unit of Work, configuração Alembic, envelope de erro e correlação por `request_id`.
- Dockerfile, Compose local e instruções de execução.
- Decisões fornecidas registradas em `02_DECISOES_PENDENTES.md` e no catálogo.

## Checkpoint — 21/11/2026

- Implementação da Sprint 1 adicionada em arquivos de domínio, aplicação, infraestrutura, API, migrations e testes.
- Verificação atual: `33 passed`; Ruff lint/format, `uv lock --check` e `git diff --check` passaram.
- Migration `20261121_01_create_auth_tables` validada com upgrade/downgrade em PostgreSQL temporário PostgreSQL 17.
- Revisão pós-implementação corrigiu reutilização de refresh, permissões administrativas pós-refresh, validação de e-mail e exigência de segredo JWT explícito em produção.

- **TASK-ID:** TASK-S0-01 a TASK-S0-06
- **Estado:** IMPLEMENTAÇÃO CONCLUÍDA; revisão do contrato React pendente.
- **Patch Python:** 3.14.8 no ambiente local.
- **Arquivos alterados/criados:** `app/config.py`, `app/main.py`, `app/api/`, `app/application/unit_of_work.py`, `app/domain/exceptions.py`, `app/infra/`, `migrations/`, `pyproject.toml`, `uv.lock`, `docker-compose.yml`, `app/dockerfile`, `README.md`, testes e documentos de progresso/decisão.
- **Testes:** 17 casos de API/configuração e 2 casos de Unit of Work.
- **Verificações executadas:**
  - `uv run pytest -q` — 19 passaram.
  - `uv run ruff check .` — passou.
  - `uv run ruff format --check .` — passou (52 arquivos).
  - `uv lock --check` — passou (40 pacotes resolvidos).
  - `git diff --check` — passou.
  - Alembic `upgrade head` e `downgrade base` em PostgreSQL limpo — passaram; ainda não há revisões/schema de negócio.
  - Imagem Docker construída; `docker compose config --quiet` passou com senha contendo caracteres reservados e `DATABASE_URL` codificada.
  - API em container conectou a PostgreSQL e Redis temporários usando a URL codificada; `/api/v1/health/ready` retornou `{"status":"ok"}`. Containers e rede de teste foram removidos.
- **Ajustes pós-revisão:** repositórios do Unit of Work usam a mesma `AsyncSession`; Compose recebe `DATABASE_URL` separadamente para suportar credenciais codificadas.
- **Falhas conhecidas:** nenhuma falha nos comandos executados.
- **Pendências:** revisão do contrato com React; factories de casos de uso serão conectadas ao surgirem casos de uso nas próximas sprints; definir DEC-009/012/013/015-018 e demais itens listados no registro.
- **Commit:** nenhum criado.
