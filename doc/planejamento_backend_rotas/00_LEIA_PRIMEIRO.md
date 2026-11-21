# Planejamento do backend e das rotas — leia primeiro

**Projeto:** E-commerce para revendedoras de cosméticos  
**Escopo:** MVP  
**Stack definida:** Python 3.14, FastAPI, PostgreSQL, SQLAlchemy 2.0 e Redis  
**Arquitetura:** monólito modular, Clean Architecture  
**Data do pacote:** 21/11/2026  
**Estado:** planejamento; nenhuma implementação é declarada como concluída.

## Objetivo deste pacote

Transformar a documentação de arquitetura, requisitos e sprints em um roteiro implementável para o backend, com foco especial na camada HTTP (`app/api/routes`), nos contratos da API, na montagem das dependências e na ligação correta com os casos de uso. O pacote também cobre as partes de backend que as rotas exigem para funcionar corretamente: autenticação, repositórios, Redis, reserva de estoque, pagamento, autorização, observabilidade e testes.

## Regra principal de arquitetura

```text
Frontend → FastAPI Router → Schema HTTP → Caso de uso → Domínio/contratos
                                               ↑             ↓
                                      composição de DI ← Infraestrutura
```

- A rota valida e traduz HTTP; não contém regra de negócio, SQL, transação ou integração com gateway.
- A camada `application` coordena casos de uso e transações da aplicação.
- `domain` contém entidades, invariantes, enums, exceções e interfaces; não importa FastAPI, SQLAlchemy, Redis ou gateway.
- `infra` implementa interfaces: PostgreSQL/SQLAlchemy, Redis, gateway e segurança.
- `api/schemas`, entidades de domínio e modelos ORM são tipos diferentes. Não os reutilizar como se fossem equivalentes.
- Dependências concretas são montadas na composição de dependências; handlers recebem casos de uso prontos.

## Como uma IA deve usar estes arquivos

1. Leia somente este arquivo, `01_VISAO_GERAL_E_ARQUITETURA.md`, `02_DECISOES_PENDENTES.md` e o arquivo da sprint/tarefa atual.
2. Abra `03_CATALOGO_DE_ROTAS.md` quando a tarefa tocar em endpoints ou contratos HTTP.
3. Abra `04_MAPA_DE_ARQUIVOS.md` quando a tarefa tocar em estrutura, importações ou dependências.
4. Abra `13_TESTES_E_GATES.md` para os testes e critérios da tarefa.
5. Consulte `14_RASTREABILIDADE.md` para descobrir o requisito de origem.
6. Não releia todos os documentos a cada tarefa. Não altere outros módulos por conveniência.
7. Execute uma única tarefa identificada por `TASK-ID` por vez. Termine com testes, revisão do diff e atualização de `PROGRESSO.md` e `HANDOFF_IA.md`.

**Não inventar decisões:** quando o plano marcar um assunto como `PENDENTE`, não escolha silenciosamente. Registre a pergunta, apresente a proposta deste pacote e aguarde decisão do responsável. Se a tarefa puder avançar sem essa decisão, implemente apenas a parte não bloqueada.

## Marcadores usados

| Marcador | Significado |
|---|---|
| `FONTE` | Definido explicitamente nos documentos fornecidos. |
| `PROPOSTA` | Decisão técnica recomendada neste planejamento; precisa ser ratificada antes de virar contrato externo. |
| `PENDENTE-BLOQUEANTE` | A implementação não deve presumir uma resposta. |
| `FORA-MVP` | Explicitamente adiado para depois do MVP. |
| `VALIDAR` | Requer confirmação com frontend, produto, infraestrutura ou gateway. |

## Ordem de execução sugerida

| Ordem | Sprint | Resultado | Prioridade |
|---:|---|---|---|
| 0 | Fundação da API | Aplicação, composição de dependências, contrato HTTP, health checks e OpenAPI. | P0 |
| 1 | Autenticação | Cadastro/login de cliente, login administrativo, JWT, Argon2 e RBAC. | P0 |
| 2 | Catálogo | Consulta, detalhe, paginação, pesquisa fuzzy e escrita administrativa de produtos. | P0 |
| 3 | Carrinho | Carrinho Redis para visitante, PostgreSQL para cliente e mesclagem. | P0 |
| 4 | Checkout/estoque | Checkout autenticado, compra direta, pedido, reserva e idempotência. | P0 |
| 5 | Pix | Gateway, cobrança, consulta, webhook, idempotência e reconciliação. | P0 |
| 6 | Administração | Pedidos administrativos, inventário e relatórios; rota mínima de WhatsApp. | P1 |
| 7 | Qualidade | Segurança, integração, fluxo E2E, desempenho, LGPD e observabilidade. | P1 |
| 8 | Refinamentos | Melhorias de suporte/experiência sem ampliar escopo indevidamente. | P2 |
| 9 | Pós-MVP | Cartão, boleto, chatbot, notificações, SSR/SSG, etc. | P3 |

## Antes de codificar

Leia `02_DECISOES_PENDENTES.md`. Existem decisões P0 que afetam contrato e consistência: prefixo/versionamento da API, Google OAuth, identidade do carrinho visitante, semântica da mesclagem, modelo durável de reserva de estoque, fluxo checkout/pagamento, gateway Pix e transições de estados. O plano apresenta recomendações, mas não as transforma em requisitos aprovados.

## Definition of Done global

Uma tarefa só está concluída quando:

- os critérios de aceite da tarefa foram verificados;
- testes relevantes foram executados e seus resultados foram registrados;
- `ruff check .`, `ruff format --check .` e `pytest` aplicáveis foram executados;
- nenhum handler contém SQL, regra de negócio ou chamada direta a Redis/gateway;
- contratos OpenAPI e exemplos foram atualizados quando a API mudou;
- não há segredo, token, senha, payload pessoal ou dado de pagamento em logs;
- o diff foi revisado e não contém alterações não solicitadas;
- `PROGRESSO.md` e `HANDOFF_IA.md` foram atualizados com próximo passo e bloqueios.

## Referências de origem

- `documentacao_arquitetura_ecommerce.pdf`: arquitetura, decisões e diretórios, principalmente páginas 1–7.
- `EngenhariaDeRequisitosEcommerce.pdf`: RF-01 a RF-09, RNF-01 a RNF-08, checkout/pagamento, falhas e sprints, páginas 1–23.
- `planejamento_sprints_ecommerce.pdf`: priorização P0–P3, dependências e fluxo mínimo de compra, páginas 1–5.
- `arquitetura.jpeg` e `representacao_arquitetural.jpeg`: árvore de diretórios e diagrama de dependências entre API, aplicação, domínio e infraestrutura.

As propostas deste pacote estão separadas das regras explicitamente constantes dessas fontes.
