# Estratégia de testes e gates de qualidade

## Auditoria da suíte — 21/11/2026

- Os testes de autenticação cobrem cadastro/duplicidade, login correto/incorreto,
  normalização de e-mail, schema inválido, claims/tipo/audience, refresh rotativo,
  reutilização com revogação da família, logout, admin inativo e RBAC por permissão.
- Foram corrigidos testes enganosos: o teste de `/auth/me` deixou de representar
  autorização administrativa; RBAC passou a usar uma rota protegida real.
- O teste de JWT passou a criar token expirado, além de manipulação, issuer e audience.
- Ausências restantes: testes PostgreSQL reais de repositório/concorrência,
  IDOR em endpoints ainda não existentes e webhook/carrinho pertencem às próximas sprints.

## 1. Pirâmide de testes

| Nível | O que testar | Dependências | Quando executar |
|---|---|---|---|
| Unitário | Entidades, invariantes, casos de uso, estado, idempotência e compensação | Fakes/mocks de ports | Em cada tarefa/commit |
| Integração | Repositórios, migration, Redis TTL/Lua, sessões, adapters | PostgreSQL/Redis isolados | Ao alterar infra/contrato |
| API/contrato | Schemas, status, auth, RBAC, OpenAPI, envelope de erros | App FastAPI em teste | Em cada rota |
| E2E | Compra completa e fluxos administrativos | Stack integrada + gateway fake/sandbox | Por sprint e pré-release |
| Performance | Carga concorrente, latência, throughput, saturação | Ambiente representativo | Sprint 7 e após mudança relevante |
| Segurança | IDOR, RBAC, rate limit, secrets/logs, validação | Testes API + revisão | Desde Sprint 0 e pré-release |

## 2. Organização sugerida

```text
tests/
├── unit/domain/
├── unit/application/
├── integration/api/
├── integration/postgres/
├── integration/redis/
├── integration/payment_gateway/
├── contract/openapi/
├── e2e/
└── performance/
```

## 3. Comandos base

Ajustar ao gerenciador de dependências escolhido na Sprint 0. Os comandos precisam existir em CI e no README do repositório.

```bash
ruff check .
ruff format --check .
pytest -q
pytest tests/unit -q
pytest tests/integration -q
pytest tests/contract -q
pytest tests/e2e -q
```

Adicionar o comando do type checker e do verificador de migrations que a equipe adotar. Não afirmar que uma etapa passou se o comando não foi executado no ambiente atual.

## 4. Matriz mínima por módulo

| Módulo | Caminho feliz | Negativo/segurança | Concorrência/falha |
|---|---|---|---|
| Auth | cadastro/login válido | senha inválida, e-mail duplicado, token falso/expirado, token admin em rota cliente e vice-versa | tentativas simultâneas de cadastro do mesmo e-mail; rate limit |
| Products | lista, detalhe, busca e paginação | ID inválido, inexistente, produto não publicado, page_size extremo | busca com carga; primária/réplica |
| Cart | visitante, cliente, CRUD e merge | token visitante inválido, quantidade inválida, produto inativo | dois updates; Redis timeout/flush; merge repetido |
| Checkout | checkout carrinho/direto | sem login, carrinho vazio, preço adulterado, produto indisponível | última unidade, retry com idempotency key, falha entre Redis/PostgreSQL |
| Orders | dono consulta seu pedido | outro cliente/ID inexistente, admin sem permissão | status altera entre leitura; leitura pós-escrita precisa primária |
| Payments | cria Pix, consulta, webhook aprova | assinatura inválida, valor divergente, pedido alheio, estado inválido | webhook repetido/fora de ordem, timeout, pagamento tardio |
| Admin | catálogo, inventário e relatórios | cliente acessa admin, papel sem permissão, campos protegidos | ajuste manual contra checkout/reserva; múltiplas atualizações |
| Support | redirect para URL configurada | open redirect, config ausente | configuração inválida |
| Health | liveness/ready | ready com serviço indisponível | timeout nas dependências |

## 5. Contratos que precisam de teste automático

- Nenhuma rota devolve modelo ORM.
- Todas as rotas têm response model e documentação de status.
- Erros de validação e domínio têm envelope único.
- Rotas administrativas sempre exigem autenticação admin e permissão.
- Rotas de pedido/pagamento verificam ownership no backend.
- Checkout/pagamento possuem idempotência sob concorrência.
- Webhook verifica assinatura e id de evento antes de efeitos.
- `GET /products` aplica paginação e ordenação determinística.
- `pg_trgm` e índice GiST existem após migrations.
- Read-after-write usa primária.

## 6. Gates por tarefa

Antes de marcar uma tarefa concluída:

1. Rodar teste novo isolado.
2. Rodar conjunto unitário correspondente.
3. Rodar conjunto de integração/API correspondente se tocar contratos/adaptadores.
4. Rodar `ruff check .` e `ruff format --check .`.
5. Revisar diff, imports proibidos, logging e schemas.
6. Atualizar OpenAPI e rastreabilidade se necessário.
7. Atualizar progresso e handoff com comandos e resultados reais.

## 7. Gate de sprint

Uma sprint não é concluída apenas porque os arquivos foram criados. A integração com frontend/backend deve ser validada no contrato e no ambiente de teste. Segurança, LGPD e desempenho são requisitos contínuos; Sprint 7 centraliza a validação final.

## 8. Falhas críticas que impedem release

- Overselling ou pedido/pagamento duplicado.
- Pedido de um cliente exposto a outro.
- Rota admin acessível por cliente ou sem permissão.
- Webhook não autenticado capaz de aprovar pagamento.
- Timeout de gateway gerando cobrança duplicada.
- Reserva expirada sem reconciliação ou estoque preso.
- Segredo/token/credencial em resposta ou log.
- Migration sem rollback/teste em base limpa.
- Contrato OpenAPI diferente do consumido pelo React.
