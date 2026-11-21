# Mapa de arquivos, interfaces e dependências

O mapa preserva a estrutura da documentação de arquitetura e adiciona apenas arquivos específicos quando a responsabilidade não cabe nos módulos existentes.

## Estrutura-alvo

```text
app/
├── main.py
├── api/
│   ├── dependencies.py
│   ├── routes/
│   │   ├── __init__.py
│   │   ├── auth.py
│   │   ├── products.py
│   │   ├── cart.py
│   │   ├── checkout.py
│   │   ├── orders.py
│   │   ├── admin.py
│   │   ├── payments.py
│   │   ├── support.py        # proposta: RF-09
│   │   └── health.py         # proposta: liveness/readiness
│   └── schemas/
│       ├── auth.py
│       ├── product.py
│       ├── cart.py
│       ├── order.py
│       └── payment.py
├── application/
│   ├── dto/
│   └── use_cases/
│       ├── auth.py
│       ├── products.py
│       ├── cart.py
│       ├── checkout.py
│       ├── orders.py
│       ├── payments.py
│       └── admin.py
├── domain/
│   ├── entities/
│   ├── enums.py
│   ├── exceptions.py
│   ├── repositories.py
│   └── services.py
├── infra/
│   ├── database/
│   │   ├── models.py
│   │   ├── mappers.py
│   │   ├── repositories.py
│   │   └── connection.py
│   ├── redis.py
│   ├── payment.py
│   └── security.py
└── core/
    └── config.py
```

## Arquivos da API

| Arquivo | Responsabilidade exata | Não colocar aqui |
|---|---|---|
| `app/main.py` | Instanciar FastAPI; lifespan; incluir routers com prefixo; middleware CORS/correlation; exception handlers; OpenAPI metadata. | Router com lógica, SQL ou criação de caso de uso por endpoint. |
| `api/dependencies.py` | Aliases `Annotated`; dependências de sessão; leitura de bearer token; identidade de cliente/admin; guardas de permissões; factories de use cases. | Regras complexas de cadastro/checkout. |
| `routes/auth.py` | Endpoints RF-01/RF-02 e adaptação HTTP. | Hash, assinatura JWT, consulta SQL. |
| `routes/products.py` | GET catálogo/listagem e detalhe. | Query SQL/pg_trgm direta. |
| `routes/cart.py` | GET/POST/PATCH/DELETE de carrinho e merge se aprovado. | Chaves Redis e política de merge implementada localmente. |
| `routes/checkout.py` | Checkout tradicional e direto. | Reserva, cálculo total, transações. |
| `routes/orders.py` | Consulta de pedido do cliente. | Política de ownership improvisada no handler. |
| `routes/payments.py` | Criar/consultar pagamento e receber webhook. | Assinatura específica ou chamada HTTP direta ao gateway. |
| `routes/admin.py` | Endpoints administrativos para catálogo, estoque, pedidos e relatórios. | RBAC implícito ou queries SQL. |
| `routes/support.py` | Redirect seguro para destino configurado. | Aceitar `url` arbitrária do cliente. |
| `routes/health.py` | Liveness/readiness. | Relatar segredos/DSN/stack trace. |
| `schemas/*.py` | Tipos de entrada/saída com limites e validação HTTP. | ORM e lógica de negócio. |

## Composição de dependências

**Proposta de funções públicas em `api/dependencies.py`** (ajustar tipos ao design de sessão aprovado):

```python
get_current_client() -> ClientPrincipal
get_current_administrator() -> AdministratorPrincipal
require_permission(permission: str) -> Callable[..., AdministratorPrincipal]
get_register_client_use_case() -> RegisterClient
get_authenticate_client_use_case() -> AuthenticateClient
get_authenticate_admin_use_case() -> AuthenticateAdministrator
get_list_products_use_case() -> ListProducts
get_get_product_use_case() -> GetProduct
get_manage_cart_use_case() -> CartUseCases
get_start_checkout_use_case() -> StartCheckout
get_create_pix_payment_use_case() -> CreatePixPayment
get_get_order_use_case() -> GetOrder
```

Os nomes acima são interfaces-alvo para o planejamento. Se o código real já tiver nomes diferentes, preservar o padrão existente e atualizar este mapa antes de duplicar implementações.

### Regras de sessão

- A dependência FastAPI pode abrir/fechar sessão com `yield`; fechamento deve ocorrer mesmo com exceção.
- Commit/rollback pertence ao caso de uso/Unit of Work, não ao handler.
- Leitura não crítica pode usar sessão da réplica; operações após escrita ou com consistência imediata usam primária.
- O caso de uso deve conhecer um contrato de Unit of Work/repositório, não `AsyncSession`.
- Não compartilhar sessão SQLAlchemy entre tarefas concorrentes/requests.

### Identidade e autorização

- `get_current_client`: valida assinatura, expiração e tipo/audience de cliente; retorna principal mínimo.
- `get_current_administrator`: valida token administrativo; retorna principal admin.
- `require_permission`: verifica permissão explícita; falha com 403 se faltar.
- Não confiar em `role`, `client_id`, `administrator_id` ou `owner_id` enviados no body para decidir a identidade.
- Não usar `get_current_client` em webhook público; webhook usa verificação do gateway.

## Schemas de HTTP previstos

| Arquivo | Schemas candidatos |
|---|---|
| `auth.py` | `ClientRegisterRequest`, `ClientLoginRequest`, `AdminLoginRequest`, `TokenResponse`, `PrincipalResponse`. Incluir Google/refresh somente após decisões. |
| `product.py` | `ProductPublicResponse`, `ProductListResponse`, `ProductSearchParams`, `ProductCreateRequest`, `ProductUpdateRequest` (parte admin). |
| `cart.py` | `CartItemCreateRequest`, `CartItemUpdateRequest`, `CartResponse`, `CartMergeRequest` se endpoint explícito. |
| `order.py` | `CheckoutRequest` apenas se houver opções aprovadas, `DirectCheckoutRequest`, `OrderResponse`, `OrderItemSnapshotResponse`, `OrderListResponse`. |
| `payment.py` | `CreatePaymentRequest`, `PaymentResponse`, `PixPaymentResponse`, tipos externos do webhook somente após validação pelo adapter. |

Não adicionar schema de resposta se uma entidade/DTO for vazada diretamente; construir resposta pública explícita. Campos internos (`password_hash`, token de gateway, assinatura, dados de risco) nunca entram nos response models.

## Interfaces esperadas entre rotas e casos de uso

Os nomes abaixo são **contratos de planejamento**. Os DTOs concretos devem ser definidos na tarefa dona da funcionalidade e depois mantidos estáveis. Não passar `Request`, `Response`, `HTTPException`, `AsyncSession` ou modelos ORM para a camada `application`.

```python
# Application — exemplos de assinaturas a aprovar por módulo
RegisterClient.execute(command: RegisterClientCommand) -> ClientAuthResult
AuthenticateClient.execute(command: AuthenticateClientCommand) -> ClientAuthResult
AuthenticateAdministrator.execute(command: AuthenticateAdministratorCommand) -> AdminAuthResult
ListProducts.execute(query: ProductSearchQuery) -> Paginated[ProductSummary]
GetProduct.execute(product_id: ProductId) -> ProductDetails
GetCart.execute(context: CartContext) -> CartView
AddCartItem.execute(command: AddCartItemCommand) -> CartView
SetCartItemQuantity.execute(command: SetCartItemQuantityCommand) -> CartView
MergeGuestCart.execute(command: MergeGuestCartCommand) -> CartView
StartCheckoutFromCart.execute(command: CheckoutFromCartCommand) -> CheckoutResult
StartDirectCheckout.execute(command: DirectCheckoutCommand) -> CheckoutResult
CreatePixPayment.execute(command: CreatePixPaymentCommand) -> PixPaymentResult
ProcessPaymentWebhook.execute(event: GatewayWebhookEvent) -> WebhookProcessingResult
GetOrder.execute(query: GetOrderQuery) -> OrderDetails
AdjustInventory.execute(command: InventoryAdjustmentCommand) -> InventoryAdjustmentResult
GenerateSalesReport.execute(query: SalesReportQuery) -> SalesReport
```

- Os objetos `Command`/`Query`/`Result` são DTOs internos, não classes Pydantic HTTP nem ORM.
- Tipos `ProductId`, `OrderId` etc. devem seguir DEC-008.
- Casos de uso que escrevem em mais de um repositório recebem um Unit of Work ou contrato equivalente.
- As operações Redis usam portas próprias (`GuestCartRepository`, `StockReservationPort`); `application` não conhece comandos Lua nem nome de chave.

### Casos de teste de rota — nomes de referência

```text
tests/integration/api/test_auth_routes.py
  test_register_client_returns_public_response
  test_register_client_rejects_duplicate_email
  test_client_token_cannot_access_admin_endpoint

tests/integration/api/test_products_routes.py
  test_list_products_returns_stable_pagination
  test_search_products_uses_fuzzy_match
  test_get_unknown_product_returns_404

tests/integration/api/test_cart_routes.py
  test_guest_can_create_and_read_cart
  test_customer_cart_persists_between_requests
  test_guest_cart_merge_obeys_approved_policy

tests/integration/api/test_checkout_routes.py
  test_checkout_requires_authenticated_customer
  test_checkout_recalculates_price_on_server
  test_concurrent_checkout_cannot_reserve_last_unit_twice
  test_same_idempotency_key_does_not_create_second_order

tests/integration/api/test_payment_routes.py
  test_payment_creation_returns_pix_details
  test_invalid_webhook_signature_is_rejected
  test_duplicate_webhook_does_not_confirm_stock_twice

tests/integration/api/test_admin_routes.py
  test_customer_cannot_access_admin_routes
  test_admin_without_permission_is_forbidden
  test_inventory_adjustment_creates_movement
```

## Estrutura recomendada de testes

```text
tests/
├── unit/
│   ├── application/
│   └── domain/
├── integration/
│   ├── api/
│   ├── postgres/
│   ├── redis/
│   └── payment_gateway/
├── contract/
│   └── openapi/
├── e2e/
└── performance/
```

## Regra de importação

```text
routes/schemas → application (DTOs/use cases)
application → domain (entities/interfaces/services)
infra → domain/application contracts
main/dependencies (composition root) → API + application + infra
```

`domain` não importa nenhuma outra camada. `application` não importa `fastapi`, `sqlalchemy`, `redis` nem cliente do gateway. `routes` não importa `infra`. Imports proibidos devem ser checados em revisão e, se viável, por teste estático de arquitetura.
