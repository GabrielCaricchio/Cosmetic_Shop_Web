# Pacote de planejamento — backend e rotas FastAPI

Comece em **`00_LEIA_PRIMEIRO.md`**.

| Arquivo | Finalidade |
|---|---|
| `00_LEIA_PRIMEIRO.md` | Instrução rápida para pessoas e agentes; arquitetura e ordem de leitura. |
| `01_VISAO_GERAL_E_ARQUITETURA.md` | Escopo, camadas, fluxo e decisões arquiteturais. |
| `02_DECISOES_PENDENTES.md` | Registro único das ambiguidades e bloqueios. |
| `03_CATALOGO_DE_ROTAS.md` | Proposta de endpoints, métodos, acessos, entradas e respostas. |
| `04_MAPA_DE_ARQUIVOS.md` | Estrutura-alvo, responsabilidades, composição de dependências e testes. |
| `05_PLANO_SPRINT_0_FUNDACAO_API.md` | Fundação FastAPI, contrato e infraestrutura da interface HTTP. |
| `06_PLANO_SPRINT_1_AUTENTICACAO_RBAC.md` | Clientes, administradores, Argon2, JWT e permissões. |
| `07_PLANO_SPRINT_2_CATALOGO.md` | Catálogo, pg_trgm, CRUD e imagens. |
| `08_PLANO_SPRINT_3_CARRINHO.md` | Carrinhos Redis/PostgreSQL e mesclagem. |
| `09_PLANO_SPRINT_4_CHECKOUT_ESTOQUE.md` | Checkout, pedidos, reserva e idempotência. |
| `10_PLANO_SPRINT_5_PAGAMENTOS_PIX.md` | Gateway, cobrança Pix, webhooks e reconciliação. |
| `11_PLANO_SPRINT_6_ADMIN_SUPORTE.md` | Administração, inventário, relatórios e WhatsApp. |
| `12_PLANO_SPRINT_7_QUALIDADE.md` | Qualidade, segurança, observabilidade e desempenho. |
| `13_TESTES_E_GATES.md` | Matriz de testes e critérios de bloqueio/liberação. |
| `14_RASTREABILIDADE.md` | RF/RNF → rotas → casos de uso → testes. |
| `15_CHECKPOINT_E_TRANSFERENCIA_IA.md` | Protocolo para continuar com outra IA sem reler tudo. |
| `16_PROMPTS_PARA_IA.md` | Prompts curtos para executar, revisar, retomar e decidir. |
| `17_PROXIMOS_PASSOS_E_CHECKLIST.md` | Checklist ponta a ponta. |
| `18_REFERENCIAS_TECNICAS.md` | Fontes do projeto e referências técnicas atuais. |
| `19_PLANO_SPRINT_8_9_POS_MVP.md` | Delimitação dos refinamentos e itens pós-MVP. |
| `PROGRESSO.md` | Estado inicial e quadro de sprints. |
| `HANDOFF_IA.md` | Primeiro handoff pronto para retomada. |

## Como usar

1. Aprovar decisões P0 em `02_DECISOES_PENDENTES.md`.
2. Congelar `03_CATALOGO_DE_ROTAS.md` com o frontend.
3. Executar uma `TASK-ID` por vez.
4. Atualizar `PROGRESSO.md` e `HANDOFF_IA.md` no fim de cada tarefa/sessão.

**Importante:** as rotas marcadas como proposta não são contratos aprovados. O pacote é planejamento, não implementação de backend.
