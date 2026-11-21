# Prompts operacionais curtos para usar com outra IA

Use um prompt por tarefa. Substitua os campos entre colchetes. O objetivo é transferir apenas o contexto necessário e reduzir retrabalho.

## 1. Iniciar uma tarefa

```text
Você vai executar somente [TASK-ID] do pacote de planejamento.

Leia nesta ordem: 00_LEIA_PRIMEIRO.md, PROGRESSO.md, HANDOFF_IA.md,
o plano da sprint [N] e apenas as decisões DEC-[IDs] citadas nele.
Leia 03_CATALOGO_DE_ROTAS.md e 04_MAPA_DE_ARQUIVOS.md somente se afetarem a tarefa.

Regras:
- Preserve a arquitetura Clean Architecture já definida.
- Não implemente regra de negócio em router.
- Não importe FastAPI/SQLAlchemy/Redis/gateway para domain/application.
- Não invente resposta para decisão PENDENTE-BLOQUEANTE.
- Não modifique arquivos fora do escopo sem justificar antes.
- Siga TDD: escreva teste, confirme falha, implemente o mínimo, confirme sucesso.
- Não marque tarefa concluída sem executar os gates.

Antes de editar, responda em até 8 linhas: objetivo, arquivos que pretende alterar,
interfaces de entrada/saída e decisões que podem bloquear. Depois execute apenas essa tarefa.
Ao terminar, atualize PROGRESSO.md e HANDOFF_IA.md com evidências reais.
```

## 2. Implementar uma rota específica

```text
Implemente somente [METHOD PATH] de acordo com 03_CATALOGO_DE_ROTAS.md,
[TASK-ID] e o schema aprovado.
A rota deve validar/serializar HTTP, aplicar dependencies e chamar [NOME_DO_CASO_DE_USO].
Não deve acessar banco, Redis, gateway, ORM nem conter regra de negócio.
Adicione testes para sucesso, erro de validação, ausência de autenticação/autorização,
ownership (quando aplicável) e falha esperada de dependência.
Atualize OpenAPI e handoff. Não altere outras rotas.
```

## 3. Revisar uma tarefa

```text
Faça revisão técnica somente do diff da tarefa [TASK-ID].
Compare com 00_LEIA_PRIMEIRO.md, as decisões DEC-[IDs], o contrato de rotas e os critérios do plano.
Procure principalmente: regra de negócio em router, SQL/ORM vazado, imports contra a direção
arquitetural, falta de ownership/RBAC, segredo em logs/respostas, idempotência incompleta,
transação/compensação ausente e testes que não exercitam falhas.
Classifique cada achado como BLOQUEADOR, IMPORTANTE ou SUGESTÃO e cite arquivo/linha.
Não faça refatoração nem altere código durante a revisão.
```

## 4. Retomar após limite de tokens/sessão

```text
Retome o trabalho a partir de HANDOFF_IA.md e PROGRESSO.md.
Não repita tarefas concluídas. Leia somente os documentos citados no handoff.
Primeiro confirme o estado do working tree e execute novamente o último comando de verificação
registrado. Se o resultado divergir, investigue antes de continuar.
Depois execute apenas o próximo passo único descrito no handoff.
Ao final, atualize os dois arquivos de estado com resultado e próximo TASK-ID.
```

## 5. Tratar uma decisão ambígua

```text
Analise somente DEC-[ID] em 02_DECISOES_PENDENTES.md e os requisitos/fontes que ela cita.
Não implemente ainda. Apresente: o que a fonte realmente exige, o que está ausente,
2 alternativas viáveis, impacto em API/frontend/banco/testes e sua recomendação.
Marque claramente o que é requisito e o que é proposta. Aguarde aprovação antes de alterar contrato.
```

## 6. Prompt para agente de baixa capacidade/contexto curto

```text
Tarefa única: [TASK-ID]. Não faça tarefas adicionais.
Documentos permitidos: [lista exata de 2 a 5 arquivos].
Arquivos de código permitidos: [lista exata].
Critério de aceite: [copiar 2 a 5 verificações objetivas].

Trabalhe em passos pequenos. Não invente decisões. Não refatore globalmente.
Se algo estiver ambíguo, pare a parte afetada e registre DEC-ID/pergunta; continue somente
as subtarefas independentes. Execute testes e reporte comandos + resultados. Atualize handoff.
```
