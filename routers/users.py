
from fastapi import APIRouter, HTTPException, Depends, Query
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.exc import IntegrityError
from sqlalchemy import select, func, or_

from models import User, UpdateUser, UserResponse,UserListResponse

from dbEngine import (
    get_db,
    User as UserModel,
    insert_user,
    get_users,
    get_user,
    update_user,
    delete_user
)

from dependencies import get_current_admin


router = APIRouter(
    prefix="/users",
    tags=["Users"]
)


# GET ALL USERS - SEARCH, FILTER, PAGINATION
@router.get("", response_model=UserListResponse)
async def get_all_users(
    skip: int = Query(0, ge=0),
    limit: int = Query(10, ge=1, le=100),
    search: str | None = None,
    role: str | None = None,
    is_active: bool | None = None,
    current_user: UserModel = Depends(get_current_admin),
    db: AsyncSession = Depends(get_db)
):

    statement = select(UserModel)
    count_statement = select(func.count()).select_from(UserModel)

    if search:
        condition = or_(
            UserModel.full_name.ilike(f"%{search}%"),
            UserModel.email.ilike(f"%{search}%")
        )
        statement = statement.where(condition)
        count_statement = count_statement.where(condition)

    if role:
        statement = statement.where(UserModel.role == role)
        count_statement = count_statement.where(UserModel.role == role)

    if is_active is not None:
        statement = statement.where(UserModel.is_active == is_active)
        count_statement = count_statement.where(
            UserModel.is_active == is_active
        )

    total = await db.scalar(count_statement)

    result = await db.scalars(
        statement.order_by(UserModel.id).offset(skip).limit(limit)
    )

    users = result.all()

    return {
        "total": total,
        "skip": skip,
        "limit": limit,
        "users": [
            UserResponse.model_validate(user)
            for user in users
        ]
    }


# CREATE USER

@router.post("", status_code=201)
async def create_user(user: User):

    try:
        new_user = await insert_user(
            full_name=user.full_name,
            email=user.email,
            password=user.password
        )

        return {
            "message": "User registered successfully!",
            "user_id": new_user.id
        }

    except IntegrityError:
        raise HTTPException(
            status_code=409,
            detail="Email already exists"
        )


# GET USER BY ID - ADMIN ONLY
@router.get("/{user_id}", response_model=UserResponse)
async def get_user_by_id(
    user_id: int,
    current_user: UserModel = Depends(get_current_admin)
):

    user = await get_user(user_id)

    if user is None:
        raise HTTPException(
            status_code=404,
            detail="User not found"
        )

    return UserResponse.model_validate(user)


# UPDATE USER - ADMIN ONLY

@router.put("/{user_id}")
async def edit_user(
    user_id: int,
    user: UpdateUser,
    current_user: UserModel = Depends(get_current_admin)
):

    try:
        updated_user = await update_user(
            user_id=user_id,
            full_name=user.full_name,
            email=user.email,
            password=user.password,
            is_active=user.is_active
        )

        if updated_user is None:
            raise HTTPException(
                status_code=404,
                detail="User not found"
            )

        return {
            "message": "User updated successfully!",
            "user_id": updated_user.id
        }

    except IntegrityError:
        raise HTTPException(
            status_code=409,
            detail="Email already exists"
        )


# DELETE USER - ADMIN ONLY

@router.delete("/{user_id}")
async def remove_user(
    user_id: int,
    current_user: UserModel = Depends(get_current_admin)
):

    try:
        deleted = await delete_user(user_id)

        if not deleted:
            raise HTTPException(
                status_code=404,
                detail="User not found"
            )

        return {
            "message": "User deleted successfully!"
        }

    except IntegrityError:
        raise HTTPException(
            status_code=409,
            detail="Cannot delete user because related records exist"
        )
