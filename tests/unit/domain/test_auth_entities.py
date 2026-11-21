from uuid import uuid4

from app.domain.entities.administrator import Administrator
from app.domain.entities.client import Client


def test_client_normalizes_email() -> None:
    client = Client(
        id=uuid4(),
        email="  User.Example@Example.COM ",
        password_hash="hash",
    )

    assert client.email == "user.example@example.com"


def test_administrator_starts_active_and_keeps_separate_identity() -> None:
    administrator = Administrator(
        id=uuid4(),
        email="Admin@Example.COM",
        password_hash="hash",
        permissions=("orders:read",),
    )

    assert administrator.email == "admin@example.com"
    assert administrator.is_active
    assert administrator.permissions == ("orders:read",)
