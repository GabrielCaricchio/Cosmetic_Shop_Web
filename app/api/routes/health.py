import asyncio

from fastapi import APIRouter, HTTPException, Request, status
from redis.exceptions import RedisError
from sqlalchemy import text
from sqlalchemy.exc import SQLAlchemyError
from sqlalchemy.ext.asyncio import AsyncEngine

from app.api.schemas.errors import ErrorResponse
from app.api.schemas.health import HealthResponse

router = APIRouter()


@router.get("/health/live", response_model=HealthResponse)
async def liveness() -> HealthResponse:
    return HealthResponse(status="ok")


@router.get(
    "/health/ready",
    response_model=HealthResponse,
    responses={503: {"model": ErrorResponse}},
)
async def readiness(request: Request) -> HealthResponse:
    app_state = request.app.state
    write_engine: AsyncEngine | None = app_state.write_engine
    read_engine: AsyncEngine | None = app_state.read_engine
    redis_client = app_state.redis

    if write_engine is None or redis_client is None:
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail="Required services are not configured.",
        )

    try:
        async with asyncio.timeout(app_state.settings.health_check_timeout_seconds):
            engines = [write_engine]
            if read_engine is not None and read_engine is not write_engine:
                engines.append(read_engine)

            for engine in engines:
                async with engine.connect() as connection:
                    await connection.execute(text("SELECT 1"))

            if not await redis_client.ping():
                raise ConnectionError("Redis did not respond to ping.")
    except SQLAlchemyError, RedisError, TimeoutError, OSError:
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail="Required services are unavailable.",
        ) from None

    return HealthResponse(status="ok")
