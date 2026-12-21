class ServiceError(Exception):
  """Domain/service error mapped to an HTTP status code by the API layer."""

  def __init__(self, message: str, status_code: int = 400):
    super().__init__(message)
    self.message = message
    self.status_code = status_code