# Registro de decisões pendentes e ambiguidades

Este arquivo é a fonte única para decisões ainda não fixadas. Antes de uma decisão ser aplicada, registrar responsável, data, decisão e versão do contrato afetada. Nunca transformar uma proposta deste plano em fato sem aprovação.

## Convenção

- **BLOQUEANTE P0:** impede implementar corretamente a parte afetada.
- **ALTA:** precisa ser definida antes de integrar frontend ou produção.
- **MÉDIA:** pode ser prototipada com contrato interno, mas precisa ser decidida antes de expor/fechar MVP.
- **PROPOSTA:** recomendação técnica deste planejamento; não é decisão confirmada.

## Decisões aprovadas pelo responsável — 21/11/2026

As decisões abaixo foram informadas para a execução da Sprint 0. As propostas foram
adotadas onde indicado; itens não listados permanecem pendentes.

| DEC | Decisão aprovada |
|---|---|
| DEC-001 | Versionar a API sob `/api/v1`. |
| DEC-002 | Login/cadastro com Google fora do MVP. |
| DEC-003 | Refresh token persistido com rotação; detalhes de armazenamento e revogação serão definidos na Sprint 1. |
| DEC-004 | Claims `sub`, tipo de principal, `iss`, `aud`, `iat`, `exp` e `jti`. |
| DEC-005 | Criar o administrador inicial por seed/configuração segura; administradores autorizados poderão cadastrar outros administradores. Não haverá cadastro público de administrador. |
| DEC-006 | RBAC explícito, por permissão e negado por padrão; detalhar a matriz na Sprint 1. |
| DEC-007 | Coletar os campos definidos nos requisitos: e-mail e senha. Não inferir telefone, CPF ou endereço. |
| DEC-008 | Usar UUID de ponta a ponta. |
| DEC-009 | Usar o modelo recomendado e incluir todos os campos de produto especificados nos documentos de requisitos. |
| DEC-010 | Preferir arquivamento/exclusão lógica para preservar histórico. |
| DEC-011 | Usar armazenamento externo para imagens, com validação de tipo e tamanho. |
| DEC-014 | Identificar carrinho visitante com token opaco; usar cookie HttpOnly/Secure/SameSite quando o domínio permitir. |
| DEC-015 | Mesclar carrinhos por `product_id`, revalidando produto/quantidade e recalculando valores no servidor. A regra de colisão de quantidades será fechada antes da Sprint 3. |
| DEC-019 | No MVP, o total é somente a soma dos itens; frete, impostos e descontos ficam fora. |
| DEC-020 | Persistir reserva durável no PostgreSQL ligada ao pedido e usar Redis para reserva temporária atômica. |
| DEC-021 | Usar expiração única de 30 minutos, iniciada com a reserva/checkout. |
| DEC-022 | Usar operação atômica no Redis e confirmação condicional no PostgreSQL; falha de dependência deve impedir reserva não confirmada. |
| DEC-023 | Exigir `Idempotency-Key`; mesma chave e payload repetem o resultado, payload diferente gera conflito. |
| DEC-024 | `POST /checkout` cria pedido/reserva; `POST /payments` inicia o pagamento separadamente. |
| DEC-025 | Usar Mercado Pago como gateway Pix. |
| DEC-026 | Validar assinatura sobre o corpo bruto e processar eventos persistidos/idempotentes; consultar o provedor quando necessário para reconciliação. |
| DEC-027 | Manter estados e transições de pedido e pagamento separados. |
| DEC-028 | Pagamento tardio não aprova nem baixa estoque sem disponibilidade confirmada; registrar para reconciliação. |

## Decisões

| ID | Tema / lacuna | Evidência nos documentos | Proposta recomendada | Prioridade |
|---|---|---|---|---|
| DEC-001 | Prefixo e versão HTTP | Exemplos usam `/api/checkout` e `/api/payments/webhook`, sem versão. | Aprovar `/api/v1` antes de integrar React; manter versão no `include_router` central. | BLOQUEANTE P0 |
| DEC-002 | Login Google | RF-01 cita login/cadastro Google no critério, mas arquitetura e sprints não descrevem OAuth, callback, provedor nem contas vinculadas. | Confirmar se entra no MVP. Se sim, especificar provedor, redirect URI, state/nonce, vínculo por e-mail verificado e comportamento para conta existente. Não simular login Google. | BLOQUEANTE P0 para OAuth; cadastro/senha pode avançar |
| DEC-003 | Ciclo de vida JWT | JWT previsto; expiração, refresh, logout/revogação e rotação não estão descritos. | Definir access token de curta duração; decidir refresh token persistido/rotativo ou sessão simples; não criar endpoint refresh/logout sem contrato aprovado. | BLOQUEANTE P0 |
| DEC-004 | Claims/tipos de identidade | Clientes e administradores têm tabelas separadas; RBAC exigido. | Incluir `sub`, tipo de principal (`client`/`administrator`), `iss`, `aud`, `iat`, `exp`, `jti`; validar tipo antes de autorizar. | ALTA |
| DEC-005 | Cadastro de administradores | Há login/admin RBAC, mas não há fluxo de criação/convite. | Sem cadastro público. Definir seed seguro inicial ou processo administrativo controlado fora da API pública. | BLOQUEANTE P0 |
| DEC-006 | Matriz RBAC | RBAC é obrigatório, lista de papéis/permissões não foi fornecida. | Criar matriz explícita de permissões por endpoint; negar por padrão. Definir papéis iniciais (por exemplo, catálogo, estoque, pedidos/relatórios) com o responsável. | BLOQUEANTE P0 |
| DEC-007 | Campos dos clientes | E-mail e senha aparecem; perfil obrigatório, telefone/CPF/endereço não foram completamente especificados. | Não coletar dado pessoal sem necessidade definida. Congelar campos mínimos e finalidade conforme LGPD. | ALTA |
| DEC-008 | IDs e formatos | Tipo de identificador não consta. | Escolher UUID ou inteiro antes de schemas/migrations e manter consistente em path, banco e OpenAPI. UUID é proposta, não requisito. | ALTA |
| DEC-009 | Modelo e estados de produto | Requisitos não definem todos os campos, publicação, disponibilidade, marca, categoria e variantes. | Definir `Product`/`ProductImage` e regras de produto ativo/publicado antes de schemas. Não inventar filtros não acordados. | BLOQUEANTE P0 para catálogo |
| DEC-010 | Exclusão de produto | Sprints mencionam remoção; não dizem exclusão física ou lógica, nem comportamento em pedidos antigos. | Preferir arquivamento/soft delete para preservar histórico; aprovar status e possibilidade de reativação. | ALTA |
| DEC-011 | Imagens | Gerenciamento exigido, armazenamento/provedor, limites, tipos, URLs e exclusão não definidos. | Escolher storage e definir upload seguro (tipo/MIME/tamanho, nome, URL, acesso). Não armazenar binário no PostgreSQL sem decisão. | ALTA |
| DEC-012 | Busca fuzzy | `pg_trgm` + GiST exigidos; threshold, normalização, ordenação, mínimo de caracteres e filtros não descritos. | Começar com busca por nome e threshold/ordenação definidos por teste de relevância; instalar extensão/migration e medir query plan. | ALTA |
| DEC-013 | Paginação/ordenação | Paginação exigida, formato não fixado. | Propor `page` (1-based) e `page_size` default 20, máximo 100; documentar ordenação estável com desempate por ID. Validar com frontend. | ALTA |
| DEC-014 | Identidade do carrinho visitante | Redis exigido; meio de enviar o identificador do visitante não está definido. | Usar token aleatório opaco, não o Redis key. Preferir cookie HttpOnly/Secure/SameSite se domínio permitir; caso contrário decidir header seguro e CORS. | BLOQUEANTE P0 |
| DEC-015 | Mesclagem do carrinho | Associação após login exigida; conflito de produto repetido/limite/preço não definido. | Mesclar por `product_id`; decidir se soma quantidades, toma máximo ou prioriza um carrinho; revalidar ativo/quantidade e nunca confiar em preço antigo. | BLOQUEANTE P0 |
| DEC-016 | Semântica do `POST /cart/items` | “Adicionar” não determina incremento ou substituição para item existente. | Recomendar incremento; `PATCH` define quantidade absoluta. Confirmar limite máximo de itens/quantidade. | ALTA |
| DEC-017 | Carrinho visitante após login | Mesclagem pode ocorrer no login ou numa chamada separada; a documentação não fixa o contrato. | Recomendar mesclagem como caso de uso invocado após autenticação bem-sucedida quando o token de visitante é fornecido. Se frontend precisar, expor endpoint explícito. | ALTA |
| DEC-018 | Checkout direto | Existe compra direta pela página de produto, mas request, interação com carrinho e comportamento em múltiplos cliques não estão definidos. | `POST /checkout/direct` recebe apenas produto/quantidade; preço vem do banco. Definir se limpa/substitui ou ignora o carrinho; recomendação: não modificar carrinho atual. | ALTA |
| DEC-019 | Frete, impostos e descontos | Não há regras completas de entrega/frete, taxas, cupom ou desconto. | Não criar cálculos fictícios. Definir se total é apenas soma dos itens no MVP ou se há outros componentes antes do checkout. | BLOQUEANTE para total final |
| DEC-020 | Fonte/reserva de estoque | Redis faz reserva atômica; PostgreSQL é fonte durável; reserva expira e precisa reconciliar. Não existe desenho completo da persistência da reserva. | Definir registro durável de reserva no PostgreSQL ligado ao pedido e chave de reserva Redis, TTL, estado e reconciliação. Redis isolado não pode ser a única prova durável da reserva. | BLOQUEANTE P0 |
| DEC-021 | Janela de 30 minutos | O documento cita 30 minutos para Pix/reserva, mas o marco inicial e a extensão/reabertura não estão definidos. | Definir um `expires_at` único e regra sobre quando começa (reserva ou criação Pix); alinhar TTL Redis e expiração do gateway. | BLOQUEANTE P0 |
| DEC-022 | Algoritmo de concorrência | Exige Lua/mecanismo atômico e confirmação condicional/transacional no PostgreSQL, sem especificação operacional detalhada. | Projetar script atômico e contrato de reserva; garantir não ultrapassar estoque sob concorrência, Redis indisponível ou perda de chave. Testar corrida real. | BLOQUEANTE P0 |
| DEC-023 | Chave de idempotência | Idempotência do checkout e webhook exigida; cabeçalho, escopo, retenção e replay não definidos. | Usar `Idempotency-Key` em operações de criação; armazenar dono/rota/chave/hash da entrada/resultado; mesma chave+mesmo payload retorna resultado original; payload diferente retorna conflito. | BLOQUEANTE P0 |
| DEC-024 | Fluxo de criação de pagamento | Checkout cria pedido; gateway cria cobrança; não está definido se `POST /checkout` faz tudo ou se pagamento é chamada separada. | Recomendação: `POST /checkout` valida/reserva/cria pedido; `POST /payments` cria Pix para pedido pendente. Validar com frontend. | BLOQUEANTE P0 |
| DEC-025 | Gateway Pix | Mercado Pago, Pagar.me e Adyen são exemplos; nenhum escolhido. | Comparar Pix, webhooks, assinatura, idempotência, consulta de cobrança, sandbox, custos e suporte; escolher um antes do adaptador. | BLOQUEANTE P0 para integração real |
| DEC-026 | Webhook | Provedor, formato, assinatura, política de retry, ID único e IP allowlist não definidos. | Implementar contrato de adapter; validar assinatura com corpo bruto; persistir evento único e processar idempotentemente; confirmar estado com consulta server-to-server em caso de dúvida. | BLOQUEANTE P0 |
| DEC-027 | Estados e transições | Estados possíveis listados; MVP usa `pending`, `approved`, `rejected`, `cancelled`; política exata de transição e separação pedido/pagamento incompleta. | Definir máquinas de estado distintas para pedido e pagamento e matriz de transições permitidas antes do webhook. Não misturar status do pagamento e pedido sem mapeamento. | BLOQUEANTE P0 |
| DEC-028 | Pagamento tardio após expiração | A documentação reconhece o caso, mas não define política comercial (tentar recuperar estoque, reembolsar, revisão manual). | Criar estado de exceção/registro de reconciliação e não marcar como aprovado/baixar estoque sem disponibilidade confirmada. Decidir compensação financeira com responsável. | BLOQUEANTE P0 |
| DEC-029 | Consulta de pedidos do cliente | RF-07 assegura consulta por identificador; frontend pode precisar de lista/histórico. | `GET /orders` é proposta adicional; validar escopo. `GET /orders/{id}` obrigatório. | MÉDIA |
| DEC-030 | Relatórios | “Relatórios básicos” e métricas de conversão aparecem, mas métricas, filtros, período, timezone e agregações não estão definidos. | Definir dicionário de métricas e filtros antes de SQL; usar paginação e limites de período. | ALTA |
| DEC-031 | Réplica de leitura | Primária e réplica desde o início; fallback e lag devem ser monitorados, mas sem limites numéricos. | Criar dependências explícitas `read`/`write`; após escrita ler na primária; fallback para primária só com limite de capacidade e métrica. Definir lag máximo operacional. | ALTA |
| DEC-032 | CORS, cookies e CSRF | React consome API; domínio/origem/cookie não especificados. | Definir origens por ambiente; se autenticação/ID do carrinho usar cookies, revisar SameSite/CSRF; nunca `*` com credenciais. | ALTA |
| DEC-033 | Limites e rate limiting | Segurança geral mencionada; limites por login, cadastro, busca e checkout não especificados. | Definir rate limit em login/registro/webhook/checkout e proteção de abuso; Redis é candidato técnico. | ALTA |
| DEC-034 | Envelope de erros | Não há formato global de erro. | Padronizar `error.code`, `error.message`, `error.details` seguro e `request_id`; nunca retornar traceback ou detalhes sensíveis. | ALTA |
| DEC-035 | Moeda, precisão e timezone | Pix e cenário brasileiro são citados; precisão/moeda/timezone não formalizados. | Usar decimal no domínio/SQL, nunca float para dinheiro; confirmar BRL, escala e política temporal. Persistir timestamps timezone-aware em UTC e converter na apresentação. | ALTA |
| DEC-036 | WhatsApp | RF-09 exige redirecionamento; sprint 8 fala em refinamentos e pode parecer pós-MVP. URL/telefone ainda não fornecidos. | Tratar endpoint básico de redirecionamento configurado como requisito do MVP; refinamentos ficam em P2. Não aceitar URL arbitrária da requisição. | ALTA |
| DEC-037 | Contrato de saúde | Não há endpoints de health definidos. | Adicionar liveness/readiness separados; readiness verifica dependências críticas sem expor detalhes internos. | MÉDIA |

## Decisões ainda pendentes antes dos módulos correspondentes

As decisões aprovadas acima liberam a fundação e os contratos já definidos; os
itens abaixo não bloqueiam a Sprint 0, mas devem ser concluídos antes de expor
os módulos correspondentes:

- DEC-009: confirmar o modelo/campos de produto com base nos requisitos antes da Sprint 2.
- DEC-012/013: validar relevância da busca fuzzy e paginação com testes/frontend.
- DEC-015: fechar a regra de colisão de quantidades antes da Sprint 3.
- DEC-016/017: fechar incremento de itens e momento/endpoint de mesclagem do carrinho.
- DEC-018: confirmar interação do checkout direto com o carrinho.
- DEC-029/030: validar lista de pedidos e métricas dos relatórios.
- DEC-031/032: confirmar política operacional de réplica, origens e CSRF por ambiente.
- DEC-033: definir limites de requisição antes de expor autenticação/checkout.
- DEC-035/036: confirmar moeda/precisão e destino de atendimento antes do checkout/suporte.

DEC-034 (envelope de erros) e DEC-037 (health checks) foram implementadas na
fundação conforme as propostas do pacote. A configuração CORS rejeita `*` e
usa apenas origens explicitamente configuradas.

## Log de aprovação — 21/11/2026

| ID | Decisão aprovada | Responsável | Data | Contrato/documentos atualizados |
|---|---|---|---|---|
| DEC-001 | `/api/v1` | Responsável | 2026-11-21 | Catálogo de rotas |
| DEC-002 | Google fora do MVP | Responsável | 2026-11-21 | Autenticação |
| DEC-003 | Refresh token rotativo | Responsável | 2026-11-21 | Autenticação |
| DEC-004 | Claims aprovadas | Responsável | 2026-11-21 | Autenticação |
| DEC-005 | Seed inicial; admin autorizado pode cadastrar admin | Responsável | 2026-11-21 | Autenticação/Admin |
| DEC-006 | RBAC explícito, default-deny | Responsável | 2026-11-21 | Autorização |
| DEC-007 | E-mail e senha; sem campos pessoais inferidos | Responsável | 2026-11-21 | Cadastro de cliente |
| DEC-008 | UUID | Responsável | 2026-11-21 | API/BD |
| DEC-009 | Campos de produto dos requisitos | Responsável | 2026-11-21 | Catálogo |
| DEC-010 | Arquivamento lógico | Responsável | 2026-11-21 | Catálogo |
| DEC-011 | Storage externo com validações | Responsável | 2026-11-21 | Imagens |
| DEC-014 | Token opaco/cookie seguro quando possível | Responsável | 2026-11-21 | Carrinho |
| DEC-015 | Merge por produto com revalidação | Responsável | 2026-11-21 | Carrinho |
| DEC-019 | Total somente itens | Responsável | 2026-11-21 | Checkout |
| DEC-020 | Reserva durável + Redis atômico | Responsável | 2026-11-21 | Estoque |
| DEC-021 | 30 minutos a partir da reserva/checkout | Responsável | 2026-11-21 | Estoque/Pagamento |
| DEC-022 | Redis atômico + confirmação condicional | Responsável | 2026-11-21 | Estoque |
| DEC-023 | Idempotência por chave e payload | Responsável | 2026-11-21 | Checkout/Pagamento |
| DEC-024 | Checkout e criação de pagamento separados | Responsável | 2026-11-21 | Checkout/Pagamento |
| DEC-025 | Mercado Pago | Responsável | 2026-11-21 | Pagamento |
| DEC-026 | Webhook assinado e idempotente | Responsável | 2026-11-21 | Pagamento |
| DEC-027 | Máquinas de estados separadas | Responsável | 2026-11-21 | Pedido/Pagamento |
| DEC-028 | Pagamento tardio vai para reconciliação | Responsável | 2026-11-21 | Pagamento |
