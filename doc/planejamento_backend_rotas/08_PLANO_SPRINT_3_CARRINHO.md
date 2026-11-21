# Sprint 3 — Carrinho visitante e cliente

**Goal:** permitir montar, recuperar e alterar carrinhos sem perder a separação de armazenamento visitante/cliente.  
**Architecture:** rota fina; caso de uso decide o repositório por principal/contexto; Redis e PostgreSQL ficam atrás de contratos.  
**Tech Stack:** Python 3.14, FastAPI, PostgreSQL, Redis, SQLAlchemy 2.0.  
**Spec:** RF-04; DEC-014 a DEC-017.

## Pré-condições bloqueantes

- Identidade segura do carrinho de visitante definida.
- Política de mesclagem definida.
- Semântica de adicionar/atualizar item e limites de quantidade definidos.

## Tarefas

### TASK-CART-01 — Definir contrato e identidade do visitante

- [ ] Confirmar como o navegador envia o identificador: cookie HttpOnly/Secure/SameSite ou header/token opaco.
- [ ] Garantir entropia adequada e token não previsível; nunca usar Redis key interna como token externo.
- [ ] Definir duração do carrinho e renovação/expiração.
- [ ] Definir comportamento sem identificador, identificador expirado ou inválido.
- [ ] Definir CORS e proteção CSRF coerentes com a decisão de cookie.

### TASK-CART-02 — Contratos de domínio e persistência

- [ ] Definir `Cart`/`CartItem` e invariantes: quantidade positiva, item único por produto, limite total.
- [ ] Definir `GuestCartRepository` (Redis) e `CustomerCartRepository` (PostgreSQL) ou interfaces equivalentes.
- [ ] Definir serialização versionada no Redis e política para dados antigos.
- [ ] Persistir carrinho autenticado em PostgreSQL e mapear sem ORM na aplicação.
- [ ] Definir tratamento para produto removido/inativo entre inclusão e leitura.

### TASK-CART-03 — Casos de uso

- [ ] Implementar `GetCart`.
- [ ] Implementar `AddCartItem` com semântica aprovada (incremento recomendado).
- [ ] Implementar `SetCartItemQuantity` com quantidade absoluta.
- [ ] Implementar `RemoveCartItem` e `ClearCart`.
- [ ] Implementar `MergeGuestCart` com política de conflito aprovada.
- [ ] Reconsultar dados atuais do produto para apresentar preços/availability; não tratar o preço do carrinho como preço fechado.
- [ ] Operações idempotentes quando tecnicamente necessário; definir como lidar com retry.

### TASK-CART-04 — Rotas e schemas

**Arquivos:** `api/routes/cart.py`, `api/schemas/cart.py`, dependências.

- [ ] `GET /cart` resolve visitante ou cliente autenticado sem aceitar `owner_id` do body.
- [ ] `POST /cart/items` valida `product_id` e `quantity`.
- [ ] `PATCH /cart/items/{product_id}` define quantidade absoluta.
- [ ] `DELETE /cart/items/{product_id}` remove apenas item do carrinho atual.
- [ ] `DELETE /cart` limpa o contexto atual.
- [ ] `POST /cart/merge` somente se contrato explícito for aprovado; senão invocar merge após login com dependência segura.
- [ ] Respostas usam `CartResponse` e schemas de item, nunca modelo Redis/ORM.

### TASK-CART-05 — Testes de consistência e segurança

- [ ] Visitante consegue criar carrinho sem JWT.
- [ ] Cliente autenticado persiste carrinho após reinício da aplicação.
- [ ] Visitante A não consegue ler/alterar carrinho B trocando token.
- [ ] A mesma operação não cria duplicidade inesperada.
- [ ] Merge de produto repetido obedece à política aprovada.
- [ ] Produto inativo/indisponível é tratado de forma previsível.
- [ ] Quantidade zero/negativa, tipo incorreto e limite excedido são rejeitados.
- [ ] Testar indisponibilidade de Redis e resposta operacional controlada.

## Gates de saída

- [ ] Visitante gerencia carrinho no Redis.
- [ ] Cliente gerencia carrinho persistido no PostgreSQL.
- [ ] Merge pós-login funciona e é coberto por testes.
- [ ] Nenhuma rota conhece formato da chave Redis.
- [ ] `pytest tests/integration/api/test_cart_routes.py -q` passa.
- [ ] Atualizar OpenAPI, `PROGRESSO.md` e `HANDOFF_IA.md`.
