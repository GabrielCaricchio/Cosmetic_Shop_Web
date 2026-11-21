from datetime import UTC, datetime
from uuid import UUID

from sqlalchemy import select, update
from sqlalchemy.ext.asyncio import AsyncSession

from app.application.auth import RefreshTokenRecord
from app.domain.entities.administrator import Administrator
from app.domain.entities.client import Client
from app.infra.database.auth_mappers import (
    administrator_to_entity,
    client_to_entity,
    client_to_model,
)
from app.infra.database.auth_models import (
    AdministratorModel,
    ClientModel,
    RefreshTokenModel,
)


class SqlAlchemyClientRepository:
    def __init__(self, session: AsyncSession) -> None:
        self.session = session

    async def find_by_email(self, email: str) -> Client | None:
        result = await self.session.execute(
            select(ClientModel).where(ClientModel.email == email.strip().lower())
        )
        model = result.scalar_one_or_none()
        return client_to_entity(model) if model is not None else None

    async def find_by_id(self, client_id: UUID) -> Client | None:
        model = await self.session.get(ClientModel, client_id)
        return client_to_entity(model) if model is not None else None

    async def add(self, client: Client) -> None:
        self.session.add(client_to_model(client))


class SqlAlchemyAdministratorRepository:
    def __init__(self, session: AsyncSession) -> None:
        self.session = session

    async def find_by_email(self, email: str) -> Administrator | None:
        result = await self.session.execute(
            select(AdministratorModel).where(
                AdministratorModel.email == email.strip().lower()
            )
        )
        model = result.scalar_one_or_none()
        return administrator_to_entity(model) if model is not None else None

    async def find_by_id(
        self,
        administrator_id: UUID,
    ) -> Administrator | None:
        model = await self.session.get(AdministratorModel, administrator_id)
        return administrator_to_entity(model) if model is not None else None


class SqlAlchemyRefreshRepository:
    def __init__(self, session: AsyncSession) -> None:
        self.session = session

    async def add(self, record: RefreshTokenRecord) -> None:
        self.session.add(
            RefreshTokenModel(
                token_hash=record.token_hash,
                family_id=record.family_id,
                principal_id=record.principal_id,
                principal_type=record.principal_type,
                expires_at=record.expires_at,
                is_revoked=record.is_revoked,
                created_at=datetime.now(UTC),
            )
        )

    async def find_by_hash(
        self,
        token_hash: str,
    ) -> RefreshTokenRecord | None:
        model = await self.session.get(RefreshTokenModel, token_hash)
        if model is None:
            return None
        return RefreshTokenRecord(
            token_hash=model.token_hash,
            family_id=model.family_id,
            principal_id=model.principal_id,
            principal_type=model.principal_type,
            expires_at=model.expires_at,
            is_revoked=model.is_revoked,
        )

    async def revoke_hash(self, token_hash: str) -> None:
        await self.session.execute(
            update(RefreshTokenModel)
            .where(RefreshTokenModel.token_hash == token_hash)
            .values(is_revoked=True)
        )

    async def revoke_family(self, family_id: str) -> None:
        await self.session.execute(
            update(RefreshTokenModel)
            .where(RefreshTokenModel.family_id == family_id)
            .values(is_revoked=True)
        )
