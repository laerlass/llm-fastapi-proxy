from fastapi import APIRouter, Depends, status
from fastapi.security import OAuth2PasswordRequestForm

from app.api.deps import get_auth_usecase, get_current_user_id, handle_domain_errors
from app.schemas.auth import RegisterRequest, TokenResponse
from app.schemas.user import UserPublic
from app.usecases.auth import AuthUseCase

router = APIRouter(prefix="/auth", tags=["Auth & Profile"])


@router.post(
    "/register", response_model=UserPublic, status_code=status.HTTP_201_CREATED
)
async def register(
    request: RegisterRequest, auth_usecase: AuthUseCase = Depends(get_auth_usecase)
):
    """Регистрация нового пользователя в системе"""
    try:
        return await auth_usecase.register_user(request)
    except Exception as exc:
        handle_domain_errors(exc)


@router.post("/login", response_model=TokenResponse)
async def login(
    form_data: OAuth2PasswordRequestForm = Depends(),
    auth_usecase: AuthUseCase = Depends(get_auth_usecase),
):
    """Аутентификация пользователя и выдача JWT access токена (формат OAuth2)"""
    try:
        return await auth_usecase.login_user(
            email=form_data.username, plain_password=form_data.password
        )
    except Exception as exc:
        handle_domain_errors(exc)


@router.get("/me", response_model=UserPublic)
async def get_me(
    current_user_id: int = Depends(get_current_user_id),
    auth_usecase: AuthUseCase = Depends(get_auth_usecase),
):
    """Получение профиля текущего авторизованного пользователя"""
    try:
        return await auth_usecase.get_user_profile(current_user_id)
    except Exception as exc:
        handle_domain_errors(exc)