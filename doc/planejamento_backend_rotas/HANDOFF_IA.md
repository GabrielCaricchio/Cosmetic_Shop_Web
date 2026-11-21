# Handoff atual

- Projeto: backend E-commerce para revendedoras de cosméticos.
- Data: 21/11/2026.
- Sprint/TASK-ID: Sprint 0 / `TASK-S0-01`.
- Estado: PLANEJAMENTO ENTREGUE; implementação não iniciada.
- Último checkpoint: criação deste pacote de planejamento.
- Última verificação de código: não executada; o código-fonte backend não foi anexado.
- Último commit: nenhum conhecido.

## Contexto mínimo

- Python 3.14 + FastAPI, PostgreSQL/SQLAlchemy 2.0, Redis.
- Monólito modular com Clean Architecture.
- Routers finos; lógica nos casos de uso; domínio independente; infra implementa contratos.
- MVP: auth/RBAC, catálogo/pg_trgm, carrinho visitante/cliente, checkout/estoque, Pix/webhook, pedidos e admin.

## Alterações confirmadas

- Criado pacote de planos e catálogos; nenhum código da aplicação foi alterado.

## Não concluído

- Aprovar contrato HTTP e as decisões P0.
- Implementar Sprint 0 e seguintes.

## Bloqueios

- Consulte os IDs em `02_DECISOES_PENDENTES.md`; principais: DEC-001/002/003/006/014/015/020/021/023/024/025/026/027.

## Próximo passo único

Resolver `TASK-S0-01`: validar prefixo/versionamento e congelar o contrato P0 com o frontend/produto. Atualizar as decisões aprovadas antes de iniciar endpoints dependentes.

## Arquivos que a próxima IA deve ler

- `00_LEIA_PRIMEIRO.md`
- `PROGRESSO.md`
- `02_DECISOES_PENDENTES.md`
- `03_CATALOGO_DE_ROTAS.md`
- `05_PLANO_SPRINT_0_FUNDACAO_API.md`
