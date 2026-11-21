# Sprint 1 — Autenticação e RBAC Design

## Intent

Implementar a autenticação de clientes e administradores da Sprint 1, com identidades separadas e autorização negada por padrão.

## Goals

- Cadastrar clientes com e-mail normalizado e senha Argon2.
- Autenticar cliente e administrador por endpoints separados.
- Emitir access tokens JWT de curta duração e refresh tokens persistidos com rotação.
- Revogar refresh tokens no logout e impedir reutilização.
- Exigir tipo de principal e permissões explícitas em dependências protegidas.
- Preservar o envelope global de erros e não expor credenciais ou hashes.

## Non-goals

- Google OAuth.
- Interface administrativa no frontend.
- Login por ID/PIN ou senha de uso único.
- Revogação em lista negada para access tokens antes da expiração.

## Constraints

- FastAPI/Pydantic v2/SQLAlchemy 2.0 assíncrono.
- PostgreSQL como persistência.
- UUID como identificador externo.
- Python 3.14; API prefixada em `/api/v1`.
- Access token: 15 minutos.
- Refresh token: 7 dias, armazenado somente como hash SHA-256.
- JWT: algoritmo fixo HS256, com `sub`, `principal_type`, `iss`, `aud`, `iat`, `exp` e `jti`.
- Administrador inicial provisionado por configuração/seed seguro.
- OpenAPI e rastreabilidade atualizados.

## Approaches

1. **Refresh em cookie HttpOnly — não escolhida:** simplifica mitigação de XSS no navegador, mas exige decisão explícita de CORS/CSRF e domínio ainda pendente.
2. **Refresh em resposta JSON persistido no banco — escolhida:** mantém o contrato de API explícito, permite rotação e revogação, e evita depender de cookies antes da decisão DEC-032.
3. **JWT somente — descartada:** não permite logout/revogação de refresh e contradiz DEC-003.

## Design

- Tabelas separadas `clients` e `administrators`.
- Entidades de domínio independentes dos modelos ORM.
- Caso de uso registra cliente e autentica os dois principais.
- O adaptador de segurança usa Argon2 `PasswordHasher` e PyJWT com issuer/audience configuráveis.
- Refresh token opaco gerado com `secrets.token_urlsafe(48)`, salvo como hash com família, expiração e estado de revogação.
- Rotação revoga o registro anterior e cria o próximo registro antes de confirmar o caso de uso.
- Dependências extraem o bearer token, validam assinatura/issuer/audience/tipo e carregam o principal correspondente.
- `require_permission(permission)` usa uma coleção de permissões no principal administrativo e nega quando não definida.
- Permissões mínimas documentadas no catálogo são constantes técnicas: `administrators:create`, `catalog:create/read/update/delete`, `inventory:adjust/read`, `orders:read`, `reports:sales:read`, `reports:inventory:read`.
