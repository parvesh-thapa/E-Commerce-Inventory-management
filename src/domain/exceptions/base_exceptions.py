"""Base exception classes for domain layer"""


class DomainException(Exception):
    """
    Base exception for all domain-related errors.
    
    All domain exceptions inherit from this to allow
    catching all domain errors at the API layer.
    """
    pass

