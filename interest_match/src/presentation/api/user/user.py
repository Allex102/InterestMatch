from fastapi import APIRouter, Depends, status
from uuid import UUID

from interest_match.src.presentation.schemas.user.response import (
    RegisterResponse,
    LoginResponse,
    UserProfileResponse,
    UserShortResponse,
    UpdateUserResponse,
)
from interest_match.src.presentation.schemas.user.request import (
    UpdateUserRequest,
    LoginRequest,
    LogoutRequest,
    RegisterRequest,
)
from interest_match.src.presentation.dependencies.user.user import (
    get_uow,
    get_password_hasher,
    get_age_service,
    get_token_service,
    get_current_user,
)
from interest_match.src.application.use_cases.user.register import RegisterUserUseCase
from interest_match.src.application.use_cases.user.login import LoginUseCase
from interest_match.src.application.use_cases.user.logout import LogoutUseCase
from interest_match.src.application.use_cases.user.get import GetProfileUseCase
from interest_match.src.application.use_cases.user.update import UpdateProfileUseCase
from interest_match.src.application.use_cases.user.deactivate import (
    DeactivateUserUseCase,
)
from interest_match.src.application.dto.user import (
    RegisterUserRequestDTO,
    LoginRequestDTO,
    LogoutRequestDTO,
    UpdateUserRequestDTO,
)

router = APIRouter(tags=["entities"])


@router.post(
    "/register",
    response_model=RegisterResponse,
    status_code=status.HTTP_201_CREATED,
    summary="Register new user",
    description="Register a new user",
    responses={
        409: {"description": "Conflict: email or phone already registered"},
        422: {"description": "Validation error"},
    },
)
async def register(
    body: RegisterRequest,
    uow=Depends(get_uow),
    password_hasher=Depends(get_password_hasher),
    age_service=Depends(get_age_service),
) -> RegisterResponse:
    use_case = RegisterUserUseCase(
        uow=uow,
        password_hasher=password_hasher,
        age_service=age_service,
    )

    dto = RegisterUserRequestDTO(**body.model_dump())

    result = await use_case.execute(dto)

    return RegisterResponse.model_validate(result)


@router.post(
    "/login",
    response_model=LoginResponse,
    status_code=status.HTTP_200_OK,
    summary="User login",
    description="Authenticate user by email and password",
    responses={
        401: {"description": "Invalid credentials"},
        422: {"description": "Validation error"},
    },
)
async def login(
    body: LoginRequest,
    uow=Depends(get_uow),
    password_hasher=Depends(get_password_hasher),
    token_service=Depends(get_token_service),
) -> LoginResponse:
    use_case = LoginUseCase(
        uow=uow,
        password_hasher=password_hasher,
        token_service=token_service,
    )

    dto = LoginRequestDTO(**body.model_dump())

    result = await use_case.execute(dto)

    return LoginResponse.model_validate(result)


@router.post(
    "/logout",
    status_code=status.HTTP_204_NO_CONTENT,
    summary="User logout",
    description="Invalidate current refresh token.",
    responses={
        401: {"description": "Unauthorized - invalid or expired token"},
    },
)
async def logout(
    body: LogoutRequest,
    _=Depends(get_current_user),
    uow=Depends(get_uow),
    token_service=Depends(get_token_service),
) -> None:
    use_case = LogoutUseCase(
        uow=uow,
        token_service=token_service,
    )

    dto = LogoutRequestDTO(refresh_token=body.refresh_token)

    await use_case.execute(dto)


@router.get(
    "/profile",
    response_model=UserProfileResponse,
    status_code=status.HTTP_200_OK,
    summary="Get current user profile",
    description="Get detailed profile information",
    responses={
        401: {"description": "Unauthorized - missing or invalid token"},
    },
)
async def get_profile(
    current_user=Depends(get_current_user),
    uow=Depends(get_uow),
) -> UserProfileResponse:
    use_case = GetProfileUseCase(uow=uow)
    user = await use_case.execute(current_user.id)
    return UserProfileResponse.model_validate(user)


@router.get(
    "/{user_id}",
    response_model=UserShortResponse,
    status_code=status.HTTP_200_OK,
    summary="Get user profile by ID",
    description="Get basic profile information",
    responses={
        401: {"description": "Unauthorized - missing or invalid token"},
        404: {"description": "User not found"},
    },
)
async def get_user_profile(
    user_id: UUID,
    current_user=Depends(get_current_user),
    uow=Depends(get_uow),
) -> UserShortResponse:
    use_case = GetProfileUseCase(uow=uow)
    user = await use_case.execute(user_id)
    return UserShortResponse.model_validate(user)


@router.patch(
    "/profile",
    response_model=UpdateUserResponse,
    status_code=status.HTTP_200_OK,
    summary="Update current user profile",
    description="Update authenticated user profile",
    responses={
        401: {"description": "Unauthorized - missing or invalid token"},
        409: {"description": "Conflict: email or phone already registered"},
        422: {"description": "Validation error"},
    },
)
async def update_profile(
    body: UpdateUserRequest,
    current_user=Depends(get_current_user),
    uow=Depends(get_uow),
    age_service=Depends(get_age_service),
) -> UpdateUserResponse:
    use_case = UpdateProfileUseCase(uow=uow, age_service=age_service)
    dto = UpdateUserRequestDTO(**body.model_dump(exclude_none=True))
    result = await use_case.execute(current_user.id, dto)
    return UpdateUserResponse.model_validate(result)


@router.post(
    "/deactivate",
    status_code=status.HTTP_204_NO_CONTENT,
    summary="Deactivate user profile",
    description="Permanently deactivate ",
    responses={
        401: {"description": "Unauthorized - missing or invalid token"},
    },
)
async def deactivate_profile(
    current_user=Depends(get_current_user),
    uow=Depends(get_uow),
) -> None:
    use_case = DeactivateUserUseCase(uow=uow)
    await use_case.execute(current_user.id)
