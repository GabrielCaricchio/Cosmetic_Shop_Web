from typing import Protocol
from uuid import UUID

from app.domain.entities.administrator import Administrator
from app.domain.entities.client import Client


class ClientRepository(Protocol):
    async def find_by_email(self, email: str) -> Client | None: ...

    async def find_by_id(self, client_id: UUID) -> Client | None: ...

    async def add(self, client: Client) -> None: ...


class AdministratorRepository(Protocol):
    async def find_by_email(self, email: str) -> Administrator | None: ...

    async def find_by_id(self, administrator_id: UUID) -> Administrator | None: ...
