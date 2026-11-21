# Sprint 1 - Autenticacao e RBAC Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Implementar cadastro/login, refresh/logout, JWT e RBAC de clientes e administradores.

**Architecture:** Rotas FastAPI chamam casos de uso; casos de uso dependem de portas de segurança e repositórios; SQLAlchemy implementa persistência e o adaptador de segurança encapsula Argon2/JWT.

**Tech Stack:** Python 3.14, FastAPI, Pydantic v2, SQLAlchemy 2.0 async, PostgreSQL, Argon2, PyJWT.

**Spec:** `docs/superpowers/specs/2026-11-21-sprint-1-auth-rbac-design.md`

## Global Constraints

- Python 3.14, FastAPI Pydantic v2 e UUID ponta a ponta.
- Access token de 15 minutos e refresh token persistido por 7 dias.
- JWT HS256 somente; claims `sub`, `principal_type`, `iss`, `aud`, `iat`, `exp`, `jti`.
- Senhas tratadas exclusivamente por Argon2; nunca retornar ou registrar senha/hash/token.
- Google OAuth permanece fora do MVP.
- Todas as respostas protegidas usam o envelope de erro global.

## Review Focus

- `email="  User@Example.COM "`: normalizado para `user@example.com`, sem duplicidade por casing.
- Refresh reutilizado: a família completa é revogada e o resultado é `401`.
- Token manipulado, expirado ou com issuer/audience/tipo incorreto: `401`.
- Cliente em rota administrativa e administrador sem permissão: `403`.
- Senha incorreta ou usuário inexistente: login uniforme `401`.

---

### Task 1: Configuração, segurança e entidades

**Files:**
- Modify: `pyproject.toml`
- Modify: `app/config.py`
- Modify: `app/infra/security.py`
- Modify: `app/domain/entities/client.py`
- Modify: `app/domain/entities/administrator.py`
- Test: `tests/unit/infra/test_security.py`
- Test: `tests/unit/domain/test_auth_entities.py`

- [ ] **Step 1:** Add failing tests for Argon2 positive/negative verification and non-deterministic hashes.
- [ ] **Step 2:** Run `uv run pytest tests/unit/infra/test_security.py -q`; expect failure because `SecurityAdapter` is missing.
- [ ] **Step 3:** Add `argon2-cffi` and `PyJWT` to project dependencies with `uv add "argon2-cffi>=25,<26" "PyJWT>=2.10,<3"`.
- [ ] **Step 4:** Implement `PasswordHasher` and JWT issuer/validator in `app/infra/security.py`.
- [ ] **Step 5:** Add auth settings `jwt_secret`, `jwt_issuer`, `jwt_audience`, `access_token_minutes=15`, `refresh_token_days=7`; reject a missing/short JWT secret outside tests.
- [ ] **Step 6:** Add failing entity tests and implement separate `Client` and `Administrator` dataclasses with normalized email and active state.
- [ ] **Step 7:** Run `uv run pytest tests/unit/infra/test_security.py tests/unit/domain/test_auth_entities.py -q`; expect all passing.

### Task 2: Persistência de identidade e refresh

**Files:**
- Create: `app/infra/database/auth_models.py`
- Create: `app/infra/database/auth_repositories.py`
- Create: `app/infra/database/auth_mappers.py`
- Modify: `app/domain/repositories.py`
- Create: `migrations/versions/<revision>_create_auth_tables.py`
- Test: `tests/unit/application/test_auth.py`
- Test: `tests/integration/postgres/test_auth_repositories.py`

- [ ] **Step 1:** Add failing use-case tests for duplicate/casing, invalid credentials, inactive administrator and refresh family revocation.
- [ ] **Step 2:** Run `uv run pytest tests/unit/application/test_auth.py -q`; expect failures for missing use cases.
- [ ] **Step 3:** Create SQLAlchemy models for `clients`, `administrators` and `refresh_tokens`, with unique normalized emails per identity table.
- [ ] **Step 4:** Implement repository protocols and SQLAlchemy repositories/mappers.
- [ ] **Step 5:** Implement `RegisterClient`, `AuthenticateClient`, `AuthenticateAdministrator`, `RefreshSession`, `LogoutSession`.
- [ ] **Step 6:** Create and verify Alembic migration on a clean PostgreSQL database.
- [ ] **Step 7:** Run focused unit and repository integration tests; expect passing.

### Task 3: Schemas, rotas e dependências

**Files:**
- Create: `app/api/schemas/auth.py`
- Modify: `app/api/routes/auth.py`
- Modify: `app/api/dependencies.py`
- Modify: `app/main.py`
- Test: `tests/integration/api/test_auth_routes.py`

- [ ] **Step 1:** Add failing API tests for registration, duplicate email, login success/failure, refresh/rotation, logout and principal mismatch.
- [ ] **Step 2:** Run `uv run pytest tests/integration/api/test_auth_routes.py -q`; expect failures for missing routes/dependencies.
- [ ] **Step 3:** Implement `POST /auth/clients`, `POST /auth/clients/session`, `POST /auth/admin/session`, `POST /auth/refresh`, `POST /auth/logout`, `GET /auth/me`.
- [ ] **Step 4:** Implement bearer dependencies `get_current_client`, `get_current_administrator` and `require_permission(permission)`.
- [ ] **Step 5:** Map duplicate identity to `409`, invalid credentials/token to `401`, and missing permission to `403`.
- [ ] **Step 6:** Run focused API tests and verify OpenAPI contains every auth route and response model.

### Task 4: Administração inicial, rastreabilidade e gates

**Files:**
- Create: `migrations/versions/<seed_revision>_seed_initial_administrator.py` or script under `app/`
- Modify: `doc/planejamento_backend_rotas/PROGRESSO.md`
- Modify: `doc/planejamento_backend_rotas/HANDOFF_IA.md`
- Modify: `doc/planejamento_backend_rotas/14_RASTREABILIDADE.md`
- Test: `tests/unit/application/test_auth.py`
- Test: `tests/integration/api/test_auth_routes.py`

- [ ] **Step 1:** Add tests proving a public route cannot create an administrator and the initial administrator can authenticate.
- [ ] **Step 2:** Implement a seed/configuration process without public creation.
- [ ] **Step 3:** Update the auth route OpenAPI, progress, handoff and traceability with real commands/results.
- [ ] **Step 4:** Run `uv run pytest tests/unit tests/integration/api/test_auth_routes.py -q`.
- [ ] **Step 5:** Run `uv run ruff check .`, `uv run ruff format --check .`, `uv lock --check`, migration upgrade/downgrade and `git diff --check`.
