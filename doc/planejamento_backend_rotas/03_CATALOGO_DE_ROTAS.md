# Catálogo de rotas HTTP — proposta para validação

**Status:** decisões base aprovadas pelo responsável em 21/11/2026; validar detalhes de payload com o frontend antes de cada sprint. Nesta Sprint 0, somente as rotas de health estão implementadas; as demais tabelas são o contrato planejado para as próximas sprints.
**Prefixo aprovado:** `/api/v1` (DEC-001).
**Formato proposto:** JSON UTF-8, exceto webhook e redirect.

## Convenções

- Recursos no plural (`products`, `orders`); ações de processo (`checkout`) usam endpoint próprio.
- IDs usam UUID em paths, schemas e persistência (DEC-008).
- O frontend nunca envia preço oficial, desconto calculado, estoque disponível ou status de pagamento como fonte de verdade.
- Paginação proposta: `page=1`, `page_size=20`, máximo 100. Ordenação deve ser determinística.
- Datas em ISO 8601 com timezone; persistência UTC. Dinheiro como decimal string/valor decimal serializado, nunca float binário.
- `Idempotency-Key` obrigatório nas operações de criação de checkout/pagamento; mesma chave e payload repetem o resultado, payload diferente retorna `409` (DEC-023).
- Status/códigos HTTP dos módulos funcionais são contrato candidato; confirmar com frontend antes da implementação.

## A. Autenticação (`app/api/routes/auth.py`)

| Método | Path | Acesso | Entrada principal | Saída / status esperado | Requisito |
|---|---|---|---|---|---|
| POST | `/auth/clients` | Público + rate limit | E-mail e senha | Cliente/token; `201`, `409`, `422` | RF-01 / DEC-007 |
| POST | `/auth/clients/session` | Público + rate limit | E-mail e senha | Token; `200`, `401`, `422` | RF-01 |
| POST | `/auth/admin/session` | Público + rate limit | Credenciais administrativas | Token de administrador; `200`, `401`, `422` | RF-02 |
| GET | `/auth/me` | Cliente ou admin | JWT | Identidade mínima e permissões; `200`, `401` | PROPOSTA para frontend |
| POST | `/auth/clients/google` | Fora do MVP | — | Não implementado | DEC-002 |
| POST | `/auth/refresh` | Cliente autenticado | Refresh token rotativo | Resposta conforme contrato da Sprint 1 | DEC-003 |
| POST | `/auth/logout` | Pendente | Revogação/refresh token | Só definir após DEC-003 | Não descrito |

As rotas de cliente e administrador não devem compartilhar a consulta de identidade como se fossem a mesma tabela. O token carrega `sub`, tipo de principal, `iss`, `aud`, `iat`, `exp` e `jti`; a dependência verifica o tipo esperado. O administrador inicial é provisionado por seed seguro; não há cadastro público de administradores. Google fica fora do MVP.

## B. Catálogo público (`app/api/routes/products.py`)

| Método | Path | Acesso | Query/path | Saída / status | Requisito |
|---|---|---|---|---|---|
| GET | `/products` | Público | `q`, `page`, `page_size`; filtros extras somente após aprovação | Lista paginada; `200`, `422` | RF-03 |
| GET | `/products/{product_id}` | Público | ID do produto | Detalhe; `200`, `404` | RF-03 |

`q` representa a busca por nome; a implementação usa PostgreSQL `pg_trgm` e índice GiST conforme o projeto. O endpoint não deve expor produtos inativos/não publicados até que a regra de visibilidade esteja definida.

## C. Carrinho (`app/api/routes/cart.py`)

| Método | Path | Acesso | Entrada principal | Saída / status | Requisito |
|---|---|---|---|---|---|
| GET | `/cart` | Visitante ou cliente | Identificador seguro do carrinho visitante ou principal autenticado | Carrinho atual; `200` | RF-04 |
| POST | `/cart/items` | Visitante ou cliente | `product_id`, `quantity` | Carrinho atualizado; `200`/`201`, `404`, `409`, `422` | RF-04 |
| PATCH | `/cart/items/{product_id}` | Visitante ou cliente | Nova quantidade absoluta | Carrinho atualizado; `200`, `404`, `422` | RF-04 |
| DELETE | `/cart/items/{product_id}` | Visitante ou cliente | ID do produto | `204` ou carrinho atualizado; `404` | RF-04 |
| DELETE | `/cart` | Visitante ou cliente | — | Carrinho vazio; `204` | Extensão operacional da RF-04 |
| POST | `/cart/merge` | Cliente autenticado | Token/identificador seguro do carrinho visitante | Carrinho mesclado; `200`, `409`, `422` | RF-04 |

A mesclagem pode ser disparada pelo login ou ser endpoint explícito. Este catálogo mostra o endpoint explícito como alternativa de contrato, não como decisão aprovada. Não aceitar Redis key interna diretamente do navegador.

## D. Checkout (`app/api/routes/checkout.py`)

| Método | Path | Acesso | Entrada principal | Saída / status | Requisito |
|---|---|---|---|---|---|
| POST | `/checkout` | Cliente autenticado | Opções de checkout aprovadas; itens carregados do carrinho | Pedido pendente + expiração/reserva; `201`, `401`, `409`, `422`, `503` | RF-05 |
| POST | `/checkout/direct` | Cliente autenticado | `product_id`, `quantity` | Pedido pendente + expiração/reserva; `201`, `401`, `404`, `409`, `422` | Sprint 4 |

**Divisão aprovada (DEC-024):** checkout cria o pedido e reserva o estoque; pagamento é iniciado em `POST /payments`. O total do MVP soma somente os itens, sem frete, impostos ou descontos (DEC-019).

## E. Pedidos (`app/api/routes/orders.py`)

| Método | Path | Acesso | Entrada | Saída / status | Requisito |
|---|---|---|---|---|---|
| GET | `/orders/{order_id}` | Dono do pedido; admin por rota administrativa | ID | Snapshot do pedido, itens e status; `200`, `404` | RF-07 |
| GET | `/orders` | Cliente autenticado | Paginação/filtros aprovados | Histórico paginado; `200` | PROPOSTA; validar necessidade do frontend |

Para pedido de outro cliente, recomendar resposta `404` para evitar enumeração, mas confirmar política de erro. A autorização deve ocorrer no caso de uso/repositório usando identidade autenticada, não por confiar em `client_id` enviado pelo navegador.

## F. Pagamentos (`app/api/routes/payments.py`)

| Método | Path | Acesso | Entrada principal | Saída / status | Requisito |
|---|---|---|---|---|---|
| POST | `/payments` | Cliente autenticado, dono do pedido | `order_id` e `Idempotency-Key` | Dados Pix Mercado Pago, identificador, estado, `expires_at`; `201`, `401`, `404`, `409`, `503` | RF-06 / DEC-025 |
| GET | `/payments/{payment_id}` | Dono do pagamento; admin por rota administrativa se necessário | ID | Estado e dados seguros; `200`, `404` | RF-06 |
| POST | `/payments/webhook` | Gateway; sem JWT de cliente | Corpo bruto + headers do gateway | `200`/`202` após registrar evento; `400`/`401` se assinatura inválida | RF-06 |

O endpoint de webhook não usa `get_current_client`. Deve validar assinatura/prova do provedor, identificador do evento, referência, valor e idempotência. O corpo bruto pode ser necessário para validar assinatura. Não retornar detalhes internos ao gateway.

## G. Administração (`app/api/routes/admin.py`)

Todas as rotas exigem identidade administrativa e permissão explícita. Ser admin autenticado não equivale automaticamente a possuir todas as permissões.

| Método | Path | Permissão candidata | Entrada | Saída / status | Requisito |
|---|---|---|---|---|---|
| GET | `/admin/products` | `catalog:read` | Paginação/filtros | Lista administrativa; `200` | RF-08 |
| POST | `/admin/products` | `catalog:create` | Schema de produto aprovado | `201`, `409`, `422` | RF-08 |
| POST | `/admin/administrators` | `administrators:create` | E-mail, senha e permissões aprovadas | `201`, `401`, `403`, `409`, `422` | DEC-005 |
| PATCH | `/admin/products/{product_id}` | `catalog:update` | Campos alteráveis | `200`, `404`, `409`, `422` | RF-08 |
| DELETE | `/admin/products/{product_id}` | `catalog:delete` | ID | Arquivamento/remoção; `204`, `404` | RF-08 / política pendente |
| POST | `/admin/inventory/adjustments` | `inventory:adjust` | Produto, delta, motivo e referência | Ajuste/movimentação; `201`, `404`, `409`, `422` | RF-08 |
| GET | `/admin/inventory/movements` | `inventory:read` | Período, produto e paginação | Movimentações paginadas; `200` | RF-08 |
| GET | `/admin/orders` | `orders:read` | Período, status, cliente e paginação aprovados | Pedidos paginados; `200` | Sprint 6 |
| GET | `/admin/orders/{order_id}` | `orders:read` | ID | Pedido detalhado; `200`, `404` | Sprint 6 |
| GET | `/admin/reports/sales` | `reports:sales:read` | Período e dimensões aprovadas | Relatório agregado; `200`, `422` | RF-08 |
| GET | `/admin/reports/inventory` | `reports:inventory:read` | Período/produto | Relatório agregado; `200`, `422` | RF-08 |

Não criar endpoint administrativo para alterar diretamente status do pagamento/pedido sem política auditável e regra de transição aprovada. Ajustes manuais de estoque devem gerar movimentação auditável; evitar `PUT stock = valor` sem histórico.

## H. Suporte e operação (`support.py`, `health.py`)

| Método | Path | Acesso | Comportamento | Resposta |
|---|---|---|---|---|
| GET | `/support/whatsapp` | Público | Redireciona para URL configurada pelo servidor. Não recebe URL arbitrária. | `302`/`307`; erro controlado se configuração ausente. |
| GET | `/health/live` | Operacional | Informa se o processo está vivo; sem consultas caras. | `200` ou processo não saudável. |
| GET | `/health/ready` | Operacional | Verifica dependências críticas para aceitar tráfego; resposta não expõe host/credenciais. | `200` ou `503`. |

A existência mínima de `/support/whatsapp` atende ao RF-09; refinamentos de UX permanecem na sprint P2.

## Formato global de erro

```json
{
  "error": {
    "code": "RESOURCE_NOT_FOUND",
    "message": "Recurso não encontrado.",
    "details": [],
    "request_id": "identificador-de-correlacao"
  }
}
```

- `400`: requisição malformada / regra de protocolo.
- `401`: não autenticado ou credencial/token inválido.
- `403`: autenticado, mas sem permissão.
- `404`: recurso inexistente ou ocultado por política de ownership.
- `409`: conflito de estado, estoque, idempotência com payload diferente ou unicidade.
- `422`: schema/entrada inválida.
- `429`: rate limit.
- `500`: erro inesperado sem stack trace na resposta.
- `503`: dependência indisponível/readiness negativa.

FastAPI gera detalhes de validação; centralizar a conversão para o envelope acordado e manter detalhes úteis sem revelar campos sensíveis.
