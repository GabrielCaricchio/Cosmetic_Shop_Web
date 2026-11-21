# Sprint 1 — Autenticação, identidade e RBAC

**Goal:** autenticar clientes e administradores com identidades separadas e proteger rotas privadas.  
**Architecture:** handlers chamam casos de uso; segurança concreta fica em `infra/security.py`; permissões são validadas por dependências e casos de uso quando relevante.  
**Tech Stack:** Python 3.14, FastAPI, Pydantic v2, Argon2, JWT.  
**Spec:** RF-01, RF-02, RNF-02, RNF-03; `02_DECISOES_PENDENTES.md` DEC-002 a DEC-006.

## Pré-condições

- DEC-003: estratégia de expiração/refresh/logout decidida.
- DEC-004: claims/tipo de principal definidos.
- DEC-005: provisionamento inicial de administradores definido.
- DEC-006: matriz RBAC aprovada.
- DEC-002: Google OAuth fica em trilha separada até decisão explícita.

## Mapa de implementação

- `app/api/routes/auth.py`: cadastro cliente e login cliente/admin.
- `app/api/schemas/auth.py`: requests/responses públicos.
- `app/api/dependencies.py`: `get_current_client`, `get_current_administrator`, `require_permission`.
- `app/application/use_cases/auth.py`: `RegisterClient`, `AuthenticateClient`, `AuthenticateAdministrator`.
- `app/domain/entities/client.py`, `administrator.py`: invariantes/identidades.
- `app/infra/security.py`: hashing Argon2 e assinatura/validação JWT.
- `app/infra/database/*`: models/mappers/repositories; tabelas separadas `clients` e `administrators`.

## Tarefas

### TASK-AUTH-01 — Definir modelo de identidade e claims

- [ ] Especificar principal cliente/admin como tipos separados.
- [ ] Definir claims obrigatórios: `sub`, tipo de principal, `iss`, `aud`, `iat`, `exp`, `jti`; incluir roles/permissions somente conforme decisão RBAC.
- [ ] Fixar algoritmo permitido e lista de rejeição; nunca aceitar algoritmo ditado pelo token.
- [ ] Definir política de expiração, refresh, logout/revogação e rotação.
- [ ] Definir o que ocorre quando um administrador tem conta suspensa/desativada.

**Teste:** token expirado, assinatura inválida, issuer/audience incorretos e token de cliente usado em rota admin são rejeitados.

### TASK-AUTH-02 — Criar casos de uso e persistência de cliente/admin

**Produz:** contratos internos que as rotas podem chamar.

- [ ] Criar migrations de `clients` e `administrators` em tabelas separadas.
- [ ] Adicionar unicidade de e-mail normalizado por tabela e índices necessários.
- [ ] Criar entidades e mappers independentes dos modelos ORM.
- [ ] Criar contratos de repositório e implementações SQLAlchemy 2.0.
- [ ] Implementar `RegisterClient.execute(command)`: validar unicidade e criar conta com hash fornecido por porta de segurança.
- [ ] Implementar `AuthenticateClient.execute(command)` e `AuthenticateAdministrator.execute(command)`.
- [ ] Não oferecer endpoint público de criação de administrador.

**Testes:** e-mail duplicado, casing/normalização, senha incorreta, conta inexistente, administrador inativo e isolamento das duas tabelas.

### TASK-AUTH-03 — Implementar Argon2 e JWT no adaptador

- [ ] Criar interface de password hasher/token issuer no limite interno se necessário.
- [ ] Implementar Argon2 por biblioteca mantida e compatível com Python 3.14; parâmetros documentados e configuráveis.
- [ ] Nunca registrar senha, hash, token integral ou refresh token.
- [ ] Implementar validação de assinatura, issuer, audience, expiração e tipo.
- [ ] Testar hash não determinístico, verificação positiva/negativa e rejeição de token manipulado.

### TASK-AUTH-04 — Criar schemas e rotas

**Arquivos:** `api/schemas/auth.py`, `api/routes/auth.py`.

- [ ] `POST /auth/clients`: schema com e-mail/senha e apenas campos aprovados; response nunca inclui hash.
- [ ] `POST /auth/clients/session`: retorna token no formato aprovado.
- [ ] `POST /auth/admin/session`: identidade e audience administrativa.
- [ ] `GET /auth/me` somente se aprovado como parte do contrato.
- [ ] Traduzir conflitos conhecidos para `409`, credenciais inválidas para `401`; não revelar se e-mail existe em login.
- [ ] Definir `response_model` em toda rota.

**Testes de API:** cadastro ok; duplicidade; validação de schema; login correto/incorreto; resposta não contém hash/senha; OpenAPI coerente.

### TASK-AUTH-05 — Dependências de autorização

- [ ] `get_current_client` aceita apenas principal `client`.
- [ ] `get_current_administrator` aceita apenas principal `administrator`.
- [ ] `require_permission(permission)` falha por padrão e não infere permissão por ser autenticado.
- [ ] Proteger cada rota admin com permissão definida no contrato.
- [ ] Testar cliente em endpoint admin (`403` ou política acordada), token admin sem permissão, token ausente (`401`) e token válido autorizado.
- [ ] Testar IDOR: trocar ID de cliente no path/body nunca concede acesso.

### TASK-AUTH-06 — Google OAuth, somente após decisão

- [ ] Se DEC-002 aprovar, especificar provedor, callback/redirect, `state`, `nonce`, scopes, validação de e-mail verificado e associação de conta.
- [ ] Não aceitar token Google enviado pelo frontend sem validar assinatura/issuer/audience conforme documentação do provedor.
- [ ] Definir comportamento quando e-mail já está cadastrado por senha.
- [ ] Criar testes para state inválido, token expirado, issuer/audience errado e vínculo duplicado.
- [ ] Se fora do MVP, registrar explicitamente como adiado; não criar endpoint vazio.

## Gates de saída

- [ ] Argon2 usado em todas as senhas de cliente/admin.
- [ ] tabelas `clients` e `administrators` distintas.
- [ ] JWT não permite confusão entre os dois tipos de principal.
- [ ] Matriz RBAC testada para cada endpoint administrativo existente.
- [ ] Respostas e logs não expõem credenciais.
- [ ] `pytest tests/unit tests/integration/api/test_auth_routes.py -q` passa.
- [ ] Atualizar OpenAPI, rastreabilidade, `PROGRESSO.md` e `HANDOFF_IA.md`.
