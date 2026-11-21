# Sprint 5 — Pagamento Pix, webhooks e reconciliação

**Goal:** criar cobrança Pix por gateway substituível, processar confirmação de forma autenticada/idempotente e reconciliar falhas.  
**Architecture:** contrato de pagamento na camada interna; adaptador do provedor em `infra/payment.py`; rota de webhook só traduz protocolo externo e delega.  
**Tech Stack:** Python 3.14, FastAPI, PostgreSQL, Redis, gateway Pix escolhido.  
**Spec:** RF-06, fluxo de pagamento e falhas; DEC-023 a DEC-028.

## Pré-condições bloqueantes

- Gateway selecionado e sandbox disponível.
- Assinatura/formato/identificador de webhook documentados pelo gateway.
- `POST /payments` separado do checkout (ou decisão aprovada em contrário).
- Máquina de estados de pedido e pagamento aprovada.
- Política de late payment e expiração/reserva aprovada.

## Tarefas

### TASK-PAY-01 — Contrato de gateway independente

**Contrato candidato em camada interna** (mover para arquivo de contratos apropriado se `domain/repositories.py` ficar grande):

```python
class PaymentGateway(Protocol):
    async def create_pix_charge(self, command: CreatePixCharge) -> PixChargeResult: ...
    async def get_charge(self, external_id: str) -> GatewayPaymentSnapshot: ...
    async def verify_webhook(self, headers: Mapping[str, str], raw_body: bytes) -> bool: ...
    async def parse_webhook(self, headers: Mapping[str, str], raw_body: bytes) -> GatewayWebhookEvent: ...
```

- [ ] Fixar campos mínimos de cada DTO, sem carregar tipos do fornecedor para dentro do domínio.
- [ ] Implementar fake gateway para testes determinísticos.
- [ ] Escolher provedor por análise de Pix, sandbox, assinatura, idempotência, consulta, custos e suporte.
- [ ] Criar adaptador real somente após escolha; segredos por ambiente.

### TASK-PAY-02 — Criar pagamento

- [ ] `CreatePixPayment` valida que pedido existe, pertence ao cliente, está pendente, não expirou e tem reserva válida.
- [ ] Criar referência/idempotency key estável a partir da operação de negócio.
- [ ] Antes de retry após timeout incerto, consultar gateway por referência/idempotency; nunca repetir cegamente a cobrança.
- [ ] Persistir ID externo, valor, estado, datas e dados necessários para consulta; não persistir segredos.
- [ ] Retornar somente QR Code/copia-e-cola/expiração e identificadores públicos necessários ao cliente.
- [ ] A validade de 30 minutos deve alinhar `expires_at` de pedido, reserva Redis e gateway.

### TASK-PAY-03 — Rota de criação/consulta

**Arquivo:** `app/api/routes/payments.py`.

- [ ] `POST /payments` exige cliente autenticado, pedido próprio e `Idempotency-Key`.
- [ ] `GET /payments/{payment_id}` retorna status atualizado do dono; pode usar réplica somente se eventual lag for aceitável.
- [ ] Nenhum parâmetro `status=approved` aceito de cliente.
- [ ] Códigos para pedido inexistente, de outro cliente, expirado, estado inválido e gateway indisponível definidos.

### TASK-PAY-04 — Recepção de webhook

- [ ] Ler corpo bruto uma única vez e headers necessários.
- [ ] Verificar assinatura conforme SDK/especificação oficial do gateway escolhido; evitar validação customizada não testada.
- [ ] Validar timestamp/replay quando suportado.
- [ ] Extrair evento pelo adapter; nunca acoplar schema externo ao domínio.
- [ ] Persistir ID externo único do evento antes de produzir efeitos.
- [ ] Validar transação, pedido de referência, valor, moeda e estado esperado.
- [ ] Tratar evento duplicado como operação sem efeito adicional.
- [ ] Tratar evento fora de ordem: consultar gateway quando necessário e impedir transições inválidas.
- [ ] Responder ao gateway no tempo esperado; se processamento for assíncrono, garantir durabilidade antes de retornar sucesso.

### TASK-PAY-05 — Estados, estoque e compensação

- [ ] Implementar tabela de transições permitidas para pedido e pagamento separadamente.
- [ ] Confirmação Pix: transação Postgres atualiza payment/order e confirma baixa de estoque uma única vez.
- [ ] Rejeição/cancelamento/expiração: liberar reserva e marcar estado correto.
- [ ] Webhook repetido não duplica baixa de estoque.
- [ ] Timeout de gateway: consultar estado externo antes de repetir.
- [ ] Pagamento confirmado após reserva expirar: abrir fluxo de reconciliação; não baixar estoque se indisponível; aplicar política de compensação aprovada.
- [ ] Registrar eventos e correlação para auditoria sem vazar dados financeiros sensíveis.

### TASK-PAY-06 — Testes com fake e sandbox

- [ ] Cobrança criada e QR/copia-e-cola retornados.
- [ ] Falha/timeout no gateway não gera cobrança duplicada.
- [ ] Webhook válido aprova pagamento e pedido.
- [ ] Assinatura inválida rejeitada.
- [ ] Webhook repetido é idempotente.
- [ ] Evento fora de ordem não regride estado.
- [ ] Valor/moeda/referência divergentes são rejeitados ou colocados em revisão conforme política.
- [ ] Recusa/cancelamento/expiração liberam reserva.
- [ ] Confirmação tardia não causa venda de estoque inexistente.

## Gates de saída

- [ ] Adaptador real depende apenas do contrato interno.
- [ ] Nenhuma cobrança duplicada nos cenários de retry.
- [ ] Webhooks assinados, idempotentes e testados no sandbox.
- [ ] Estado pedido/pagamento e estoque consistentes.
- [ ] Reconciliação observa reserva expirada e pagamento tardio.
- [ ] `pytest tests/integration/api/test_payment_routes.py tests/integration/payment_gateway -q` passa.
- [ ] Atualizar contrato, matriz de estados, progresso e handoff.
