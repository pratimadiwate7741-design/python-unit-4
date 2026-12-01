"""Application-specific exceptions for the academic management system."""


class AcademicSystemError(Exception):
    """Base class for expected application errors."""


class ValidationError(AcademicSystemError):
    """Raised when user-provided or stored data fails validation."""


class DuplicateRecordError(AcademicSystemError):
    """Raised when a record identifier is already in use."""


class RecordNotFoundError(AcademicSystemError):
    """Raised when the requested record does not exist."""


class FileStorageError(AcademicSystemError):
    """Raised when CSV storage cannot be read or safely updated."""
