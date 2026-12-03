class MaintenanceError(ValueError):
    pass


class PriorityChangeNotAllowed(MaintenanceError):
    pass


class ResponseTargetError(MaintenanceError):
    pass
