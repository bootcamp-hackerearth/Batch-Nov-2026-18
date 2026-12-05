# errors.py: Defines custom MaintenanceError exception hierarchy for domain validation and state errors.
# Raised by intake, workorder, and parts modules on rule violations.
class MaintenanceError(Exception):
    """Base exception for all MFG-CP-06 business rule failures."""

    def __init__(self, message, rule_id=''):
        self.rule_id = rule_id
        if rule_id:
            full_message = f'[{rule_id}] {message}'
        else:
            full_message = message
        super().__init__(full_message)


class ValidationError(MaintenanceError):
    """Raised when input values violate format or range checks."""


class InvalidTransitionError(MaintenanceError):
    """Raised when a work order state move or closed-priority change is invalid."""


class NoTechnicianError(MaintenanceError):
    """Raised when no qualified technician is available for dispatch."""


class LockoutRequiredError(MaintenanceError):
    """Raised when starting an energy-isolated asset without lock-out confirmation."""


class RepairRecordError(MaintenanceError):
    """Raised when closing a work order without a valid repair record."""


class PartStockError(MaintenanceError):
    """Raised when issuing parts fails due to insufficient stock."""

# End of errors.py: Exports MaintenanceError and 6 specialized exception subclasses.
