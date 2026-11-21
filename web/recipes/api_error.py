class APIError(Exception):
    """Хранит понятное сообщение и HTTP-статус ошибки API."""

    def __init__(self, message, status=502):
        self.status = status
        super().__init__(message)
