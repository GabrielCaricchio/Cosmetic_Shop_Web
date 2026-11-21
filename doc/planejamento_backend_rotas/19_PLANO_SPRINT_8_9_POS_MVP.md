# Sprints 8 e 9 — refinamentos e pós-MVP

Este documento existe para impedir que funcionalidades futuras sejam misturadas ao MVP. Não iniciar estas tarefas antes do fluxo de compra P0 e dos gates P1 serem aprovados.

## Sprint 8 — P2: refinamentos de experiência e suporte

**Fonte:** Planejamento de Sprints, página 3; a maior parte dos itens é frontend. O backend só recebe mudanças quando houver necessidade contratual comprovada.

- [ ] Refinar respostas de estados de pedidos/pagamentos para clareza do cliente sem expor estado interno do gateway.
- [ ] Refinar transição para atendimento WhatsApp; não alterar a regra de destino configurado no servidor.
- [ ] Ajustar endpoints somente quando uma necessidade de UX for aprovada e documentada.
- [ ] Manter compatibilidade retroativa do contrato ou criar versão nova quando houver breaking change.
- [ ] Adicionar testes de regressão para os fluxos alterados.

**Não inclui:** modo escuro, recursos adicionais de acessibilidade que ficaram fora do escopo, chatbot ou notificações.

## Sprint 9 — P3: itens explicitamente adiados

| Item | Situação | Condição para iniciar |
|---|---|---|
| Load balancer Nginx | Fora do MVP | Necessidade operacional validada e plano de implantação. |
| Chatbot WhatsApp | Fora do MVP | Escopo de atendimento, provedor, privacidade e integração aprovados. |
| Notificações e-mail/WhatsApp | Fora do MVP | Templates, consentimento, eventos, retries e provedor definidos. |
| Cartão de crédito | Fora do MVP | Provedor, PCI/escopo de dados, webhooks e política de chargeback avaliados. |
| Boleto | Fora do MVP | Gateway, vencimento, baixa, cancelamento e conciliação definidos. |
| Melhorias adicionais de acessibilidade/modo escuro | Fora do MVP | Priorização e critérios definidos pelo produto/frontend. |
| SSR/SSG/SEO | Fora do escopo backend atual | Arquitetura frontend e objetivos SEO aprovados. |
| AES-256 adicional em repouso | Fora do MVP atual | Análise de risco, gestão de chaves e requisito formal. |

### Regras para não antecipar P3

- Não criar interfaces vazias nem campos especulativos no MVP “para o futuro”.
- Manter o gateway atrás de contrato Pix para permitir evolução, mas não implementar cartão/boleto agora.
- Não introduzir microserviços, Event Sourcing ou CQRS completo sem necessidade comprovada.
- Toda funcionalidade P3 exige novo requisito, análise de impacto, plano específico e gates próprios.
