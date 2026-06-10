class AppError(Exception):
    """Base exception for all application errors."""


class UserNotFoundError(AppError):
    def __init__(self, user_id: str) -> None:
        self.user_id = user_id
        super().__init__(f"User '{user_id}' not found")


class UserAlreadyExistsError(AppError):
    def __init__(self, email: str) -> None:
        self.email = email
        super().__init__(f"User with email '{email}' already exists")


class AWSServiceError(AppError):
    def __init__(self, service: str, operation: str, original: Exception) -> None:
        self.service = service
        self.operation = operation
        self.original = original
        super().__init__(f"AWS {service}.{operation} failed: {original}")
