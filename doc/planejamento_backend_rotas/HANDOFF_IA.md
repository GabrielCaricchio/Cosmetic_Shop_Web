# Handoff atual

- Projeto: backend E-commerce para revendedoras de cosméticos.
- Data: 21/11/2026.
- Sprint/TASK-ID atual: Sprint 1 implementada.
- Estado: autenticação, refresh rotativo, logout, JWT, RBAC, seed inicial e migration de identidade implementados.
- Última verificação: 33 testes passaram; Ruff, formatação, `uv lock --check`, `git diff --check`, Alembic upgrade/downgrade passaram.
- Último commit: nenhum criado.

## Contexto mínimo

- Python 3.14.8, FastAPI, Pydantic 2, SQLAlchemy 2.0, PostgreSQL, Redis e Alembic.
- API versionada em `/api/v1`; somente health está funcional nesta Sprint 0.
- Refresh token rotativo; Google fora do MVP; UUID; Mercado Pago; checkout e pagamento separados.
- Administrador inicial por seed seguro; cadastro posterior só por administrador autorizado.
- Total do MVP soma apenas os itens; sem frete, impostos ou descontos.
- Decisões aprovadas e pendências por sprint estão em `02_DECISOES_PENDENTES.md`.

## Alterações confirmadas

- Configuração e dependências travadas em `pyproject.toml`/`uv.lock`.
- Aplicação FastAPI, composição dos routers, lifespan e dependências de PostgreSQL/Redis.
- Unit of Work SQLAlchemy, base ORM e ambiente assíncrono Alembic.
- Unit of Work recebe uma factory de repositórios vinculada à sessão ativa da transação.
- Health liveness/readiness, envelope de erro sanitizado e `request_id`.
- Dockerfile/Compose local, testes de API/configuração/transação e instruções no README.
- Catálogo e registro de decisões atualizados.
- Sprint 1: Argon2, JWT HS256, tabelas `clients`/`administrators`/`refresh_tokens`, dependências de principal/permissão e endpoints `/auth/*`.
- Regra persistente criada em `.github/copilot-instructions.md`: toda alteração deve atualizar documentação diretamente afetada.

## Não concluído

- Validar upgrade/downgrade da migration `20261121_01_create_auth_tables` em PostgreSQL limpo.
- Conectar um ambiente real aos serviços SQLAlchemy e validar refresh/seed de ponta a ponta.
- Revisão do OpenAPI com o frontend ainda não executada.
- Factories de casos de uso serão conectadas junto com casos de uso reais.

## Próximo passo único

Revisar `/openapi.json` e os paths `/api/v1` com o frontend; depois iniciar `TASK-AUTH-01` conforme `06_PLANO_SPRINT_1_AUTENTICACAO_RBAC.md`.

## Arquivos para a próxima etapa

- `00_LEIA_PRIMEIRO.md`
- `PROGRESSO.md`
- `HANDOFF_IA.md`
- `02_DECISOES_PENDENTES.md`
- `06_PLANO_SPRINT_1_AUTENTICACAO_RBAC.md`
- `13_TESTES_E_GATES.md`
