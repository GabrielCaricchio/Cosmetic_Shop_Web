from collections.abc import AsyncIterator
from dataclasses import dataclass
from typing import Annotated

from fastapi import Depends, Header, HTTPException, Request, status
from redis.asyncio import Redis
from sqlalchemy.ext.asyncio import AsyncSession

from app.application.auth import (
    AuthenticateAdministrator,
    AuthenticateClient,
    LogoutSession,
    RefreshSession,
    RegisterClient,
)
from app.infra.security import SecurityAdapter


async def get_write_session(request: Request) -> AsyncIterator[AsyncSession]:
    factory = request.app.state.write_session_factory
    if factory is None:
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail="Database is not configured.",
        )

    async with factory() as session:
        yield session


async def get_read_session(request: Request) -> AsyncIterator[AsyncSession]:
    factory = request.app.state.read_session_factory
    if factory is None:
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail="Database is not configured.",
        )

    async with factory() as session:
        yield session


def get_redis_client(request: Request) -> Redis:
    redis_client = request.app.state.redis
    if redis_client is None:
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail="Redis is not configured.",
        )
    return redis_client


WriteSession = Annotated[AsyncSession, Depends(get_write_session)]
ReadSession = Annotated[AsyncSession, Depends(get_read_session)]
RedisClient = Annotated[Redis, Depends(get_redis_client)]


@dataclass(frozen=True, slots=True)
class AuthServices:
    security: SecurityAdapter
    register: RegisterClient
    authenticate_client: AuthenticateClient
    authenticate_administrator: AuthenticateAdministrator
    refresh: RefreshSession | None = None
    logout: LogoutSession | None = None
    session: AsyncSession | None = None


async def get_auth_services(
    request: Request,
    session: WriteSession,
) -> AuthServices:
    services = getattr(request.app.state, "auth_services", None)
    if services is not None:
        return services

    from app.infra.database.auth_repositories import (
        SqlAlchemyAdministratorRepository,
        SqlAlchemyClientRepository,
        SqlAlchemyRefreshRepository,
    )

    security = request.app.state.security
    refresh_repository = SqlAlchemyRefreshRepository(session)
    administrator_repository = SqlAlchemyAdministratorRepository(session)
    return AuthServices(
        security=security,
        register=RegisterClient(
            SqlAlchemyClientRepository(session),
            security,
        ),
        authenticate_client=AuthenticateClient(
            SqlAlchemyClientRepository(session),
            security,
            refresh_repository,
        ),
        authenticate_administrator=AuthenticateAdministrator(
            administrator_repository,
            security,
            refresh_repository,
        ),
        refresh=RefreshSession(
            refresh_repository,
            security,
            administrator_repository,
        ),
        logout=LogoutSession(refresh_repository, security),
        session=session,
    )


AuthorizationHeader = Annotated[str | None, Header()]
AuthServicesDep = Annotated[AuthServices, Depends(get_auth_services)]


def _decode_bearer(
    authorization: str | None,
    services: AuthServices,
) -> dict:
    if authorization is None or not authorization.lower().startswith("bearer "):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Authentication required.",
        )
    token = authorization.split(" ", 1)[1]
    try:
        return services.security.validate_access_token(token)
    except Exception as error:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid credentials.",
        ) from error


def get_current_client(
    services: AuthServicesDep,
    authorization: AuthorizationHeader = None,
) -> dict:
    claims = _decode_bearer(authorization, services)
    if claims.get("principal_type") != "client":
        raise HTTPException(status_code=403, detail="Client identity required.")
    return claims


def get_current_administrator(
    services: AuthServicesDep,
    authorization: AuthorizationHeader = None,
) -> dict:
    claims = _decode_bearer(authorization, services)
    if claims.get("principal_type") != "administrator":
        raise HTTPException(status_code=403, detail="Administrator identity required.")
    return claims


def require_permission(permission: str):
    def dependency(
        services: AuthServicesDep,
        authorization: AuthorizationHeader = None,
    ) -> dict:
        claims = _decode_bearer(authorization, services)
        if claims.get("principal_type") != "administrator":
            raise HTTPException(
                status_code=403, detail="Administrator identity required."
            )
        permissions = claims.get("permissions", [])
        if permission not in permissions:
            raise HTTPException(status_code=403, detail="Permission denied.")
        return claims

    return dependency
