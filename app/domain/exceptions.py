class DomainError(Exception):
    """Base class for expected business-rule errors."""


class ProductNotFound(DomainError):
    pass


class InsufficientStock(DomainError):
    pass


class InvalidCart(DomainError):
    pass


class InvalidStateTransition(DomainError):
    pass


class PermissionDenied(DomainError):
    pass


class EmailAlreadyUsed(DomainError):
    pass


class InvalidCredentials(DomainError):
    pass


class AdministratorInactive(DomainError):
    pass


class RefreshTokenInvalid(DomainError):
    pass
