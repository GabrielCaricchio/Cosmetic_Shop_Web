from fastapi import APIRouter, HTTPException, status
from sqlalchemy.exc import IntegrityError

from app.api.dependencies import AuthorizationHeader, AuthServicesDep
from app.api.schemas.auth import (
    AuthSessionResponse,
    ClientRegistrationRequest,
    ClientResponse,
    CurrentPrincipalResponse,
    LoginRequest,
    RefreshRequest,
    RegistrationResponse,
)
from app.application.auth import AuthSession
from app.domain.exceptions import (
    AdministratorInactive,
    EmailAlreadyUsed,
    InvalidCredentials,
    RefreshTokenInvalid,
)

router = APIRouter()


def _session_response(session: AuthSession) -> AuthSessionResponse:
    return AuthSessionResponse(
        access_token=session.access_token,
        refresh_token=session.refresh_token,
    )


@router.post(
    "/auth/clients",
    status_code=status.HTTP_201_CREATED,
    response_model=RegistrationResponse,
)
async def register_client(
    request: ClientRegistrationRequest,
    services: AuthServicesDep,
) -> RegistrationResponse:
    try:
        client = await services.register.execute(request.email, request.password)
        session = await services.authenticate_client.execute(
            request.email,
            request.password,
        )
    except EmailAlreadyUsed as error:
        raise HTTPException(
            status_code=409, detail="Email already registered."
        ) from error
    except IntegrityError as error:
        raise HTTPException(
            status_code=409, detail="Email already registered."
        ) from error
    if services.session is not None:
        await services.session.commit()

    return RegistrationResponse(
        client=ClientResponse(id=client.id, email=client.email),
        session=_session_response(session),
    )


@router.post("/auth/clients/session", response_model=AuthSessionResponse)
async def login_client(
    request: LoginRequest,
    services: AuthServicesDep,
) -> AuthSessionResponse:
    try:
        session = await services.authenticate_client.execute(
            request.email,
            request.password,
        )
    except InvalidCredentials as error:
        raise HTTPException(status_code=401, detail="Invalid credentials.") from error
    if services.session is not None:
        await services.session.commit()
    return _session_response(session)


@router.post("/auth/admin/session", response_model=AuthSessionResponse)
async def login_administrator(
    request: LoginRequest,
    services: AuthServicesDep,
) -> AuthSessionResponse:
    try:
        session = await services.authenticate_administrator.execute(
            request.email,
            request.password,
        )
    except (InvalidCredentials, AdministratorInactive) as error:
        raise HTTPException(status_code=401, detail="Invalid credentials.") from error
    if services.session is not None:
        await services.session.commit()
    return _session_response(session)


@router.get("/auth/me", response_model=CurrentPrincipalResponse)
async def get_me(
    services: AuthServicesDep,
    authorization: AuthorizationHeader = None,
) -> CurrentPrincipalResponse:
    if authorization is None or not authorization.lower().startswith("bearer "):
        raise HTTPException(status_code=401, detail="Authentication required.")
    token = authorization.split(" ", 1)[1]
    try:
        claims = services.security.validate_access_token(token)
    except Exception as error:
        raise HTTPException(status_code=401, detail="Invalid credentials.") from error
    try:
        principal_id = claims["sub"]
        principal_type = claims["principal_type"]
    except KeyError as error:
        raise HTTPException(status_code=401, detail="Invalid credentials.") from error
    permissions = claims.get("permissions", [])
    if not isinstance(permissions, list):
        permissions = []
    return CurrentPrincipalResponse(
        id=principal_id,
        principal_type=principal_type,
        permissions=permissions,
    )


@router.post("/auth/refresh", response_model=AuthSessionResponse)
async def refresh_session(
    request: RefreshRequest,
    services: AuthServicesDep,
) -> AuthSessionResponse:
    if services.refresh is None:
        raise HTTPException(status_code=503, detail="Refresh is not configured.")
    try:
        session = await services.refresh.execute(request.refresh_token)
    except RefreshTokenInvalid as error:
        raise HTTPException(status_code=401, detail="Invalid refresh token.") from error
    if services.session is not None:
        await services.session.commit()
    return _session_response(session)


@router.post("/auth/logout", status_code=status.HTTP_204_NO_CONTENT)
async def logout_session(
    request: RefreshRequest,
    services: AuthServicesDep,
) -> None:
    if services.logout is None:
        raise HTTPException(status_code=503, detail="Logout is not configured.")
    try:
        await services.logout.execute(request.refresh_token)
    except RefreshTokenInvalid as error:
        raise HTTPException(status_code=401, detail="Invalid refresh token.") from error
    if services.session is not None:
        await services.session.commit()
