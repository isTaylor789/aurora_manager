from fastapi import APIRouter, Depends, Request, status

from src.conf.container import container
from src.dto.user_dtos import CreateUserDTO, UserResponseDTO, ProfileUserDTO, LoginDTO, LoginResponseDTO, UpdateUserDTO, DeleteUserDTO, DeleteResponseDTO
from src.middlewares.validation_middleware import create_validation_dependency
from src.mappers.response_mappers import to_created_response, to_success_response

router = APIRouter(
    prefix="/api/v1/users",
    tags=["Users"],
)

@router.post(
    "/create",
    status_code=status.HTTP_201_CREATED,
    summary="Create a new user",
    description="Registers a new user in the system",
)
async def create_user(
    dto: CreateUserDTO = Depends(
        create_validation_dependency(CreateUserDTO, "body")
    ),
):
    user = await container.user_service.create_user(
        name=dto.name,
        surname=dto.surname,
        nickname=dto.nickname,
        email=dto.email,
        password=dto.password,
    )

    user_response = UserResponseDTO.model_validate(user)

    return to_created_response(
        data=user_response,
        message="User created successfully",
    )


@router.get(
    "/profile/{identify}",
    status_code=status.HTTP_200_OK,
    summary="Get user profile",
    description="Retrieves a user profile by ID",
)
async def profile_user(
    dto: ProfileUserDTO = Depends(
        create_validation_dependency(ProfileUserDTO, "route")
    ),
):
    user = await container.user_service.profile(identify=dto.identify)

    user_response = UserResponseDTO.model_validate(user)

    return to_success_response(
        data=user_response,
        message="User profile retrieved successfully",
    )


@router.post(
    "/login",
    status_code=status.HTTP_200_OK,
    summary="User login",
    description="Authenticates a user and returns a JWT token",
)
async def login_user(
    dto: LoginDTO = Depends(
        create_validation_dependency(LoginDTO, "body")
    ),
):
    login_response = await container.user_service.login(
        email=dto.email,
        password=dto.password,
    )

    response = LoginResponseDTO.model_validate(login_response)

    return to_success_response(
        data=response,
        message="Login successful",
    )


@router.put(
    "/update",
    status_code=status.HTTP_200_OK,
    summary="Update user data",
    description="Updates user information (name, surname, nickname) after password verification",
)
async def update_user(
    dto: UpdateUserDTO = Depends(
        create_validation_dependency(UpdateUserDTO, "body")
    ),
):
    updated_user = await container.user_service.update_user(
        email=dto.email,
        password=dto.password,
        name=dto.name,
        surname=dto.surname,
        nickname=dto.nickname,
    )

    user_response = UserResponseDTO.model_validate(updated_user)

    return to_success_response(
        data=user_response,
        message="User updated successfully",
    )


@router.delete(
    "/delete",
    status_code=status.HTTP_200_OK,
    summary="Delete user account",
    description="Deletes a user after verifying their password",
)
async def delete_user(
    dto: DeleteUserDTO = Depends(
        create_validation_dependency(DeleteUserDTO, "body")
    ),
):
    message = await container.user_service.delete_user(
        user_id=dto.user_id,
        password=dto.password,
    )

    response = DeleteResponseDTO(message=message)

    return to_success_response(
        data=response,
        message=message,
    )

