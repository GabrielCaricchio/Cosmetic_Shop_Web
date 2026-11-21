# Checklist geral de execução

## Preparação

- [ ] Criar branch de trabalho e confirmar repositório backend.
- [ ] Confirmar Python 3.14.x e gerenciador/lockfile.
- [ ] Executar testes já existentes antes de alterar código e registrar baseline.
- [ ] Confirmar integração local PostgreSQL e Redis.
- [ ] Aprovar contrato API com frontend.
- [ ] Resolver decisões P0 em `02_DECISOES_PENDENTES.md`.

## Fundação e convenções

- [ ] FastAPI app + lifespan.
- [ ] Routers registrados e versionamento escolhido.
- [ ] Dependências de sessão/Use Cases montadas.
- [ ] Tratamento de erros uniforme.
- [ ] Health live/ready.
- [ ] OpenAPI gerado e versionado.
- [ ] Lint/format/type-check/teste em CI.

## Autenticação

- [ ] `clients` e `administrators` separados.
- [ ] Argon2 em senha.
- [ ] JWT com claims/tipo/expiração aprovados.
- [ ] RBAC por endpoint.
- [ ] Provisionamento admin seguro.
- [ ] Google OAuth implementado apenas se aprovado.

## Catálogo

- [ ] Campos e status de produto aprovados.
- [ ] Listagem e detalhe públicos.
- [ ] Paginação estável.
- [ ] `pg_trgm` e GiST configurados.
- [ ] CRUD admin protegido.
- [ ] Política de imagens aprovada e validada.

## Carrinho

- [ ] Identificador visitante seguro.
- [ ] CRUD visitante Redis.
- [ ] CRUD cliente PostgreSQL.
- [ ] Mesclagem após login.
- [ ] Política de conflito aprovada.
- [ ] Redis indisponível/expirado testado.

## Checkout, estoque e pedidos

- [ ] Compra exige login.
- [ ] Checkout carrinho e direto.
- [ ] Valores recalculados no backend.
- [ ] Snapshot de preço/itens em pedido.
- [ ] Reserva Redis atômica.
- [ ] Reserva durável/reconciliação definidas.
- [ ] Idempotência por chave.
- [ ] Teste da última unidade concorrente.

## Pix

- [ ] Gateway escolhido.
- [ ] Adapter/contrato implementado.
- [ ] Cobrança Pix gera QR Code/copia-e-cola.
- [ ] Expiração 30 minutos alinhada.
- [ ] Webhook autenticado e idempotente.
- [ ] Timeout e retry sem cobrança duplicada.
- [ ] Late payment reconciliado.

## Administração e qualidade

- [ ] Pedidos admin.
- [ ] Ajustes/movimentações de estoque auditáveis.
- [ ] Relatórios com fórmulas/intervalos definidos.
- [ ] WhatsApp redirect básico.
- [ ] E2E de compra completa.
- [ ] Segurança/LGPD revisadas.
- [ ] Métricas/logs/alertas.
- [ ] Carga e SLOs definidos e medidos.
- [ ] Release gate aprovado.

## Critério final do MVP

O MVP só é considerado funcional quando o fluxo mínimo de compra completo está integrado: catálogo público → pesquisa → carrinho → login → checkout autenticado → reserva → pedido → cobrança Pix → webhook validado → confirmação de pedido e estoque → consulta do pedido pelo titular. A operação admin e requisitos de segurança/qualidade precisam estar validados para liberar produção.
