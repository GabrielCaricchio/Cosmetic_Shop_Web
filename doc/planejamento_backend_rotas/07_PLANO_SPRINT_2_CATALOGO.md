# Sprint 2 — Catálogo, busca e administração de produtos

**Goal:** expor catálogo público paginado e pesquisa por similaridade, além de permitir administração segura de produtos.  
**Architecture:** `products.py` para leitura pública; mutações ficam em `admin.py`; casos de uso encapsulam regras e contratos.  
**Tech Stack:** Python 3.14, FastAPI, Pydantic v2, PostgreSQL, SQLAlchemy 2.0, extensão `pg_trgm` + índice GiST.  
**Spec:** RF-03 e RF-08; `DEC-008` a `DEC-013`.

## Pré-condições

- Definir IDs, campos obrigatórios, estado/publicação de produto, preço/moeda e comportamento de exclusão.
- Definir política de armazenamento de imagens antes de implementar upload real.
- Confirmar paginação e comportamento de busca com frontend.

## Tarefas

### TASK-CAT-01 — Fechar contrato de produto

- [ ] Definir campos públicos e administrativos, obrigatoriedade e tamanho máximo.
- [ ] Definir representação de preço em decimal, moeda e serialização.
- [ ] Definir status `active/published` ou equivalente e o que aparece para visitante.
- [ ] Definir se variantes, marca, categoria, SKU e descrição longa entram no MVP.
- [ ] Definir exclusão lógica/física e preservação de snapshots em pedidos.
- [ ] Definir schema de imagens e serviço de armazenamento.

**Aceite:** `ProductPublicResponse`, `ProductCreateRequest` e `ProductUpdateRequest` têm campos e validações aprovados.

### TASK-CAT-02 — Criar persistência e pesquisa

- [ ] Criar/ajustar ORM e migration de produtos conforme o contrato.
- [ ] Criar extensão PostgreSQL `pg_trgm` por migration reversível.
- [ ] Criar índice GiST em coluna(s) de busca definidas.
- [ ] Criar mappers ORM ↔ entidade.
- [ ] Implementar repositório de leitura com ordenação estável.
- [ ] Implementar busca aproximada e documentar threshold definido por teste de relevância.
- [ ] Usar `EXPLAIN (ANALYZE, BUFFERS)` em dataset representativo; validar se índice é utilizado.

**Testes:** nome exato, erro de digitação, ausência de resultados, strings curtas, acentos/normalização conforme regra, ordenação estável, produto não publicado.

### TASK-CAT-03 — Casos de uso de consulta

- [ ] Implementar `ListProducts.execute(filters, pagination)`.
- [ ] Implementar `GetProduct.execute(product_id)`.
- [ ] Aplicar visibilidade no caso de uso/repositório, não somente na rota.
- [ ] Retornar entidade/DTO de domínio/aplicação; nunca modelo ORM.
- [ ] Escolher sessão de leitura apenas para consultas em que eventual atraso de réplica seja aceitável.

### TASK-CAT-04 — Rotas públicas

**Arquivo:** `app/api/routes/products.py`.

- [ ] `GET /products` valida `q`, `page`, `page_size` e filtros aprovados.
- [ ] Retorna lista paginada, total e metadados acordados.
- [ ] `GET /products/{product_id}` retorna 404 para produto indisponível/inexistente conforme política de visibilidade.
- [ ] Declarar `response_model`, códigos e exemplos OpenAPI.
- [ ] Testar parâmetros negativos, page_size acima do limite, tipo de ID inválido e busca sem correspondência.

### TASK-CAT-05 — Rotas administrativas de produto

**Arquivo:** `app/api/routes/admin.py`.

- [ ] `GET /admin/products` protegido por `catalog:read`.
- [ ] `POST /admin/products` protegido por `catalog:create`.
- [ ] `PATCH /admin/products/{product_id}` protegido por `catalog:update`.
- [ ] `DELETE /admin/products/{product_id}` protegido por `catalog:delete`; implementar a semântica aprovada.
- [ ] Não confiar em `created_by`/`updated_by` enviados pelo frontend; derivar identidade do principal.
- [ ] Persistir auditoria mínima de alterações se definida no modelo administrativo.
- [ ] Testar cada permissão e validação de campo.

### TASK-CAT-06 — Imagens (condicional à decisão)

- [ ] Implementar upload apenas após escolha de storage.
- [ ] Validar extensão, MIME real, tamanho, dimensões se aplicável e nome aleatório.
- [ ] Não executar arquivos nem permitir SVG inseguro sem sanitização aprovada.
- [ ] Definir exclusão/substituição e URLs públicas/privadas.
- [ ] Testar tipo falso, arquivo excessivo, extensão dupla e autorização.

## Gates de saída

- [ ] Catálogo e detalhe públicos funcionam sem login.
- [ ] Busca usa `pg_trgm` e índice GiST conforme o requisito.
- [ ] Admin cria/atualiza/remove conforme política e RBAC.
- [ ] ORM não vaza nas respostas.
- [ ] `pytest tests/integration/api/test_products_routes.py -q` e testes de repositório passam.
- [ ] OpenAPI e frontend alinhados; progresso e handoff atualizados.
