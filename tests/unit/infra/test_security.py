from uuid import uuid4

import pytest
from jwt import InvalidTokenError

from app.infra.security import SecurityAdapter


def test_argon2_hash_is_not_deterministic_and_verifies() -> None:
    security = SecurityAdapter(
        jwt_secret="test-secret-at-least-32-characters",
        jwt_issuer="cosmetic-shop",
        jwt_audience="cosmetic-shop-api",
    )

    first = security.hash_password("StrongPassword1!")
    second = security.hash_password("StrongPassword1!")

    assert first != second
    assert security.verify_password("StrongPassword1!", first)
    assert not security.verify_password("WrongPassword1!", first)


def test_client_and_administrator_tokens_are_distinguished() -> None:
    security = SecurityAdapter(
        jwt_secret="test-secret-at-least-32-characters",
        jwt_issuer="cosmetic-shop",
        jwt_audience="cosmetic-shop-api",
    )
    client_id = uuid4()

    client_token = security.issue_access_token(
        subject=str(client_id),
        principal_type="client",
        permissions=[],
    )
    administrator_token = security.issue_access_token(
        subject=str(uuid4()),
        principal_type="administrator",
        permissions=["orders:read"],
    )

    assert security.validate_access_token(client_token)["principal_type"] == "client"
    assert (
        security.validate_access_token(administrator_token)["principal_type"]
        == "administrator"
    )


def test_manipulated_expired_issuer_and_audience_tokens_are_rejected() -> None:
    security = SecurityAdapter(
        jwt_secret="test-secret-at-least-32-characters",
        jwt_issuer="cosmetic-shop",
        jwt_audience="cosmetic-shop-api",
    )
    token = security.issue_access_token(
        subject=str(uuid4()),
        principal_type="client",
        permissions=[],
    )
    manipulated = f"{token[:-1]}{'A' if token[-1] != 'A' else 'B'}"

    with pytest.raises(InvalidTokenError):
        security.validate_access_token(manipulated)

    other_audience = SecurityAdapter(
        jwt_secret="test-secret-at-least-32-characters",
        jwt_issuer="cosmetic-shop",
        jwt_audience="other-api",
    )
    with pytest.raises(InvalidTokenError):
        other_audience.validate_access_token(token)

    expired_security = SecurityAdapter(
        jwt_secret="test-secret-at-least-32-characters",
        jwt_issuer="cosmetic-shop",
        jwt_audience="cosmetic-shop-api",
        access_token_minutes=0,
    )
    expired_token = expired_security.issue_access_token(
        subject=str(uuid4()),
        principal_type="client",
        permissions=[],
    )
    with pytest.raises(InvalidTokenError):
        expired_security.validate_access_token(expired_token)

    wrong_issuer = SecurityAdapter(
        jwt_secret="test-secret-at-least-32-characters",
        jwt_issuer="other-issuer",
        jwt_audience="cosmetic-shop-api",
    )
    with pytest.raises(InvalidTokenError):
        wrong_issuer.validate_access_token(token)


def test_unknown_principal_type_and_administrator_audience_are_distinct() -> None:
    security = SecurityAdapter(
        jwt_secret="test-secret-at-least-32-characters",
        jwt_issuer="cosmetic-shop",
        jwt_audience="cosmetic-shop-api",
        administrator_audience="cosmetic-shop-admin-api",
    )

    with pytest.raises(ValueError):
        security.issue_access_token(
            subject=str(uuid4()),
            principal_type="unknown",
            permissions=[],
        )

    administrator_token = security.issue_access_token(
        subject=str(uuid4()),
        principal_type="administrator",
        permissions=["orders:read"],
    )
    claims = security.validate_access_token(administrator_token)

    assert claims["aud"] == "cosmetic-shop-admin-api"
    assert claims["principal_type"] == "administrator"
