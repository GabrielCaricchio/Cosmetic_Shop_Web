# Visão geral e desenho de implementação

## 1. Objetivo do backend

Entregar uma API para o e-commerce de cosméticos multimarca que permita navegação pública do catálogo, gerenciamento de carrinho de visitante/cliente, checkout autenticado, pagamento Pix, consulta de pedidos e operação administrativa de produtos, estoque e relatórios.

A meta de 50.000 acessos diários é uma meta de dimensionamento, não um número de usuários simultâneos. O desempenho precisa ser medido com cenários de carga representativos; não declarar capacidade apenas com base no número diário.

## 2. Escopo

### Incluído no MVP — FONTE

- Cadastro e autenticação de clientes; autenticação de administradores e RBAC.
- Catálogo paginado e pesquisa por nome com `pg_trgm`.
- Carrinho visitante em Redis e carrinho autenticado persistido em PostgreSQL.
- Mesclagem do carrinho de visitante após autenticação.
- Checkout tradicional e compra direta de produto, exigindo cliente autenticado.
- Validação de preço/estoque no backend e reserva temporária em Redis.
- Pedidos, Pix, webhooks idempotentes, expiração em 30 minutos e reconciliação.
- Gestão administrativa de produtos, imagens, inventário, pedidos e relatórios básicos.
- Redirecionamento de atendimento para WhatsApp.

### Fora do MVP — FONTE

Cartão, boleto, chatbot WhatsApp, notificações por e-mail/WhatsApp, load balancer Nginx, SSR/SSG para SEO, modo escuro e aprimoramentos adicionais de acessibilidade. A exclusão não elimina segurança básica, Argon2, privacidade/LGPD e proteção do tráfego.

## 3. Arquitetura recomendada

**Abordagem escolhida:** rotas finas + casos de uso explícitos + domínio independente + adaptadores de infraestrutura. É a abordagem compatível com a documentação existente e com o diagrama de dependências fornecido.

Alternativas consideradas:

1. **Rotas com regra de negócio e acesso ao banco:** rejeitada. Produz handlers difíceis de testar e viola a arquitetura documentada.
2. **Serviços genéricos por módulo com SQL embutido:** rejeitada. Apenas desloca o acoplamento e torna os limites entre domínio e infraestrutura pouco claros.
3. **Router fino → caso de uso → contratos do domínio → adaptadores:** recomendada. Mantém a API pequena, testes isoláveis e integração externa substituível.

## 4. Responsabilidade de cada camada

| Camada | Responsabilidade | Não pode fazer |
|---|---|---|
| `app/main.py` | Criar FastAPI, lifespan, middleware, handlers globais e incluir routers. | Regras de negócio, consultas SQL. |
| `app/api/routes/` | Declarar método/path/status, receber schemas, aplicar dependencies e chamar caso de uso. | SQL, ORM, Redis, gateway, cálculo comercial. |
| `app/api/schemas/` | Validar entrada e formatar saída HTTP. | Persistência ou regras de domínio. |
| `app/api/dependencies.py` | Obter identidade/permissão e fornecer casos de uso por composição de dependências. | Decidir regras comerciais dentro de cada dependência. |
| `app/application/use_cases/` | Coordenar fluxo, validação de aplicação, transação e chamadas a portas. | Importar FastAPI ou adaptadores concretos. |
| `app/application/dto/` | Tipos internos de entrada/saída dos casos de uso quando necessários. | Tornar-se cópia de schema HTTP/ORM sem necessidade. |
| `app/domain/` | Entidades, invariantes, enums, exceções, interfaces de repositório/serviço. | Importar HTTP, SQLAlchemy, Redis ou gateway. |
| `app/infra/` | Implementar banco, Redis, pagamentos e segurança. | Definir contrato HTTP. |
| `app/core/` | Configurações, logging e composição transversal. | Regras de negócio. |

## 5. Fluxo padrão de uma rota

1. FastAPI resolve dependências de sessão/identidade/permissão e valida path/query/body por Pydantic.
2. O handler converte schema de entrada para DTO/comando e invoca um caso de uso.
3. O caso de uso executa a regra de aplicação e usa entidades/contratos.
4. Adaptadores concretos implementam os contratos usando PostgreSQL, Redis ou gateway.
5. O caso de uso retorna DTO/entidade de saída.
6. A rota constrói o response model e o status HTTP definido no contrato.
7. Exceções conhecidas são convertidas por handlers globais em uma resposta de erro consistente.

As rotas não devem importar `app.infra.database.models`, `AsyncSession` ou cliente Redis diretamente. A composição de dependências pode conhecer adaptadores concretos; o handler não.

## 6. Estratégia de módulos

- `auth.py`: registro/login de clientes, login de administradores e, somente depois da decisão, OAuth Google.
- `products.py`: leitura pública do catálogo, detalhe e busca.
- `cart.py`: leitura e mutação do carrinho de visitante ou cliente autenticado.
- `checkout.py`: início de checkout pelo carrinho ou compra direta.
- `orders.py`: consulta de pedido pelo cliente.
- `payments.py`: criação/consulta de pagamento e webhook.
- `admin.py`: operações administrativas de catálogo, inventário, pedidos e relatórios, protegidas por RBAC.
- `support.py` — PROPOSTA: redirecionamento controlado para WhatsApp, fora da área administrativa.
- `health.py` — PROPOSTA: liveness/readiness para monitoramento e orquestração.

Não criar pastas ou abstrações adicionais sem um requisito que as justifique. A arquitetura original pode ser subdividida quando crescer, desde que a responsabilidade permaneça na camada correta.

## 7. Stack e compatibilidade

- Python 3.14.x é a versão exigida pelo projeto. Na data do pacote, a série 3.14 estava em fase de correções; usar o último patch 3.14 disponível e registrar a versão exata no ambiente/CI.
- FastAPI deve ser instalado numa versão que suporte Python 3.14. Usar Pydantic v2; não iniciar projeto novo com Pydantic v1.
- PostgreSQL + SQLAlchemy 2.0; Redis para carrinho de visitante/cache/reserva temporária.
- Gerenciador de dependências e lockfile devem ser definidos na Sprint 0. Não utilizar dependências sem versão resolvida/lock no ambiente reproduzível.
- Não adotar microserviços, CQRS completo ou Event Sourcing no MVP.

## 8. Regras transversais não negociáveis

- Backend recalcula preço/total; nunca confiar em valores enviados pelo navegador.
- Cliente não acessa pedido de outro cliente.
- Cliente não executa operações administrativas.
- Senhas são armazenadas somente como hash Argon2.
- Webhook exige autenticação/validação específica do gateway e idempotência.
- Nenhum pagamento é considerado aprovado por sinal do frontend.
- Redis não substitui PostgreSQL como fonte durável do estoque.
- Escritas e leituras que exijam consistência imediata usam a primária; catálogo e leituras não críticas podem usar réplica depois de definida a política.
- Falhas entre Redis, PostgreSQL e gateway exigem compensação/reconciliação; não existe rollback ACID distribuído entre eles.
