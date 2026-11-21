from uuid import UUID

from pydantic import BaseModel, EmailStr, Field


class ClientRegistrationRequest(BaseModel):
    email: EmailStr = Field(max_length=320)
    password: str = Field(min_length=8, max_length=128)


class LoginRequest(BaseModel):
    email: EmailStr = Field(max_length=320)
    password: str = Field(min_length=1, max_length=128)


class AuthSessionResponse(BaseModel):
    access_token: str
    refresh_token: str
    token_type: str = "bearer"


class RefreshRequest(BaseModel):
    refresh_token: str = Field(min_length=20, max_length=256)


class ClientResponse(BaseModel):
    id: UUID
    email: str


class RegistrationResponse(BaseModel):
    client: ClientResponse
    session: AuthSessionResponse


class CurrentPrincipalResponse(BaseModel):
    id: UUID
    principal_type: str
    permissions: list[str] = Field(default_factory=list)
