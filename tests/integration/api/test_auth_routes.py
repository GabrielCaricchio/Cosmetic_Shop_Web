from collections.abc import AsyncIterator
from contextlib import asynccontextmanager
from dataclasses import FrozenInstanceError, replace

from fastapi import Depends
from httpx import ASGITransport, AsyncClient

from app.api.dependencies import (
    AuthServices,
    get_auth_services,
    require_permission,
)
from app.application.auth import (
    AuthenticateAdministrator,
    AuthenticateClient,
    LogoutSession,
    RefreshSession,
    RegisterClient,
)
from app.config import Settings
from app.infra.security import SecurityAdapter
from app.main import create_app


class MemoryClientRepository:
    def __init__(self) -> None:
        self.clients = {}

    async def find_by_email(self, email: str):
        return self.clients.get(email)

    async def add(self, client) -> None:
        self.clients[client.email] = client


class MemoryAdministratorRepository:
    def __init__(self) -> None:
        self.administrators = {}

    async def find_by_email(self, email: str):
        return self.administrators.get(email)


class MemoryRefreshRepository:
    def __init__(self) -> None:
        self.records = {}

    async def add(self, record) -> None:
        self.records[record.token_hash] = record

    async def find_by_hash(self, token_hash: str):
        return self.records.get(token_hash)

    async def revoke(self, token_hash: str) -> None:
        record = self.records.get(token_hash)
        if record is not None:
            record.is_revoked = True

    async def revoke_hash(self, token_hash: str) -> None:
        record = self.records.get(token_hash)
        if record is not None:
            try:
                record.is_revoked = True
            except FrozenInstanceError:
                self.records[token_hash] = replace(record, is_revoked=True)

    async def revoke_family(self, family_id: str) -> None:
        for token_hash, record in list(self.records.items()):
            if record.family_id == family_id:
                try:
                    record.is_revoked = True
                except FrozenInstanceError:
                    self.records[token_hash] = replace(record, is_revoked=True)


@asynccontextmanager
async def auth_client(app) -> AsyncIterator[AsyncClient]:
    transport = ASGITransport(app=app)
    async with AsyncClient(transport=transport, base_url="http://test") as client:
        yield client


def build_auth_app():
    app = create_app(Settings())
    security = SecurityAdapter(
        jwt_secret="test-secret-at-least-32-characters",
        jwt_issuer="cosmetic-shop",
        jwt_audience="cosmetic-shop-api",
    )
    clients = MemoryClientRepository()
    administrators = MemoryAdministratorRepository()
    refresh = MemoryRefreshRepository()
    services = AuthServices(
        security=security,
        register=RegisterClient(clients, security),
        authenticate_client=AuthenticateClient(clients, security, refresh),
        authenticate_administrator=AuthenticateAdministrator(
            administrators,
            security,
            refresh,
        ),
        refresh=RefreshSession(refresh, security, administrators),
        logout=LogoutSession(refresh, security),
    )
    app.dependency_overrides[get_auth_services] = lambda: services
    return app, security


async def test_register_duplicate_login_and_me() -> None:
    app, _security = build_auth_app()

    async with auth_client(app) as client:
        registration = await client.post(
            "/api/v1/auth/clients",
            json={"email": "  User@Example.COM ", "password": "StrongPassword1!"},
        )
        duplicate = await client.post(
            "/api/v1/auth/clients",
            json={"email": "user@example.com", "password": "StrongPassword1!"},
        )
        login = await client.post(
            "/api/v1/auth/clients/session",
            json={"email": "user@example.com", "password": "StrongPassword1!"},
        )
        me = await client.get(
            "/api/v1/auth/me",
            headers={"Authorization": f"Bearer {login.json()['access_token']}"},
        )

    assert registration.status_code == 201
    assert duplicate.status_code == 409
    assert login.status_code == 200
    assert login.json()["access_token"]
    assert login.json()["refresh_token"]
    assert me.status_code == 200
    assert me.json()["principal_type"] == "client"
    assert "password_hash" not in login.text

    async with auth_client(app) as client:
        schema = (await client.get("/openapi.json")).json()
    assert "/api/v1/auth/clients" in schema["paths"]
    assert "/api/v1/auth/clients/session" in schema["paths"]
    assert "/api/v1/auth/admin/session" in schema["paths"]
    assert "/api/v1/auth/refresh" in schema["paths"]
    assert "/api/v1/auth/logout" in schema["paths"]
    assert "/api/v1/auth/me" in schema["paths"]


async def test_refresh_rotation_reuse_logout_and_admin_permissions() -> None:
    app, security = build_auth_app()

    async with auth_client(app) as client:
        await client.post(
            "/api/v1/auth/clients",
            json={"email": "refresh@example.com", "password": "StrongPassword1!"},
        )
        login = await client.post(
            "/api/v1/auth/clients/session",
            json={"email": "refresh@example.com", "password": "StrongPassword1!"},
        )
        old_refresh = login.json()["refresh_token"]
        rotated = await client.post(
            "/api/v1/auth/refresh",
            json={"refresh_token": old_refresh},
        )
        logout = await client.post(
            "/api/v1/auth/logout",
            json={"refresh_token": rotated.json()["refresh_token"]},
        )
        reused = await client.post(
            "/api/v1/auth/refresh",
            json={"refresh_token": old_refresh},
        )
        reused_after_logout = await client.post(
            "/api/v1/auth/refresh",
            json={"refresh_token": rotated.json()["refresh_token"]},
        )

        app.add_api_route(
            "/test/admin",
            lambda: {"ok": True},
            methods=["GET"],
            dependencies=[Depends(require_permission("orders:read"))],
        )
        no_permission_admin = security.issue_access_token(
            subject="00000000-0000-0000-0000-000000000001",
            principal_type="administrator",
            permissions=[],
        )
        authorized_admin = security.issue_access_token(
            subject="00000000-0000-0000-0000-000000000002",
            principal_type="administrator",
            permissions=["orders:read"],
        )
        client_token = security.issue_access_token(
            subject="00000000-0000-0000-0000-000000000003",
            principal_type="client",
            permissions=[],
        )
        missing = await client.get("/test/admin")
        denied_client = await client.get(
            "/test/admin",
            headers={"Authorization": f"Bearer {client_token}"},
        )
        denied_permission = await client.get(
            "/test/admin",
            headers={"Authorization": f"Bearer {no_permission_admin}"},
        )
        allowed = await client.get(
            "/test/admin",
            headers={"Authorization": f"Bearer {authorized_admin}"},
        )

    assert rotated.status_code == 200
    assert reused.status_code == 401
    assert logout.status_code == 204
    assert reused_after_logout.status_code == 401
    assert missing.status_code == 401
    assert denied_client.status_code == 403
    assert denied_permission.status_code == 403
    assert allowed.status_code == 200


async def test_login_rejects_wrong_and_unknown_credentials_uniformly() -> None:
    app, _security = build_auth_app()

    async with auth_client(app) as client:
        await client.post(
            "/api/v1/auth/clients",
            json={"email": "known@example.com", "password": "StrongPassword1!"},
        )
        wrong_password = await client.post(
            "/api/v1/auth/clients/session",
            json={"email": "known@example.com", "password": "WrongPassword1!"},
        )
        unknown = await client.post(
            "/api/v1/auth/clients/session",
            json={"email": "unknown@example.com", "password": "StrongPassword1!"},
        )

    assert wrong_password.status_code == 401
    assert unknown.status_code == 401
    assert wrong_password.json()["error"]["code"] == "UNAUTHORIZED"
    assert unknown.json()["error"]["code"] == "UNAUTHORIZED"


async def test_invalid_email_is_rejected_by_registration_schema() -> None:
    app, _security = build_auth_app()

    async with auth_client(app) as client:
        response = await client.post(
            "/api/v1/auth/clients",
            json={"email": "not-an-email", "password": "StrongPassword1!"},
        )

    assert response.status_code == 422
