class MaintenanceError(ValueError):
    pass


class ValidationError(MaintenanceError):
    pass


class InvalidTransitionError(MaintenanceError):
    pass


class NoTechnicianError(MaintenanceError):
    pass


class LockoutRequiredError(MaintenanceError):
    pass


class RepairRecordError(MaintenanceError):
    pass


class PartStockError(MaintenanceError):
    pass


class PriorityChangeNotAllowed(MaintenanceError):
    pass


class ResponseTargetError(MaintenanceError):
    pass
