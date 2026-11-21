# Sprint 4 — Checkout, pedido e reserva de estoque

**Goal:** criar pedido a partir do carrinho ou de compra direta, exigindo login e impedindo overselling sob concorrência.  
**Architecture:** caso de uso coordena validação de produto, preço, reserva Redis e persistência PostgreSQL; compensações são explícitas.  
**Tech Stack:** Python 3.14, FastAPI, PostgreSQL/SQLAlchemy 2.0, Redis.  
**Spec:** RF-05, partes de RF-07; DEC-018 a DEC-024.

## Pré-condições bloqueantes

- Decidir composição do total (frete/impostos/descontos) e moeda.
- Aprovar persistência durável da reserva e algoritmo Redis ↔ PostgreSQL.
- Definir TTL/expiração única de 30 minutos.
- Definir cabeçalho e armazenamento de idempotência.
- Definir se `/checkout` cria apenas pedido ou também cobrança Pix. Este plano recomenda separar as operações.

## Tarefas

### TASK-CHK-01 — Contratos de estoque e reserva

- [ ] Definir estoque disponível, reservado e vendido no modelo persistente.
- [ ] Projetar entidade/registro durável de reserva vinculado a pedido e itens (se aprovado).
- [ ] Definir chaves Redis, namespace, TTL, token de reserva e índices/expiração.
- [ ] Definir script Lua ou mecanismo atômico equivalente para reservar várias SKUs sem reserva parcial incorreta.
- [ ] Definir política de rollback para reserva parcial, falha de rede, timeout e erro ao gravar pedido.
- [ ] Definir quem reconstrói/valida contadores Redis após flush, restart ou indisponibilidade.
- [ ] Documentar por que PostgreSQL continua como fonte durável.

**Regra de segurança:** se Redis estiver indisponível, não assumir estoque livre nem confirmar reserva. Responder indisponibilidade controlada ou seguir fallback somente se uma estratégia transacional alternativa estiver explicitamente aprovada.

### TASK-CHK-02 — Idempotência de checkout

- [ ] Definir `Idempotency-Key` obrigatório e escopo por cliente + operação.
- [ ] Armazenar chave, hash canônico da entrada, estado e resposta/identificador da operação.
- [ ] Mesma chave e mesmo payload: retornar a operação já criada.
- [ ] Mesma chave com payload diferente: retornar `409`.
- [ ] Concorrência de duas requests com a mesma chave: restrição única e resultado único.
- [ ] Definir retenção/limpeza sem apagar operações ainda ligadas a pedido ou cobrança.

### TASK-CHK-03 — Casos de uso de checkout

- [ ] Criar `StartCheckoutFromCart.execute(principal, idempotency_key, options)`.
- [ ] Criar `StartDirectCheckout.execute(principal, product_id, quantity, idempotency_key, options)`.
- [ ] Validar cliente autenticado.
- [ ] Ler carrinho/produto e consultar preço/estado atuais no PostgreSQL.
- [ ] Recalcular subtotal/total no backend, sem aceitar preço do frontend.
- [ ] Validar quantidade e disponibilidade.
- [ ] Solicitar reserva atômica.
- [ ] Persistir pedido, itens e snapshots de produto/preço no PostgreSQL.
- [ ] Persistir referência da reserva e `expires_at`.
- [ ] Garantir transação/Unit of Work para escrita do pedido e reserva durável.
- [ ] Em falha após reserva Redis e antes da persistência, executar compensação e registrar falha.

### TASK-CHK-04 — Rotas e schemas de checkout

**Arquivos:** `api/routes/checkout.py`, `api/schemas/order.py`, dependencies.

- [ ] `POST /checkout` usa cliente autenticado e carrinho do servidor.
- [ ] `POST /checkout/direct` recebe só produto/quantidade e options aprovadas; jamais aceitar preço/total.
- [ ] Ler `Idempotency-Key` e rejeitar ausência/formato inválido.
- [ ] Responder com pedido, estado, `expires_at` e referência mínima; não expor dados internos da reserva.
- [ ] Não criar endpoint Guest Checkout; visitante pode ter carrinho, mas precisa autenticar para finalizar compra.
- [ ] Definir resposta consistente para estoque insuficiente (`409` candidato).

### TASK-CHK-05 — Expiração e reconciliação inicial

- [ ] Definir tarefa/worker ou rotina operacional responsável por expirar reservas, segundo stack aprovada.
- [ ] Reconciliar pedido pendente com reserva expirada.
- [ ] Garantir que expiração repetida é idempotente.
- [ ] Tratar indisponibilidade Redis/PostgreSQL sem perder registro de pendência.
- [ ] Registrar métrica de reservas expiradas, falhas e divergências.

### TASK-CHK-06 — Testes críticos

- [ ] Dois clientes competem pela última unidade; no máximo um obtém reserva válida.
- [ ] Pedir mais unidades que estoque retorna conflito e não cria pedido/cobrança.
- [ ] Mesma idempotency key repetida cria um único pedido.
- [ ] Mesma chave com payload diferente resulta em `409`.
- [ ] Falha ao salvar pedido libera/compensa reserva.
- [ ] Redis perde estado; reconciliação não libera ou duplica estoque indevidamente.
- [ ] Pagamento ainda não confirmado não baixa estoque definitivo.
- [ ] Snapshot do pedido preserva preço/descrição praticados no momento da compra.

## Gates de saída

- [ ] Checkout tradicional e direto exigem autenticação.
- [ ] Preço e total sempre recalculados no backend.
- [ ] Nenhum caso de teste permite overselling.
- [ ] Reserva de 30 min tem semântica aprovada e reconciliação testada.
- [ ] `pytest tests/integration/api/test_checkout_routes.py tests/integration/redis -q` passa.
- [ ] OpenAPI e frontend refletem resposta; handoff atualizado.
