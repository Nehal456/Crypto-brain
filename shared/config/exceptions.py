class ConstitutionError(Exception):
    """Base exception for Crypto Brain constitution failures."""


class ConstitutionFileError(ConstitutionError):
    """Raised when the constitution file cannot be loaded."""


class ConstitutionValidationError(ConstitutionError):
    """Raised when an immutable constitutional rule is violated."""