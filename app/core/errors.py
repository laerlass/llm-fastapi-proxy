class AppError(Exception):
    """Базовое исключение для всего приложения llm-p"""

    pass


class ConflictError(AppError):
    """Ошибка конфликта (например, email уже зарегистрирован)"""

    pass


class UnauthorizedError(AppError):
    """Ошибка аутентификации (неверный пароль или токен отсутствует)"""

    pass


class ForbiddenError(AppError):
    """Ошибка уровня доступа (нет прав)"""

    pass


class NotFoundError(AppError):
    """Ошибка отсутствия ресурса в базе данных"""

    pass


class ExternalServiceError(AppError):
    """Ошибка при обращении к внешнему API (например, к OpenRouter)"""

    pass