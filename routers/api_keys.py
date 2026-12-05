
from fastapi import APIRouter, HTTPException, Depends, Query
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, func

from models import APIKey, UpdateAPIKey,APIKeyResponse,APIKeyListResponse
from dbEngine import (
    get_db,
    APIKey as APIKeyModel,
    insert_api_key,
    get_api_key,
    update_api_key,
    delete_api_key
)
from dependencies import get_current_admin, UserModel

router = APIRouter(
    prefix="/api-keys",
    tags=["API Keys"]
)


# CREATE API KEY - ADMIN ONLY
@router.post("", status_code=201)
async def create_api_key(
    api_key: APIKey,
    current_user: UserModel = Depends(get_current_admin)
):
    result = await insert_api_key(
        user_id=api_key.user_id,
        key_name=api_key.key_name
    )

    if result == "USER_NOT_FOUND":
        raise HTTPException(
            status_code=404,
            detail="User not found"
        )

    return {
        "message": "API Key created successfully!",
        "id": result["id"],
        "key_name": result["key_name"],
        "api_key": result["api_key"]
    }


# GET ALL API KEYS - FILTER, PAGINATION - ADMIN ONLY
@router.get("", response_model=APIKeyListResponse)  
async def get_all_api_keys(
    skip: int = Query(0, ge=0),
    limit: int = Query(10, ge=1, le=100),
    user_id: int | None = None,
    is_active: bool | None = None,
    current_user: UserModel = Depends(get_current_admin),
    db: AsyncSession = Depends(get_db)
):
    statement = select(APIKeyModel)
    count_statement = select(func.count()).select_from(APIKeyModel)

    if user_id is not None:
        statement = statement.where(
            APIKeyModel.user_id == user_id
        )
        count_statement = count_statement.where(
            APIKeyModel.user_id == user_id
        )

    if is_active is not None:
        statement = statement.where(
            APIKeyModel.is_active == is_active
        )
        count_statement = count_statement.where(
            APIKeyModel.is_active == is_active
        )

    total = await db.scalar(count_statement)

    result = await db.scalars(
        statement.order_by(APIKeyModel.id).offset(skip).limit(limit)
    )

    api_keys = result.all()

    return {
        "total": total,
        "skip": skip,
        "limit": limit,
        "api_keys": [
            {
                "id": key.id,
                "user_id": key.user_id,
                "key_name": key.key_name,
                "is_active": key.is_active,
                "created_at": key.created_at
            }
            for key in api_keys
        ]
    }


# GET API KEY BY ID - ADMIN ONLY
@router.get("/{api_key_id}", response_model=APIKeyResponse)
async def get_api_key_by_id(
    api_key_id: int,
    current_user: UserModel = Depends(get_current_admin)
):
    api_key = await get_api_key(api_key_id)

    if api_key is None:
        raise HTTPException(
            status_code=404,
            detail="API Key not found"
        )

    return {
        "id": api_key.id,
        "user_id": api_key.user_id,
        "key_name": api_key.key_name,
        "is_active": api_key.is_active,
        "created_at": api_key.created_at
    }


# UPDATE API KEY - ADMIN ONLY
@router.put("/{api_key_id}")
async def edit_api_key(
    api_key_id: int,
    api_key: UpdateAPIKey,
    current_user: UserModel = Depends(get_current_admin)
):
    updated_api_key = await update_api_key(
        api_key_id=api_key_id,
        key_name=api_key.key_name,
        is_active=api_key.is_active
    )

    if updated_api_key is None:
        raise HTTPException(
            status_code=404,
            detail="API Key not found"
        )

    return {
        "message": "API Key updated successfully!",
        "id": updated_api_key.id,
        "key_name": updated_api_key.key_name,
        "is_active": updated_api_key.is_active
    }


# DELETE API KEY - ADMIN ONLY
@router.delete("/{api_key_id}")
async def remove_api_key(
    api_key_id: int,
    current_user: UserModel = Depends(get_current_admin)
):
    deleted = await delete_api_key(api_key_id)

    if not deleted:
        raise HTTPException(
            status_code=404,
            detail="API Key not found"
        )

    return {
        "message": "API Key deleted successfully!"
    }
