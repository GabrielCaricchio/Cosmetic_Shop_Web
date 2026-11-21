import logging
from contextlib import AsyncExitStack, asynccontextmanager
from datetime import UTC, datetime
from uuid import uuid4

from fastapi import FastAPI, Request
from fastapi.exceptions import RequestValidationError
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from sqlalchemy import select
from starlette.exceptions import HTTPException as StarletteHTTPException

from app.api.routes import api_router
from app.api.schemas.errors import ErrorDetail, ErrorResponse
from app.config import Settings, get_settings
from app.domain.exceptions import (
    AdministratorInactive,
    DomainError,
    EmailAlreadyUsed,
    InsufficientStock,
    InvalidCart,
    InvalidCredentials,
    InvalidStateTransition,
    PermissionDenied,
    ProductNotFound,
    RefreshTokenInvalid,
)
from app.infra.database.connection import (
    create_database_engine,
    create_session_factory,
)
from app.infra.redis import create_redis_client
from app.infra.security import SecurityAdapter

logger = logging.getLogger(__name__)

HTTP_ERRORS = {
    400: ("BAD_REQUEST", "A solicitação não pôde ser processada."),
    401: ("UNAUTHORIZED", "Autenticação necessária."),
    403: ("FORBIDDEN", "Acesso não permitido."),
    404: ("RESOURCE_NOT_FOUND", "Recurso não encontrado."),
    405: ("METHOD_NOT_ALLOWED", "Método não permitido."),
    409: ("CONFLICT", "A solicitação conflita com o estado atual."),
    429: ("TOO_MANY_REQUESTS", "Muitas solicitações."),
    500: ("INTERNAL_SERVER_ERROR", "Ocorreu um erro interno."),
    503: ("SERVICE_UNAVAILABLE", "Serviço temporariamente indisponível."),
}

DOMAIN_ERRORS = {
    ProductNotFound: (404, "RESOURCE_NOT_FOUND", "Recurso não encontrado."),
    InsufficientStock: (409, "INSUFFICIENT_STOCK", "Estoque insuficiente."),
    InvalidCart: (409, "INVALID_CART", "Carrinho inválido."),
    InvalidStateTransition: (
        409,
        "INVALID_STATE_TRANSITION",
        "Transição de estado inválida.",
    ),
    PermissionDenied: (403, "FORBIDDEN", "Acesso não permitido."),
    EmailAlreadyUsed: (409, "CONFLICT", "E-mail já cadastrado."),
    InvalidCredentials: (401, "UNAUTHORIZED", "Credenciais inválidas."),
    AdministratorInactive: (401, "UNAUTHORIZED", "Credenciais inválidas."),
    RefreshTokenInvalid: (401, "UNAUTHORIZED", "Refresh token inválido."),
}


def _error_response(
    request: Request,
    status_code: int,
    code: str,
    message: str,
    details: list[ErrorDetail] | None = None,
) -> JSONResponse:
    request_id = getattr(request.state, "request_id", str(uuid4()))
    response = ErrorResponse(
        error={
            "code": code,
            "message": message,
            "details": details or [],
            "request_id": request_id,
        }
    )
    return JSONResponse(
        status_code=status_code,
        content=response.model_dump(mode="json"),
        headers={"X-Request-ID": request_id},
    )


@asynccontextmanager
async def _lifespan(app: FastAPI):
    settings: Settings = app.state.settings
    write_engine = None
    read_engine = None
    redis_client = None

    async with AsyncExitStack() as resources:
        if settings.database_url:
            write_engine = create_database_engine(settings.database_url)
            resources.push_async_callback(write_engine.dispose)
            read_engine = (
                create_database_engine(settings.database_read_url)
                if settings.database_read_url
                else write_engine
            )
            if read_engine is not write_engine:
                resources.push_async_callback(read_engine.dispose)
            else:
                logger.info(
                    "DATABASE_READ_URL is not set; read sessions use the primary database."
                )
            app.state.write_session_factory = create_session_factory(write_engine)
            app.state.read_session_factory = create_session_factory(read_engine)
            if settings.initial_admin_email and settings.initial_admin_password:
                from app.infra.database.auth_models import AdministratorModel

                security = app.state.security
                async with app.state.write_session_factory() as session:
                    result = await session.execute(
                        select(AdministratorModel).where(
                            AdministratorModel.email
                            == settings.initial_admin_email.strip().lower()
                        )
                    )
                    if result.scalar_one_or_none() is None:
                        now = datetime.now(UTC)
                        session.add(
                            AdministratorModel(
                                id=uuid4(),
                                email=settings.initial_admin_email.strip().lower(),
                                password_hash=security.hash_password(
                                    settings.initial_admin_password
                                ),
                                is_active=True,
                                permissions=[
                                    "administrators:create",
                                    "catalog:create",
                                    "catalog:read",
                                    "catalog:update",
                                    "catalog:delete",
                                    "inventory:adjust",
                                    "inventory:read",
                                    "orders:read",
                                    "reports:sales:read",
                                    "reports:inventory:read",
                                ],
                                created_at=now,
                                updated_at=now,
                            )
                        )
                        await session.commit()

        if settings.redis_url:
            redis_client = create_redis_client(settings.redis_url)
            resources.push_async_callback(redis_client.aclose)

        app.state.write_engine = write_engine
        app.state.read_engine = read_engine
        app.state.redis = redis_client
        yield


def create_app(settings: Settings | None = None) -> FastAPI:
    configured_settings = settings or get_settings()
    app = FastAPI(
        title=configured_settings.app_name,
        version=configured_settings.app_version,
        docs_url="/docs" if configured_settings.docs_enabled else None,
        redoc_url="/redoc" if configured_settings.docs_enabled else None,
        openapi_url="/openapi.json" if configured_settings.docs_enabled else None,
        lifespan=_lifespan,
    )
    app.state.settings = configured_settings
    app.state.write_engine = None
    app.state.read_engine = None
    app.state.write_session_factory = None
    app.state.read_session_factory = None
    app.state.redis = None
    app.state.security = SecurityAdapter(
        jwt_secret=configured_settings.jwt_secret,
        jwt_issuer=configured_settings.jwt_issuer,
        jwt_audience=configured_settings.jwt_audience,
        access_token_minutes=configured_settings.access_token_minutes,
        refresh_token_days=configured_settings.refresh_token_days,
        administrator_audience=configured_settings.administrator_jwt_audience,
    )
    app.state.auth_services = None

    if configured_settings.cors_origins:
        app.add_middleware(
            CORSMiddleware,
            allow_origins=configured_settings.cors_origins,
            allow_credentials=True,
            allow_methods=["*"],
            allow_headers=["*"],
        )

    @app.middleware("http")
    async def request_id_middleware(request: Request, call_next):
        request.state.request_id = str(uuid4())
        response = await call_next(request)
        response.headers["X-Request-ID"] = request.state.request_id
        return response

    @app.exception_handler(StarletteHTTPException)
    async def http_error_handler(
        request: Request,
        exception: StarletteHTTPException,
    ) -> JSONResponse:
        code, message = HTTP_ERRORS.get(
            exception.status_code,
            ("HTTP_ERROR", "A solicitação não pôde ser processada."),
        )
        return _error_response(request, exception.status_code, code, message)

    @app.exception_handler(RequestValidationError)
    async def validation_error_handler(
        request: Request,
        exception: RequestValidationError,
    ) -> JSONResponse:
        details = [
            ErrorDetail(
                location=list(error["loc"]),
                code=error["type"],
            )
            for error in exception.errors()
        ]
        return _error_response(
            request,
            422,
            "VALIDATION_ERROR",
            "Dados inválidos.",
            details,
        )

    @app.exception_handler(DomainError)
    async def domain_error_handler(
        request: Request,
        exception: DomainError,
    ) -> JSONResponse:
        status_code, code, message = DOMAIN_ERRORS.get(
            type(exception),
            (400, "BUSINESS_RULE_VIOLATION", "Operação não permitida."),
        )
        return _error_response(request, status_code, code, message)

    @app.exception_handler(Exception)
    async def unexpected_error_handler(
        request: Request,
        exception: Exception,
    ) -> JSONResponse:
        request_id = getattr(request.state, "request_id", "unknown")
        logger.error(
            "Unhandled API error: request_id=%s exception_type=%s",
            request_id,
            type(exception).__name__,
        )
        return _error_response(
            request,
            500,
            "INTERNAL_SERVER_ERROR",
            "Ocorreu um erro interno.",
        )

    app.include_router(api_router, prefix="/api/v1")
    return app


app = create_app()
