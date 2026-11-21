# Sprint 6 — Administração, inventário, relatórios e suporte

**Goal:** disponibilizar operações de administração protegidas por RBAC para acompanhar pedidos, catálogo, estoque e relatórios, além do redirecionamento básico de suporte.  
**Architecture:** endpoints agrupados em `admin.py`; regras e agregações em casos de uso; queries/reporting em repositórios.  
**Tech Stack:** Python 3.14, FastAPI, PostgreSQL/SQLAlchemy 2.0, Redis quando necessário.  
**Spec:** RF-08, RF-09 e Sprint 6; DEC-006, DEC-030 e DEC-036.

## Tarefas

### TASK-ADM-01 — Aprovar matriz RBAC por endpoint

- [ ] Definir papéis e permissões por recurso (catálogo, inventário, pedidos, relatórios).
- [ ] Mapear cada `GET/POST/PATCH/DELETE /admin/...` para uma permissão nomeada.
- [ ] Definir segregação de funções se um administrador puder visualizar sem poder editar.
- [ ] Definir mecanismo seguro de provisionamento/revogação de administradores.
- [ ] Testar negar por padrão e registrar auditoria de alterações sensíveis.

### TASK-ADM-02 — Operação administrativa de catálogo

- [ ] Finalizar endpoints de catálogo previstos na Sprint 2.
- [ ] Garantir que operações de preço/imagem usam schemas e casos de uso próprios.
- [ ] Proteger todos os métodos por permissão específica.
- [ ] Preservar snapshot de preço em pedidos antigos após alteração do preço do produto.

### TASK-ADM-03 — Ajuste de inventário e trilha de movimentação

- [ ] Definir modelo de movimento: produto, delta, saldo anterior/novo, motivo, ator, timestamp e referência.
- [ ] Criar caso de uso de ajuste que valida estoque nunca negativo.
- [ ] Criar `POST /admin/inventory/adjustments` e `GET /admin/inventory/movements`.
- [ ] Proibir atualização silenciosa do saldo sem registro de movimento.
- [ ] Definir concorrência entre ajuste manual e checkout/reserva.
- [ ] Testar dois ajustes concorrentes e impacto sobre estoque reservado.

### TASK-ADM-04 — Consulta administrativa de pedidos

- [ ] `GET /admin/orders` com paginação e filtros acordados.
- [ ] `GET /admin/orders/{order_id}` com detalhes necessários para suporte/operação.
- [ ] Restringir dados pessoais ao mínimo necessário e permissão apropriada.
- [ ] Não permitir alteração manual de status financeiro por endpoint genérico.

### TASK-ADM-05 — Relatórios

- [ ] Definir dicionário de vendas, movimentações e conversão; fórmula de cada métrica.
- [ ] Definir intervalo de data, timezone, filtro, granularidade, paginação e limite máximo de período.
- [ ] Criar caso de uso para cada relatório; evitar SQL de agregação dentro de rota.
- [ ] Escolher primária/réplica conforme consistência e carga; registrar atraso de réplica.
- [ ] Testar datas invertidas, intervalos vazios, limite de período, permissão e agregações de referência.

### TASK-ADM-06 — Atendimento WhatsApp

- [ ] Obter URL/número de atendimento em configuração, não no query param controlado pelo usuário.
- [ ] Implementar `GET /support/whatsapp` com redirect `302/307` conforme decisão HTTP.
- [ ] Rejeitar configuração inválida; não gerar open redirect.
- [ ] Não implementar chatbot nem notificações — são P3.
- [ ] Testar configuração ausente, URL inválida e tentativa de destino arbitrário.

## Gates de saída

- [ ] Todas as rotas admin estão cobertas pela matriz RBAC.
- [ ] Ajustes de estoque geram histórico auditável.
- [ ] Relatórios usam métricas formalmente definidas.
- [ ] Endpoint de suporte só redireciona para URL confiável.
- [ ] `pytest tests/integration/api/test_admin_routes.py tests/integration/api/test_support_routes.py -q` passa.
- [ ] Atualizar OpenAPI, `PROGRESSO.md` e `HANDOFF_IA.md`.
