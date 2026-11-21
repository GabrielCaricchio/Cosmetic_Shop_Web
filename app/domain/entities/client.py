from dataclasses import dataclass
from uuid import UUID


@dataclass(frozen=True, slots=True)
class Client:
    id: UUID
    email: str
    password_hash: str

    def __post_init__(self) -> None:
        object.__setattr__(self, "email", self.email.strip().lower())
