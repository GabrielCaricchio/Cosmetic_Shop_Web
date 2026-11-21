# Sprint 7 — Qualidade, segurança, observabilidade e desempenho

**Goal:** validar o fluxo de compra completo e os requisitos não funcionais sem deixar segurança/desempenho somente para a etapa final.  
**Architecture:** testes por camada e integração real das dependências; métricas/logs estruturados nos limites da aplicação.  
**Tech Stack:** Python 3.14, FastAPI, PostgreSQL, Redis, gateway sandbox, pytest e ferramentas de análise estática.  
**Spec:** RNF-01 a RNF-08; Sprint 7 e recomendação transversal da página 5 do planejamento de sprints.

## Regra de execução

Qualidade, LGPD e desempenho começam na Sprint 0. Esta sprint concentra regressão integrada e validação final, não inaugura os testes.

## Tarefas

### TASK-QA-01 — Testes unitários

- [ ] Domínio: invariantes de produto/carrinho/pedido/pagamento e transições.
- [ ] Application: casos de uso com ports/fakes; testar compensações.
- [ ] Não usar banco/Redis real em testes unitários.
- [ ] Cobrir condições de erro e entradas de limite, não apenas caminho feliz.

### TASK-QA-02 — Testes de integração

- [ ] PostgreSQL: migrations, constraints, transações, locking e repositórios.
- [ ] Redis: TTL, scripts atômicos, expiração, falhas, merge/carrinho e reconciliação.
- [ ] API: auth, schemas, status, dependências, RBAC, ownership e envelope de erro.
- [ ] Gateway: fake determinístico e sandbox real; nunca depender de sandbox no teste unitário/CI rápido.
- [ ] Verificar compatibilidade de schema OpenAPI e endpoints consumidos pelo React.

### TASK-QA-03 — Fluxo E2E MVP

Executar o roteiro integral definido no planejamento de sprints:

1. visitante consulta catálogo;
2. visitante pesquisa produto;
3. visitante adiciona ao carrinho;
4. usuário cria conta/autentica;
5. carrinho visitante é mesclado conforme política;
6. checkout autenticado valida preço/estoque;
7. pedido é criado e reserva é registrada;
8. cobrança Pix é criada;
9. gateway envia webhook assinado;
10. pedido/pagamento são aprovados e estoque é baixado uma única vez;
11. cliente consulta o próprio pedido;
12. outro cliente não consegue consultar esse pedido;
13. administrador autorizado consulta relatório/inventário.

- [ ] Testar falhas/retentativas em cada fronteira.
- [ ] Registrar evidência, dados de teste e resultado.

### TASK-QA-04 — Segurança e LGPD

- [ ] Verificar autorização e IDOR em todos os recursos identificados por ID.
- [ ] Rate limit e proteção contra brute force em endpoints de autenticação.
- [ ] Validar CORS, cookies, CSRF quando aplicável, headers e TLS na implantação.
- [ ] Validar tamanho/tipo de payload, paginação, filtros e uploads de imagem.
- [ ] Garantir que logs não contenham senha, token, QR/copia-e-cola completo, assinatura, DSN ou dados pessoais excessivos.
- [ ] Definir retenção e minimização para dados de clientes, pedidos, eventos e logs.
- [ ] Testar autorização negativa e inputs malformados.
- [ ] Revisar secrets e configurações por ambiente.

### TASK-QA-05 — Observabilidade

- [ ] Logs estruturados com timestamp, nível, request_id, rota nomeada, status, latência e resultado sem dados sensíveis.
- [ ] Métricas: request count/latency/error rate; pool do banco; tempo de queries; lag réplica; Redis errors/latency; reservas abertas/expiradas; webhook duplicado/falho; gateway timeout.
- [ ] Separar readiness e liveness.
- [ ] Definir alertas e limiares com a equipe de operação; não inventar SLO não aprovado.

### TASK-QA-06 — Desempenho

- [ ] Definir cenários de uso, distribuição de leitura/escrita, concorrência e duração do pico.
- [ ] Traduzir a meta de 50.000 acessos diários em taxa média e pico de teste usando dados reais/hipóteses aprovadas.
- [ ] Definir SLO de latência (p50/p95/p99), taxa de erro e saturação antes de declarar aprovação.
- [ ] Testar catálogo, busca fuzzy, carrinho, login, checkout e webhooks separadamente e em conjunto.
- [ ] Medir pool, queries N+1, índice `pg_trgm`, Redis, CPU/memória e conexões.
- [ ] Não usar um benchmark isolado como prova de 50.000 acessos diários.

### TASK-QA-07 — Gate final

- [ ] `ruff check .`
- [ ] `ruff format --check .`
- [ ] type checker escolhido pela equipe, sem erros bloqueantes.
- [ ] `pytest -q` com cobertura mínima aprovada pela equipe.
- [ ] migrations atualizadas e verificadas num banco limpo.
- [ ] Testes de integração e E2E passam.
- [ ] Teste concorrente não encontra overselling.
- [ ] Teste idempotente não duplica pedido/pagamento/baixa.
- [ ] Teste de segurança de permissões e ownership passa.
- [ ] Relatório de carga compara métricas com os SLOs aprovados.
- [ ] Aprovação do contrato frontend/backend registrada.
- [ ] Atualizar progresso/handoff e registrar limitações restantes.

**Entrega:** versão candidata ao lançamento com evidência de qualidade, segurança, consistência e desempenho.
