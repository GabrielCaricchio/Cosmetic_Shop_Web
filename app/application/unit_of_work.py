from types import TracebackType
from typing import Protocol, Self, TypeVar

Repositories = TypeVar("Repositories")


class UnitOfWork(Protocol[Repositories]):
    @property
    def repositories(self) -> Repositories: ...

    async def __aenter__(self) -> Self: ...

    async def __aexit__(
        self,
        exc_type: type[BaseException] | None,
        exc: BaseException | None,
        traceback: TracebackType | None,
    ) -> None: ...

    async def commit(self) -> None: ...

    async def rollback(self) -> None: ...
