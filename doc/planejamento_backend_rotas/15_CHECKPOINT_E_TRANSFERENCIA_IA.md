# Checkpoint e transferência de trabalho entre IAs

Este arquivo evita perda de contexto quando uma sessão termina, o limite de tokens se aproxima ou outra IA assume a tarefa.

## 1. Regra operacional

Uma IA deve executar uma tarefa pequena e identificada. Não iniciar a tarefa seguinte sem terminar testes, revisar diff e registrar estado. Nunca dizer que algo está pronto sem executar os comandos de verificação e guardar a saída/resumo.

## 2. Arquivos que a próxima IA deve ler

Sempre:

1. `00_LEIA_PRIMEIRO.md`
2. `PROGRESSO.md`
3. `HANDOFF_IA.md`
4. `02_DECISOES_PENDENTES.md` apenas nos IDs citados pelo handoff
5. O plano da sprint atual
6. `03_CATALOGO_DE_ROTAS.md` e `04_MAPA_DE_ARQUIVOS.md` somente se a tarefa afetar rotas/arquitetura
7. `13_TESTES_E_GATES.md` para critérios de teste

Não ler todo o pacote nem todo o histórico, a menos que o handoff diga exatamente qual informação falta.

## 3. Template de checkpoint por tarefa

Copiar e preencher em `PROGRESSO.md`:

```markdown
## Checkpoint — [data/hora e timezone]
- TASK-ID:
- Sprint:
- Estado: NÃO_INICIADA | EM_ANDAMENTO | BLOQUEADA | CONCLUÍDA
- Objetivo exato:
- Decisões aprovadas relevantes (IDs):
- Arquivos criados/alterados:
- Interfaces públicas criadas/alteradas:
- Testes adicionados:
- Comandos executados:
- Resultado real de cada comando:
- Falhas conhecidas:
- Dívida técnica registrada:
- Próxima ação única:
- Bloqueios/perguntas ao responsável:
- Commit/hash (se existir):
```

## 4. Protocolo ao perceber que o contexto está acabando

1. Parar de abrir novos arquivos/tarefas.
2. Terminar a menor alteração segura; se não for possível, deixar o código em estado identificável e explicar o que falta.
3. Executar os testes que cabem no estado atual. Não esconder teste que não foi executado.
4. Revisar `git diff --stat` e `git diff`; identificar mudanças incompletas.
5. Atualizar `PROGRESSO.md` e `HANDOFF_IA.md`.
6. Informar exatamente o próximo `TASK-ID`, os arquivos de leitura necessários e o comando que deve rodar primeiro.
7. Não duplicar trabalho já concluído; não assumir que um arquivo foi testado porque outra IA disse que foi.

## 5. Formato de handoff

```markdown
# Handoff atual
- Projeto:
- Data:
- Sprint/TASK-ID atual:
- Estado:
- Último checkpoint:
- Última verificação executada (comando + resultado):
- Último commit:

## Contexto mínimo
[No máximo 10 linhas: decisões e contratos realmente necessários para retomar.]

## Alterações confirmadas
- [arquivo] — [o que mudou]

## Não concluído
- [item específico]

## Bloqueios
- [DEC-ID + pergunta objetiva + impacto]

## Próximo passo único
[Uma única ação concreta e seu critério de conclusão.]

## Arquivos que a próxima IA deve ler
- [lista curta]
```

## 6. Estados aceitos

- `NÃO_INICIADA`: nenhuma modificação foi feita.
- `EM_ANDAMENTO`: há alterações, mas critérios não foram atendidos.
- `BLOQUEADA`: existe decisão/acesso/ambiente indispensável ausente.
- `CONCLUÍDA`: testes previstos foram executados e passaram, diff revisado e evidência registrada.
- `NÃO_APLICÁVEL`: tarefa cancelada/adiada com decisão registrada.

## 7. Como evitar consumo desnecessário de tokens

- Não colar novamente o documento de requisitos inteiro em cada prompt.
- Usar IDs (`RF-05`, `DEC-020`, `TASK-CHK-03`) em vez de repetir explicações.
- Passar apenas assinatura/interface da tarefa anterior, não o arquivo inteiro, se ela já estiver no código.
- Pedir para a IA primeiro resumir o que entendeu em até 8 linhas e listar arquivos que pretende tocar; corrigir escopo antes de codar se necessário.
- Uma rota/tarefa por vez; evitar “implemente todo o backend”.
- Proibir refatoração fora do escopo da tarefa, salvo bloqueio comprovado.
- Fazer commits pequenos com mensagem contendo `TASK-ID`.
- Se faltar contexto, procurar neste pacote e no código; não preencher lacunas por criatividade.

## 8. Estado inicial deste pacote

O pacote contém planos, não código implementado. A primeira tarefa recomendada é `TASK-S0-01` (aprovar o contrato mínimo e resolver bloqueios P0). Nenhum teste de aplicação foi executado porque o código-fonte do backend não foi fornecido neste pedido.
