import logging
from collections.abc import AsyncIterator
from contextlib import asynccontextmanager
from typing import Self

import pytest
from fastapi import HTTPException
from httpx import ASGITransport, AsyncClient
from pydantic import ValidationError
from starlette.requests import Request

from app.api.dependencies import get_write_session
from app.config import Settings
from app.domain.exceptions import ProductNotFound
from app.main import create_app


@asynccontextmanager
async def client_for(
    app, *, raise_app_exceptions: bool = True
) -> AsyncIterator[AsyncClient]:
    async with app.router.lifespan_context(app):
        transport = ASGITransport(app=app, raise_app_exceptions=raise_app_exceptions)
        async with AsyncClient(transport=transport, base_url="http://test") as client:
            yield client


async def test_health_routes_are_versioned_and_in_openapi() -> None:
    app = create_app(Settings())

    async with client_for(app) as client:
        response = await client.get("/api/v1/health/live")
        schema = (await client.get("/openapi.json")).json()

    assert response.status_code == 200
    assert response.json() == {"status": "ok"}
    assert "/api/v1/health/live" in schema["paths"]
    assert "/api/v1/health/ready" in schema["paths"]
    assert "/health/live" not in schema["paths"]


async def test_readiness_is_unavailable_without_required_services() -> None:
    app = create_app(Settings())

    async with client_for(app) as client:
        response = await client.get("/api/v1/health/ready")

    assert response.status_code == 503
    assert response.json()["error"]["code"] == "SERVICE_UNAVAILABLE"
    assert response.json()["error"]["request_id"]


async def test_readiness_checks_database_and_redis() -> None:
    app = create_app(Settings())

    async with app.router.lifespan_context(app):
        database = FakeEngine()
        redis = FakeRedis()
        app.state.write_engine = database
        app.state.read_engine = database
        app.state.redis = redis
        transport = ASGITransport(app=app)
        async with AsyncClient(transport=transport, base_url="http://test") as client:
            response = await client.get("/api/v1/health/ready")

    assert response.status_code == 200
    assert response.json() == {"status": "ok"}
    assert database.queries == 1
    assert redis.pings == 1


async def test_validation_error_uses_safe_error_envelope() -> None:
    app = create_app(Settings())

    @app.get("/test/validation")
    def validate_quantity(quantity: int) -> int:
        return quantity

    async with client_for(app) as client:
        response = await client.get(
            "/test/validation", params={"quantity": "private-value"}
        )

    assert response.status_code == 422
    assert response.json()["error"]["code"] == "VALIDATION_ERROR"
    assert response.json()["error"]["request_id"]
    assert response.headers["x-request-id"] == response.json()["error"]["request_id"]
    assert "private-value" not in response.text


@pytest.mark.parametrize(
    ("status_code", "error_code"),
    [
        (401, "UNAUTHORIZED"),
        (403, "FORBIDDEN"),
        (409, "CONFLICT"),
    ],
)
async def test_http_errors_use_safe_error_envelope(
    status_code: int,
    error_code: str,
) -> None:
    app = create_app(Settings())

    @app.get("/test/http-error")
    def reject() -> None:
        raise HTTPException(
            status_code=status_code,
            detail="private exception detail",
        )

    async with client_for(app) as client:
        response = await client.get("/test/http-error")

    assert response.status_code == status_code
    assert response.json()["error"]["code"] == error_code
    assert response.json()["error"]["request_id"] == response.headers["x-request-id"]
    assert "private exception detail" not in response.text


async def test_unhandled_error_does_not_expose_exception_message() -> None:
    app = create_app(Settings())

    @app.get("/test/failure")
    def fail() -> None:
        raise RuntimeError("private connection string")

    async with client_for(app, raise_app_exceptions=False) as client:
        response = await client.get("/test/failure")

    assert response.status_code == 500
    assert response.json()["error"]["code"] == "INTERNAL_SERVER_ERROR"
    assert "private connection string" not in response.text


async def test_domain_not_found_uses_expected_http_status() -> None:
    app = create_app(Settings())

    @app.get("/test/missing-product")
    def missing_product() -> None:
        raise ProductNotFound()

    async with client_for(app, raise_app_exceptions=False) as client:
        response = await client.get("/test/missing-product")

    assert response.status_code == 404
    assert response.json()["error"]["code"] == "RESOURCE_NOT_FOUND"


async def test_liveness_stays_healthy_when_dependencies_are_missing() -> None:
    app = create_app(Settings())

    async with client_for(app) as client:
        response = await client.get("/api/v1/health/live")

    assert response.status_code == 200


async def test_read_and_write_engines_are_separate_when_configured() -> None:
    app = create_app(
        Settings(
            database_url="postgresql+asyncpg://user:pass@primary/cosmetic_shop",
            database_read_url="postgresql+asyncpg://user:pass@replica/cosmetic_shop",
        )
    )

    async with app.router.lifespan_context(app):
        assert app.state.write_engine is not app.state.read_engine
        assert app.state.write_session_factory.kw["bind"] is app.state.write_engine
        assert app.state.read_session_factory.kw["bind"] is app.state.read_engine


async def test_primary_read_fallback_is_logged(
    caplog: pytest.LogCaptureFixture,
) -> None:
    caplog.set_level(logging.INFO, logger="app.main")
    app = create_app(
        Settings(database_url="postgresql+asyncpg://user:pass@primary/cosmetic_shop")
    )

    async with app.router.lifespan_context(app):
        assert app.state.write_engine is app.state.read_engine

    assert "read sessions use the primary database" in caplog.text


async def test_api_documentation_can_be_disabled() -> None:
    app = create_app(Settings(docs_enabled=False))

    async with client_for(app) as client:
        docs_response = await client.get("/docs")
        schema_response = await client.get("/openapi.json")

    assert docs_response.status_code == 404
    assert schema_response.status_code == 404


def test_read_database_url_requires_a_primary_database_url() -> None:
    with pytest.raises(ValidationError):
        Settings(
            database_url=None,
            database_read_url="postgresql+asyncpg://localhost/read",
        )


def test_invalid_configuration_error_does_not_expose_database_url() -> None:
    secret_url = "postgresql+asyncpg://user:private-password@db/read"

    with pytest.raises(ValidationError) as error:
        Settings(database_url=None, database_read_url=secret_url)

    assert secret_url not in str(error.value)


def test_wildcard_cors_origin_is_rejected() -> None:
    with pytest.raises(ValidationError):
        Settings(cors_origins=["*"])


def test_production_requires_explicit_jwt_secret() -> None:
    with pytest.raises(ValidationError):
        Settings(
            environment="production",
            jwt_secret="local-development-secret-change-me",
        )


async def test_write_session_closes_when_request_fails() -> None:
    app = create_app(Settings())
    session_context = FakeSessionContext()
    app.state.write_session_factory = lambda: session_context
    request = Request(
        {
            "type": "http",
            "app": app,
            "headers": [],
            "method": "GET",
            "path": "/",
            "query_string": b"",
        }
    )
    dependency = get_write_session(request)

    assert await anext(dependency) is session_context.session
    try:
        await dependency.athrow(RuntimeError("request failed"))
    except RuntimeError as error:
        assert str(error) == "request failed"

    assert session_context.closed


class FakeSession:
    pass


class FakeSessionContext:
    def __init__(self) -> None:
        self.session = FakeSession()
        self.closed = False

    async def __aenter__(self) -> FakeSession:
        return self.session

    async def __aexit__(self, *_: object) -> None:
        self.closed = True


class FakeEngine:
    def __init__(self) -> None:
        self.queries = 0

    def connect(self) -> FakeConnectionContext:
        return FakeConnectionContext(self)


class FakeConnectionContext:
    def __init__(self, engine: FakeEngine) -> None:
        self.engine = engine

    async def __aenter__(self) -> Self:
        return self

    async def __aexit__(self, *_: object) -> None:
        return None

    async def execute(self, _statement: object) -> None:
        self.engine.queries += 1


class FakeRedis:
    def __init__(self) -> None:
        self.pings = 0

    async def ping(self) -> bool:
        self.pings += 1
        return True
