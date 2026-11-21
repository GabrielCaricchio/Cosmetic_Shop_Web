# Matriz de rastreabilidade — requisito → rota → caso de uso → teste

| Fonte/requisito | Rotas relacionadas | Casos de uso/infra | Plano | Testes mínimos |
|---|---|---|---|---|
| RF-01 cadastro/login cliente | `POST /auth/clients`, `POST /auth/clients/session` | RegisterClient, AuthenticateClient, Argon2/JWT | Sprint 1 | cadastro, duplicidade, login, segredo não exposto |
| RF-01 sessão e revogação | `POST /auth/refresh`, `POST /auth/logout`, `GET /auth/me` | RefreshSession, LogoutSession, refresh family, JWT claims | Sprint 1 | rotação, reutilização revogada, logout, principal/tipo |
| RF-01 Google (ambíguo) | `POST /auth/clients/google` apenas após decisão | OAuth adapter/vínculo de identidade | Sprint 1 condicional | state/nonce, issuer/audience, e-mail verificado |
| RF-02 login admin/RBAC | `POST /auth/admin/session`, todas `/admin/*` | AuthenticateAdministrator, PermissionPolicy | Sprint 1 e 6 | cliente negado, admin sem permissão, permissão concedida |
| RF-03 catálogo | `GET /products`, `GET /products/{id}` | ListProducts, GetProduct, ProductRepository/pg_trgm | Sprint 2 | paginação, 404, fuzzy search, ordenação |
| RF-04 carrinho | `/cart` e `/cart/items/*`, merge | Get/Add/Set/Remove/Clear/MergeCart, Redis/PG repos | Sprint 3 | visitante, persistência, merge, token de visitante inválido |
| RF-05 checkout e estoque | `POST /checkout`, `POST /checkout/direct` | StartCheckout, StockReservation port, UnitOfWork | Sprint 4 | login obrigatório, preço recalculado, última unidade, idempotência |
| RF-06 Pix | `POST /payments`, `GET /payments/{id}`, webhook | CreatePixPayment, GetPayment, ProcessWebhook, PaymentGateway | Sprint 5 | cobrança, timeout, assinatura, evento duplicado, expiração |
| RF-07 pedidos | `GET /orders/{id}` (+ lista proposta) | GetOrder, ListCustomerOrders | Sprint 4/5 | ownership, snapshot de preço, status atualizado |
| RF-08 produtos/inventário | `/admin/products/*`, `/admin/inventory/*` | Create/Update/ArchiveProduct, AdjustInventory, repositories | Sprint 2/6 | RBAC, histórico, estoque não negativo |
| RF-08 pedidos/relatórios | `/admin/orders`, `/admin/reports/*` | ListAdminOrders, SalesReport, InventoryReport | Sprint 6 | RBAC, filtros, agregações |
| RF-09 WhatsApp | `GET /support/whatsapp` | GetSupportDestination/config | Sprint 6 básico; P2 refinamentos | redirect seguro, destino não controlado por cliente |
| RNF-01 desempenho | Todos; foco `GET /products`, busca, carrinho e checkout | SQL/Redis/pool/cache | Sprint 0 e 7 | load test e SLO aprovado |
| RNF-02 Argon2 | auth | PasswordHasher | Sprint 1 | hash/verificação e log seguro |
| RNF-03 RBAC | auth/admin | PrincipalResolver, PermissionPolicy | Sprint 1/6 | 401/403 e matriz permissão |
| RNF-04 LGPD | auth, admin, logs e persistência | minimização/retenção | Todas; gate Sprint 7 | payload/log sem excesso e política de retenção |
| RNF-05 consistência | cart/checkout/orders/payments | idempotência, reserva e UnitOfWork | Sprints 3–5 | concorrência, retry, webhook repetido |
| RNF-06 disponibilidade | banco/Redis/gateway | timeout, retry controlado, reconciliação | Sprints 0–7 | indisponibilidade simulada |
| RNF-07 execução Docker/local | aplicação inteira | configuração e infraestrutura | Sprint 0 | execução nos dois ambientes |
| RNF-08 observabilidade | middleware/handlers/jobs | logging e métricas | Sprint 0 e 7 | request_id e ausência de PII |

## Fluxo mínimo de compra — rastreabilidade E2E

| Passo | Ação | Endpoint | Critério de confirmação |
|---:|---|---|---|
| 1 | Navegar catálogo | `GET /products` | resposta paginada pública |
| 2 | Pesquisar | `GET /products?q=...` | resultados fuzzy coerentes |
| 3 | Adicionar carrinho | `POST /cart/items` | carrinho atualizado |
| 4 | Login/cadastro | auth | token válido |
| 5 | Merge carrinho | login/`POST /cart/merge` conforme decisão | itens preservados pela política aprovada |
| 6 | Checkout | `POST /checkout` | preço servidor, reserva e pedido pendente |
| 7 | Cobrança Pix | `POST /payments` | QR/copia-e-cola e expiração |
| 8 | Cliente paga | fora da API | não confiar em retorno do frontend |
| 9 | Webhook | `POST /payments/webhook` | assinatura + idempotência validadas |
| 10 | Confirmar estoque | operação interna | pedido/payment approved e baixa uma única vez |
| 11 | Consultar pedido | `GET /orders/{id}` | dono recebe status atual |

A divisão checkout/pagamento é uma proposta e depende de DEC-024.
