from __future__ import annotations

from dataclasses import dataclass
from datetime import UTC, datetime, timedelta
from uuid import UUID, uuid4

from app.domain.entities.client import Client
from app.domain.exceptions import (
    EmailAlreadyUsed,
    InvalidCredentials,
    RefreshTokenInvalid,
)
from app.domain.repositories import AdministratorRepository, ClientRepository
from app.infra.security import SecurityAdapter


@dataclass(frozen=True, slots=True)
class AuthSession:
    access_token: str
    refresh_token: str
    principal_id: UUID
    principal_type: str
    permissions: tuple[str, ...] = ()


class RegisterClient:
    def __init__(
        self,
        clients: ClientRepository,
        security: SecurityAdapter,
    ) -> None:
        self.clients = clients
        self.security = security

    async def execute(self, email: str, password: str) -> Client:
        normalized_email = email.strip().lower()
        if await self.clients.find_by_email(normalized_email) is not None:
            raise EmailAlreadyUsed()

        client = Client(
            id=uuid4(),
            email=normalized_email,
            password_hash=self.security.hash_password(password),
        )
        await self.clients.add(client)
        return client


class AuthenticateClient:
    def __init__(
        self,
        clients: ClientRepository,
        security: SecurityAdapter,
        refresh_tokens: RefreshRepositoryProtocol | None = None,
    ) -> None:
        self.clients = clients
        self.security = security
        self.refresh_tokens = refresh_tokens

    async def execute(self, email: str, password: str) -> AuthSession:
        client = await self.clients.find_by_email(email.strip().lower())
        if client is None or not self.security.verify_password(
            password,
            client.password_hash,
        ):
            raise InvalidCredentials()

        access_token = self.security.issue_access_token(
            subject=str(client.id),
            principal_type="client",
            permissions=[],
        )
        refresh_token, refresh_hash = self.security.create_refresh_token()
        if self.refresh_tokens is not None:
            await self.refresh_tokens.add(
                RefreshTokenRecord(
                    token_hash=refresh_hash,
                    family_id=str(uuid4()),
                    principal_id=client.id,
                    principal_type="client",
                    expires_at=datetime.now(UTC)
                    + timedelta(days=self.security.refresh_token_days),
                )
            )
        return AuthSession(
            access_token=access_token,
            refresh_token=refresh_token,
            principal_id=client.id,
            principal_type="client",
        )


class AuthenticateAdministrator:
    def __init__(
        self,
        administrators: AdministratorRepository,
        security: SecurityAdapter,
        refresh_tokens: RefreshRepositoryProtocol | None = None,
    ) -> None:
        self.administrators = administrators
        self.security = security
        self.refresh_tokens = refresh_tokens

    async def execute(self, email: str, password: str) -> AuthSession:
        administrator = await self.administrators.find_by_email(email.strip().lower())
        if administrator is None or not administrator.is_active:
            raise InvalidCredentials()
        if not self.security.verify_password(password, administrator.password_hash):
            raise InvalidCredentials()

        access_token = self.security.issue_access_token(
            subject=str(administrator.id),
            principal_type="administrator",
            permissions=list(administrator.permissions),
        )
        refresh_token, refresh_hash = self.security.create_refresh_token()
        if self.refresh_tokens is not None:
            await self.refresh_tokens.add(
                RefreshTokenRecord(
                    token_hash=refresh_hash,
                    family_id=str(uuid4()),
                    principal_id=administrator.id,
                    principal_type="administrator",
                    expires_at=datetime.now(UTC)
                    + timedelta(days=self.security.refresh_token_days),
                )
            )
        return AuthSession(
            access_token=access_token,
            refresh_token=refresh_token,
            principal_id=administrator.id,
            principal_type="administrator",
            permissions=administrator.permissions,
        )


@dataclass(frozen=True, slots=True)
class RefreshTokenRecord:
    token_hash: str
    family_id: str
    principal_id: UUID
    principal_type: str
    expires_at: datetime
    is_revoked: bool = False


class RefreshRepositoryProtocol:
    async def add(self, record: RefreshTokenRecord) -> None: ...

    async def find_by_hash(self, token_hash: str) -> RefreshTokenRecord | None: ...

    async def revoke_hash(self, token_hash: str) -> None: ...

    async def revoke_family(self, family_id: str) -> None: ...


class RefreshSession:
    def __init__(
        self,
        refresh_tokens: RefreshRepositoryProtocol,
        security: SecurityAdapter,
        administrators: AdministratorRepository | None = None,
    ) -> None:
        self.refresh_tokens = refresh_tokens
        self.security = security
        self.administrators = administrators

    async def execute(self, refresh_token: str) -> AuthSession:
        token_hash = self.security.hash_refresh_token(refresh_token)
        record = await self.refresh_tokens.find_by_hash(token_hash)
        if (
            record is None
            or record.is_revoked
            or record.expires_at <= datetime.now(UTC)
        ):
            if record is not None:
                await self.refresh_tokens.revoke_family(record.family_id)
            raise RefreshTokenInvalid()

        await self.refresh_tokens.revoke_family(record.family_id)
        new_token, new_hash = self.security.create_refresh_token()
        expires_at = datetime.now(UTC) + timedelta(
            days=self.security.refresh_token_days
        )
        await self.refresh_tokens.add(
            RefreshTokenRecord(
                token_hash=new_hash,
                family_id=record.family_id,
                principal_id=record.principal_id,
                principal_type=record.principal_type,
                expires_at=expires_at,
            )
        )
        permissions: tuple[str, ...] = ()
        if record.principal_type == "administrator":
            if self.administrators is None:
                raise RefreshTokenInvalid()
            administrator = await self.administrators.find_by_id(
                UUID(str(record.principal_id))
            )
            if administrator is None or not administrator.is_active:
                await self.refresh_tokens.revoke_family(record.family_id)
                raise RefreshTokenInvalid()
            permissions = administrator.permissions
        access_token = self.security.issue_access_token(
            subject=str(record.principal_id),
            principal_type=record.principal_type,
            permissions=list(permissions),
        )
        return AuthSession(
            access_token=access_token,
            refresh_token=new_token,
            principal_id=record.principal_id,
            principal_type=record.principal_type,
            permissions=tuple(permissions),
        )


class LogoutSession:
    def __init__(
        self,
        refresh_tokens: RefreshRepositoryProtocol,
        security: SecurityAdapter,
    ) -> None:
        self.refresh_tokens = refresh_tokens
        self.security = security

    async def execute(self, refresh_token: str) -> None:
        token_hash = self.security.hash_refresh_token(refresh_token)
        record = await self.refresh_tokens.find_by_hash(token_hash)
        if record is None or record.is_revoked:
            raise RefreshTokenInvalid()
        await self.refresh_tokens.revoke_family(record.family_id)
