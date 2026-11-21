# Análise e parecer — Sprints 0 e 1

**Data da análise:** 21/11/2026
**Escopo:** verificação dos documentos do projeto e do estado atual do código para as Sprints 0 (Fundação) e 1 (Autenticação/RBAC).
**Tipo de atividade:** análise somente leitura; nenhuma alteração de implementação foi feita.

## Parecer executivo

**Não há evidência suficiente para considerar as Sprints 0 e 1 integralmente concluídas.**

A fundação do backend está majoritariamente implementada, e o núcleo de autenticação funciona nos testes disponíveis. Permanecem, porém, gates documentados sem conclusão: integração com o frontend na Sprint 0 e validação de RBAC em rotas administrativas reais na Sprint 1. Também foram identificadas divergências de arquitetura, testes de persistência não reproduzíveis na suíte atual e uma inconsistência documental sobre Google OAuth.

Em resumo:

- **Sprint 0:** backend essencial implementado; integração/validação externa com o frontend pendente.
- **Sprint 1:** cadastro, login, Argon2, JWT e rotação de refresh implementados; gate de autorização administrativa não comprovado em endpoints reais.

## Fontes consideradas

- [EngenhariaDeRequisitosEcommerce.pdf](doc/EngenhariaDeRequisitosEcommerce.pdf), especialmente RF-01/RF-02, RNF-02/RNF-03 e critérios de aceite das Sprints 0 e 1.
- [documentacao_arquitetura_ecommerce.pdf](doc/documentacao_arquitetura_ecommerce.pdf) e diagramas [arquitetura.jpeg](doc/arquitetura.jpeg) e [representacao_arquitetural.jpeg](doc/representacao_arquitetural.jpeg).
- [planejamento_sprints_ecommerce.pdf](doc/planejamento_sprints_ecommerce.pdf).
- Planos, catálogo de rotas, gates e registro de progresso em [doc/planejamento_backend_rotas/](doc/planejamento_backend_rotas/), com foco em `05_PLANO_SPRINT_0_FUNDACAO_API.md`, `06_PLANO_SPRINT_1_AUTENTICACAO_RBAC.md`, `13_TESTES_E_GATES.md`, `02_DECISOES_PENDENTES.md` e `PROGRESSO.md`.
- Código da aplicação, infraestrutura, frontend e testes presentes no repositório.

## Verificações executadas nesta análise

| Verificação | Resultado |
|---|---|
| `uv run pytest -q` | 33 testes passaram |
| `uv run ruff check .` | Passou |
| `uv run ruff format --check .` | Passou; 64 arquivos já formatados |
| `uv lock --check` | Passou |
| `uv run python --version` | Python 3.14.8 |
| Importação de `app.main` | Passou |
| `docker compose config --quiet` | Passou |

**Limite da verificação:** nesta análise, não foram iniciados containers nem executados novamente testes contra PostgreSQL/Redis reais. O arquivo `PROGRESSO.md` registra validações anteriores de migration em PostgreSQL temporário e execução da API com PostgreSQL/Redis em Docker; esses resultados são evidências históricas documentadas, não foram reproduzidos pelos comandos acima. A suíte atual não contém testes de repositório de autenticação contra PostgreSQL.

## Sprint 0 — Fundação da API

### Evidências favoráveis

- Existe aplicação FastAPI com prefixo `/api/v1`, routers registrados, configuração por ambiente e opção de desabilitar a documentação OpenAPI.
- O lifespan cria e encerra engines do SQLAlchemy e cliente Redis quando configurados.
- As sessões de leitura e escrita têm factories separadas. Sem `DATABASE_READ_URL`, a leitura usa a primária com registro explícito em log.
- Existem endpoints distintos de liveness e readiness; readiness verifica banco e Redis, aplica timeout e não retorna detalhes internos.
- Há tratamento global de erros e correlação por `request_id`.
- O Compose está configurado e sua configuração foi validada nesta análise.

### Pendências

1. **Integração com o frontend não está demonstrada.** O plano da Sprint 0 mantém pendente a revisão do contrato HTTP com o frontend. O progresso também registra que a revisão do contrato React está pendente. O [App.jsx](front/src/App.jsx) ainda apresenta a tela inicial padrão do Vite e não contém chamadas à API.
2. **O gate de integração frontend/backend não foi fechado.** O planejamento da Sprint 0 prevê ambientes executando e frontend comunicando-se com backend; não há evidência atual dessa comunicação.
3. **A réplica não está demonstrada no Compose local.** O Compose configura um PostgreSQL; o uso da primária para leitura quando a URL de leitura não existe está documentado e é explícito, mas não comprova a operação de uma réplica real.

**Parecer da Sprint 0:** fundação do backend majoritariamente implementada e validada por testes locais; sprint não deve ser declarada plenamente concluída enquanto o gate externo/contrato com o frontend permanecer aberto.

## Sprint 1 — Autenticação, identidade e RBAC

### Evidências favoráveis

- Há tabelas distintas para clientes, administradores e refresh tokens, além de migration correspondente.
- O cadastro normaliza e-mail e impede duplicidade; login de cliente e administrador é implementado.
- Senhas são tratadas com Argon2; JWT valida assinatura com HS256 explícito, issuer, audience, expiração e tipo de principal.
- Tokens de cliente e administrador usam audiences/tipos distintos.
- Refresh tokens são armazenados como hashes, têm rotação e revogação por família.
- Há dependências para cliente, administrador e permissão; a checagem de permissão nega por padrão.
- Os testes cobrem cadastro, duplicidade, login, formato de token, refresh/logout, rejeição de tokens inválidos e a função de autorização.

### Pendências e limitações

1. **Não há rotas administrativas reais implementadas.** [app/api/routes/admin.py](app/api/routes/admin.py) contém apenas um `APIRouter` vazio. Portanto, não há endpoint real do produto no qual comprovar cliente negado, administrador sem permissão negado e administrador autorizado permitido.
2. **O teste de RBAC usa uma rota artificial.** O teste cria um endpoint temporário protegido por `require_permission`; isso verifica o helper, mas não comprova a proteção de uma rota administrativa da aplicação.
3. **O próprio plano mantém gates de RBAC desmarcados.** Permanecem pendentes a proteção de rotas administrativas existentes e os testes da matriz de permissões por endpoint.
4. **A integração de autenticação com persistência real não faz parte da suíte atual.** Os testes de API usam repositórios em memória. O progresso registra uma validação anterior da migration em PostgreSQL, mas essa validação não é repetida pelos testes atualmente executados.
5. **A aplicação viola a direção de dependências descrita na arquitetura.** `app/application/auth.py` importa `SecurityAdapter` diretamente de `app.infra.security`. Além disso, `app/api/routes/auth.py` importa e captura `IntegrityError` do SQLAlchemy, expondo detalhe de infraestrutura na camada HTTP.
6. **Rate limiting não está implementado.** O catálogo de rotas descreve cadastro e logins como públicos com rate limit; DEC-033, sobre limites por requisição, ainda consta como pendente.

**Parecer da Sprint 1:** os fluxos básicos de identidade e autenticação estão implementados e os testes disponíveis passam. Ainda assim, o gate de RBAC não pode ser considerado concluído sem rotas administrativas reais e sua validação; persistência e concorrência também não estão cobertas pela suíte atual.

## Divergência entre requisitos e decisões

O critério de aceite do RF-01 no documento de requisitos menciona cadastro/login com conta Google. Em contrapartida, a decisão aprovada DEC-002 exclui Google OAuth do MVP, e o plano da Sprint 1 confirma essa exclusão.

A implementação está alinhada com a decisão aprovada, mas não com a redação original do RF-01. Recomenda-se manter essa divergência explicitamente registrada e reconciliar o requisito de origem para evitar que a ausência de OAuth seja interpretada como conclusão integral do RF-01.

## Conclusão e próximos fechamentos

O status do arquivo [PROGRESSO.md](doc/planejamento_backend_rotas/PROGRESSO.md) declara a Sprint 0 concluída e a Sprint 1 implementada/em validação. A evidência de código, gates e testes justifica um parecer mais restrito: **backend da Sprint 0 majoritariamente pronto e autenticação básica da Sprint 1 implementada, mas ambas ainda têm critérios de integração/validação pendentes.**

Para fechar o parecer das duas sprints:

1. Validar o contrato da API com o frontend e demonstrar uma comunicação real entre ambos.
2. Implementar ou definir as rotas administrativas do escopo atual e testar a matriz RBAC nessas rotas.
3. Resolver DEC-033 e aplicar rate limiting antes de expor os endpoints públicos de autenticação.
4. Corrigir as dependências invertidas entre `application`, `infra` e `api`.
5. Adicionar testes reproduzíveis de persistência/migration em PostgreSQL e ampliar os testes de concorrência da rotação de refresh.
6. Reconciliar a exigência de Google OAuth no RF-01 com a decisão de escopo do MVP.
