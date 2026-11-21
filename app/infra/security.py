import hashlib
import secrets
from datetime import UTC, datetime, timedelta
from uuid import uuid4

import jwt
from argon2 import PasswordHasher
from argon2.exceptions import VerifyMismatchError


class SecurityAdapter:
    def __init__(
        self,
        jwt_secret: str,
        jwt_issuer: str,
        jwt_audience: str,
        access_token_minutes: int = 15,
        refresh_token_days: int = 7,
        administrator_audience: str | None = None,
    ) -> None:
        self.jwt_secret = jwt_secret
        self.jwt_issuer = jwt_issuer
        self.jwt_audience = jwt_audience
        self.access_token_minutes = access_token_minutes
        self.refresh_token_days = refresh_token_days
        self.administrator_audience = (
            administrator_audience or f"{jwt_audience}-administrator"
        )
        self.password_hasher = PasswordHasher()

    def hash_password(self, password: str) -> str:
        return self.password_hasher.hash(password)

    def verify_password(self, password: str, password_hash: str) -> bool:
        try:
            return self.password_hasher.verify(password_hash, password)
        except VerifyMismatchError:
            return False

    def issue_access_token(
        self,
        *,
        subject: str,
        principal_type: str,
        permissions: list[str],
    ) -> str:
        if principal_type not in ("client", "administrator"):
            raise ValueError("Unknown principal type.")
        now = datetime.now(UTC)
        audience = (
            self.administrator_audience
            if principal_type == "administrator"
            else self.jwt_audience
        )
        payload = {
            "sub": subject,
            "principal_type": principal_type,
            "iss": self.jwt_issuer,
            "aud": audience,
            "iat": now,
            "exp": now + timedelta(minutes=self.access_token_minutes),
            "jti": str(uuid4()),
            "permissions": permissions,
        }
        return jwt.encode(payload, self.jwt_secret, algorithm="HS256")

    def validate_access_token(self, token: str) -> dict:
        options = {
            "require": ["sub", "principal_type", "iss", "aud", "iat", "exp", "jti"]
        }
        last_error: jwt.InvalidTokenError | None = None
        for audience in (self.jwt_audience, self.administrator_audience):
            try:
                claims = jwt.decode(
                    token,
                    self.jwt_secret,
                    algorithms=["HS256"],
                    issuer=self.jwt_issuer,
                    audience=audience,
                    options=options,
                )
                if (
                    claims["principal_type"] == "administrator"
                    and claims["aud"] != self.administrator_audience
                ):
                    continue
                if (
                    claims["principal_type"] == "client"
                    and claims["aud"] != self.jwt_audience
                ):
                    continue
                return claims
            except jwt.InvalidTokenError as error:
                last_error = error
        if last_error is not None:
            raise last_error
        raise jwt.InvalidTokenError("Invalid audience.")

    def create_refresh_token(self) -> tuple[str, str]:
        token = secrets.token_urlsafe(48)
        return token, self.hash_refresh_token(token)

    def hash_refresh_token(self, token: str) -> str:
        return hashlib.sha256(token.encode("utf-8")).hexdigest()
