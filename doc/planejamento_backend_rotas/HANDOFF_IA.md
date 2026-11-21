# Handoff atual

- Projeto: backend E-commerce para revendedoras de cosméticos.
- Data: 21/11/2026.
- Sprint/TASK-ID atual: Sprint 0 concluída / revisão de contrato pendente.
- Estado: implementação da fundação concluída; integração com frontend ainda não revisada.
- Última verificação: 19 testes passaram; Ruff, formatação, `uv lock --check` e `git diff --check` passaram; Compose foi validado e a imagem foi construída; API conectou a PostgreSQL e Redis temporários usando credenciais codificadas.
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

## Não concluído

- Nenhum endpoint de negócio foi implementado; eles pertencem às sprints seguintes.
- Não há revisões Alembic nem tabelas de negócio nesta etapa.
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
