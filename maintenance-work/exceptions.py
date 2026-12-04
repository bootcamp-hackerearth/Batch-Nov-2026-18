class MaintenanceError(Exception):
    """Base error for MFG-CP-06 maintenance rules."""


class PriorityRuleError(MaintenanceError, ValueError):
    """Raised when priority inputs violate R-01."""


class DispatchRuleError(MaintenanceError, LookupError):
    """Raised when technician dispatch violates R-03."""


class LockoutSafetyError(MaintenanceError, PermissionError):
    """Raised when LOTO rules (F-05 / R-04) are violated."""


class ClosureValidationError(MaintenanceError, ValueError):
    """Raised when work order closure rules (F-06, R-05, R-06) fail."""
