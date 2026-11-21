from collections.abc import Callable
from types import TracebackType
from typing import Self, TypeVar

from sqlalchemy.ext.asyncio import AsyncSession, async_sessionmaker

Repositories = TypeVar("Repositories")


class SqlAlchemyUnitOfWork[Repositories]:
    def __init__(
        self,
        session_factory: async_sessionmaker[AsyncSession],
        repository_factory: Callable[[AsyncSession], Repositories],
    ) -> None:
        self._session_factory = session_factory
        self._repository_factory = repository_factory
        self._session: AsyncSession | None = None
        self._repositories: Repositories | None = None
        self._completed = False

    async def __aenter__(self) -> Self:
        self._session = self._session_factory()
        try:
            await self._session.begin()
            self._repositories = self._repository_factory(self._session)
        except Exception:
            try:
                await self._session.close()
            finally:
                self._session = None
            raise
        return self

    @property
    def repositories(self) -> Repositories:
        if self._repositories is None:
            raise RuntimeError("Unit of Work has not been started.")
        return self._repositories

    async def __aexit__(
        self,
        exc_type: type[BaseException] | None,
        exc: BaseException | None,
        traceback: TracebackType | None,
    ) -> None:
        try:
            if exc_type is not None or not self._completed:
                await self.rollback()
        finally:
            if self._session is not None:
                await self._session.close()
                self._session = None
                self._repositories = None

    async def commit(self) -> None:
        if self._session is None:
            raise RuntimeError("Unit of Work has not been started.")
        await self._session.commit()
        self._completed = True

    async def rollback(self) -> None:
        if self._session is None:
            raise RuntimeError("Unit of Work has not been started.")
        await self._session.rollback()
        self._completed = True
