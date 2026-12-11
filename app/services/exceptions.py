class ServiceError(Exception):
    def __init__(self, message: str, status_code: int = 400) -> None:
        super().__init__(message)
        self.message = message
        self.status_code = status_code


class UnauthorizedError(ServiceError):
    def __init__(self, message: str = "Неверный логин или пароль") -> None:
        super().__init__(message, status_code=401)


class ForbiddenError(ServiceError):
    def __init__(self, message: str = "Доступ запрещён") -> None:
        super().__init__(message, status_code=403)


class NotFoundError(ServiceError):
    def __init__(self, message: str = "Объект не найден") -> None:
        super().__init__(message, status_code=404)
