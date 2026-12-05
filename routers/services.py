
from fastapi import APIRouter, HTTPException, Depends, Query
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.exc import IntegrityError
from sqlalchemy import select, func
from models import Service, UpdateService, ServiceResponse, ServiceListResponse
from dbEngine import (
    get_db,
    Service as ServiceModel,
    insert_service,
    get_service,
    update_service,
    delete_service
)
from dependencies import get_current_admin, verify_api_key, UserModel

router = APIRouter(
    prefix="/services",
    tags=["Services"]
)


@router.get("", response_model=ServiceListResponse)
async def get_all_services(
    skip: int = Query(0, ge=0),
    limit: int = Query(10, ge=1, le=100),
    search: str | None = None,
    is_active: bool | None = None,
    db: AsyncSession = Depends(get_db)
):
    statement = select(ServiceModel)
    count_statement = select(func.count()).select_from(ServiceModel)

    if search:
        condition = ServiceModel.name.ilike(f"%{search}%")
        statement = statement.where(condition)
        count_statement = count_statement.where(condition)

    if is_active is not None:
        statement = statement.where(ServiceModel.is_active == is_active)
        count_statement = count_statement.where(
            ServiceModel.is_active == is_active
        )

    total = await db.scalar(count_statement)

    result = await db.scalars(
        statement.order_by(ServiceModel.id).offset(skip).limit(limit)
    )

    services = result.all()

    return {
        "total": total,
        "skip": skip,
        "limit": limit,
        "services": services
    }

@router.get("/{service_id}", response_model=ServiceResponse)
async def get_service_by_id(
    service_id: int,
    db: AsyncSession = Depends(get_db),
    api_key = Depends(verify_api_key)
):
    statement = select(ServiceModel).where(
        ServiceModel.id == service_id
    )

    service = await db.scalar(statement)

    if service is None:
        raise HTTPException(
            status_code=404,
            detail="Service not found"
        )

    return service


# CREATE SERVICE - ADMIN ONLY

@router.post("", status_code=201)
async def create_service(
    service: Service,
    current_user: UserModel = Depends(get_current_admin)
):
    try:
        new_service = await insert_service(
            name=service.name,
            description=service.description
        )

        return {
            "message": "Service created successfully!",
            "service_id": new_service.id
        }

    except IntegrityError:
        raise HTTPException(
            status_code=409,
            detail="Service name already exists"
        )


# UPDATE SERVICE - ADMIN ONLY

@router.put("/{service_id}")
async def edit_service(
    service_id: int,
    service: UpdateService,
    current_user: UserModel = Depends(get_current_admin)
):
    try:
        updated_service = await update_service(
            service_id=service_id,
            name=service.name,
            description=service.description,
            is_active=service.is_active
        )

        if updated_service is None:
            raise HTTPException(
                status_code=404,
                detail="Service not found"
            )

        return {
            "message": "Service updated successfully!",
            "service_id": updated_service.id
        }

    except IntegrityError:
        raise HTTPException(
            status_code=409,
            detail="Service name already exists"
        )


# DELETE SERVICE - ADMIN ONLY

@router.delete("/{service_id}")
async def remove_service(
    service_id: int,
    current_user: UserModel = Depends(get_current_admin)
):
    try:
        deleted = await delete_service(service_id)

        if not deleted:
            raise HTTPException(
                status_code=404,
                detail="Service not found"
            )

        return {
            "message": "Service deleted successfully!"
        }

    except IntegrityError:
        raise HTTPException(
            status_code=409,
            detail="Cannot delete service because it has existing appointments"
        )
