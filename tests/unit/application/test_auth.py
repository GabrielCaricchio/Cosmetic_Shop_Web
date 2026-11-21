from dataclasses import FrozenInstanceError, dataclass, replace
from datetime import UTC, datetime, timedelta
from uuid import uuid4

import pytest

from app.application.auth import (
    AuthenticateAdministrator,
    LogoutSession,
    RefreshSession,
)
from app.domain.exceptions import InvalidCredentials, RefreshTokenInvalid
from app.infra.security import SecurityAdapter


@dataclass(slots=True)
class MemoryRefreshRecord:
    token_hash: str
    family_id: str
    principal_id: str
    principal_type: str
    expires_at: datetime
    is_revoked: bool = False


class MemoryRefreshRepository:
    def __init__(self) -> None:
        self.records: dict[str, MemoryRefreshRecord] = {}

    async def add(self, record: MemoryRefreshRecord) -> None:
        self.records[record.token_hash] = record

    async def find_by_hash(self, token_hash: str) -> MemoryRefreshRecord | None:
        return self.records.get(token_hash)

    async def revoke_hash(self, token_hash: str) -> None:
        record = self.records.get(token_hash)
        if record is not None:
            record.is_revoked = True

    async def revoke_family(self, family_id: str) -> None:
        for token_hash, record in list(self.records.items()):
            if record.family_id == family_id:
                try:
                    record.is_revoked = True
                except FrozenInstanceError:
                    self.records[token_hash] = replace(record, is_revoked=True)


def make_security() -> SecurityAdapter:
    return SecurityAdapter(
        jwt_secret="test-secret-at-least-32-characters",
        jwt_issuer="cosmetic-shop",
        jwt_audience="cosmetic-shop-api",
    )


async def test_refresh_rotates_token_and_reuse_revokes_family() -> None:
    security = make_security()
    repository = MemoryRefreshRepository()
    refresh = RefreshSession(repository, security)
    logout = LogoutSession(repository, security)
    token, token_hash = security.create_refresh_token()
    family_id = str(uuid4())
    await repository.add(
        MemoryRefreshRecord(
            token_hash=token_hash,
            family_id=family_id,
            principal_id=str(uuid4()),
            principal_type="client",
            expires_at=datetime.now(UTC) + timedelta(days=7),
        )
    )

    result = await refresh.execute(token)
    assert result.refresh_token != token

    with pytest.raises(RefreshTokenInvalid):
        await refresh.execute(token)

    assert all(record.is_revoked for record in repository.records.values())

    with pytest.raises(RefreshTokenInvalid):
        await logout.execute("never-issued")


class MemoryAdministratorRepository:
    def __init__(self, administrator) -> None:
        self.administrator = administrator

    async def find_by_id(self, administrator_id):
        if str(administrator_id) == str(self.administrator.id):
            return self.administrator
        return None

    async def find_by_email(self, email):
        if email == self.administrator.email:
            return self.administrator
        return None


async def test_administrator_refresh_preserves_active_permissions() -> None:
    from app.domain.entities.administrator import Administrator

    security = make_security()
    refresh_repository = MemoryRefreshRepository()
    administrator = Administrator(
        id=uuid4(),
        email="admin@example.com",
        password_hash="hash",
        permissions=("orders:read", "reports:sales:read"),
        is_active=True,
    )
    administrators = MemoryAdministratorRepository(administrator)
    refresh = RefreshSession(
        refresh_repository,
        security,
        administrators,
    )
    token, token_hash = security.create_refresh_token()
    await refresh_repository.add(
        MemoryRefreshRecord(
            token_hash=token_hash,
            family_id=str(uuid4()),
            principal_id=str(administrator.id),
            principal_type="administrator",
            expires_at=datetime.now(UTC) + timedelta(days=7),
        )
    )

    result = await refresh.execute(token)

    assert result.permissions == administrator.permissions


async def test_inactive_administrator_login_is_rejected() -> None:
    from app.domain.entities.administrator import Administrator

    security = make_security()
    administrator = Administrator(
        id=uuid4(),
        email="inactive@example.com",
        password_hash=security.hash_password("StrongPassword1!"),
        permissions=("orders:read",),
        is_active=False,
    )
    authenticate = AuthenticateAdministrator(
        MemoryAdministratorRepository(administrator),
        security,
    )

    with pytest.raises(InvalidCredentials):
        await authenticate.execute(
            "inactive@example.com",
            "StrongPassword1!",
        )
