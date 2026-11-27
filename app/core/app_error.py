import logging


class AppError(Exception):
    """Ожидаемая прикладная ошибка без привязки к HTTP-фреймворку."""

    def __init__(self, status_code: int, message: str):
        """Выполняет операцию __init__; ошибки передаёт вызывающему слою."""
        try:
            super().__init__(message)
            self.status_code = status_code
            self.message = message
        except Exception:
            logging.getLogger(__name__).debug("Операция __init__ завершилась ошибкой")
            raise
