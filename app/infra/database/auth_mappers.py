from datetime import UTC, datetime

from app.domain.entities.administrator import Administrator
from app.domain.entities.client import Client
from app.infra.database.auth_models import AdministratorModel, ClientModel


def client_to_entity(model: ClientModel) -> Client:
    return Client(
        id=model.id,
        email=model.email,
        password_hash=model.password_hash,
    )


def client_to_model(client: Client) -> ClientModel:
    now = datetime.now(UTC)
    return ClientModel(
        id=client.id,
        email=client.email,
        password_hash=client.password_hash,
        created_at=now,
        updated_at=now,
    )


def administrator_to_entity(model: AdministratorModel) -> Administrator:
    return Administrator(
        id=model.id,
        email=model.email,
        password_hash=model.password_hash,
        permissions=tuple(model.permissions),
        is_active=model.is_active,
    )


def administrator_to_model(administrator: Administrator) -> AdministratorModel:
    now = datetime.now(UTC)
    return AdministratorModel(
        id=administrator.id,
        email=administrator.email,
        password_hash=administrator.password_hash,
        is_active=administrator.is_active,
        permissions=list(administrator.permissions),
        created_at=now,
        updated_at=now,
    )
