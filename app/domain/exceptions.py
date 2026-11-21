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
