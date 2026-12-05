
from fastapi import APIRouter, HTTPException, Depends, Query
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, func

from models import Notification, UpdateNotification,   NotificationResponse,     NotificationListResponse
from dbEngine import (
    get_db,
    Notification as NotificationModel,
    insert_notification,
    get_notification,
    update_notification,
    delete_notification
)
from dependencies import (
    get_current_user,
    get_current_admin,
    UserModel
)

router = APIRouter(
    prefix="/notifications",
    tags=["Notifications"]
)


# CREATE NOTIFICATION - ADMIN ONLY

@router.post("", status_code=201)
async def create_notification(
    notification: Notification,
    current_user: UserModel = Depends(get_current_admin)
):
    result = await insert_notification(
        user_id=notification.user_id,
        message=notification.message,
        appointment_id=notification.appointment_id
    )

    if result == "USER_NOT_FOUND":
        raise HTTPException(
            status_code=404,
            detail="User not found"
        )

    if result == "APPOINTMENT_NOT_FOUND":
        raise HTTPException(
            status_code=404,
            detail="Appointment not found"
        )

    return {
        "message": "Notification created successfully!",
        "notification_id": result.id
    }


# GET ALL NOTIFICATIONS - FILTER AND PAGINATION
@router.get("", response_model=NotificationListResponse)
async def get_all_notifications(
    skip: int = Query(0, ge=0),
    limit: int = Query(10, ge=1, le=100),
    user_id: int | None = None,
    appointment_id: int | None = None,
    is_read: bool | None = None,
    current_user: UserModel = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    statement = select(NotificationModel)
    count_statement = select(func.count()).select_from(NotificationModel)

    # RESIDENTS CAN ONLY SEE THEIR OWN NOTIFICATIONS
    if current_user.role == "resident":
        user_id = current_user.id

    # FILTER BY USER
    if user_id is not None:
        statement = statement.where(
            NotificationModel.user_id == user_id
        )
        count_statement = count_statement.where(
            NotificationModel.user_id == user_id
        )

    # FILTER BY APPOINTMENT
    if appointment_id is not None:
        statement = statement.where(
            NotificationModel.appointment_id == appointment_id
        )
        count_statement = count_statement.where(
            NotificationModel.appointment_id == appointment_id
        )

    # FILTER BY READ STATUS
    if is_read is not None:
        statement = statement.where(
            NotificationModel.is_read == is_read
        )
        count_statement = count_statement.where(
            NotificationModel.is_read == is_read
        )

    total = await db.scalar(count_statement)

    result = await db.scalars(
        statement.order_by(NotificationModel.id).offset(skip).limit(limit)
    )

    notifications = result.all()

    return {
        "total": total,
        "skip": skip,
        "limit": limit,
        "notifications": notifications
    }


# GET NOTIFICATION BY ID - OWNER OR ADMIN

@router.get("/{notification_id}")
async def get_notification_by_id(
    notification_id: int,
    current_user: UserModel = Depends(get_current_user)
):
    notification = await get_notification(notification_id)

    if notification is None:
        raise HTTPException(
            status_code=404,
            detail="Notification not found"
        )

    if (
        current_user.role != "admin"
        and notification.user_id != current_user.id
    ):
        raise HTTPException(
            status_code=403,
            detail="You are not allowed to view this notification"
        )

    return notification


# UPDATE NOTIFICATION - OWNER OR ADMIN
@router.get("/{notification_id}", response_model=NotificationResponse)
async def edit_notification(
    notification_id: int,
    notification: UpdateNotification,
    current_user: UserModel = Depends(get_current_user)
):
    existing_notification = await get_notification(notification_id)

    if existing_notification is None:
        raise HTTPException(
            status_code=404,
            detail="Notification not found"
        )

    if (
        current_user.role != "admin"
        and existing_notification.user_id != current_user.id
    ):
        raise HTTPException(
            status_code=403,
            detail="You are not allowed to update this notification"
        )

    updated_notification = await update_notification(
        notification_id=notification_id,
        is_read=notification.is_read
    )

    return {
        "message": "Notification updated successfully!",
        "notification_id": updated_notification.id,
        "is_read": updated_notification.is_read
    }


# DELETE NOTIFICATION - OWNER OR ADMIN

@router.delete("/{notification_id}")
async def remove_notification(
    notification_id: int,
    current_user: UserModel = Depends(get_current_user)
):
    notification = await get_notification(notification_id)

    if notification is None:
        raise HTTPException(
            status_code=404,
            detail="Notification not found"
        )

    if (
        current_user.role != "admin"
        and notification.user_id != current_user.id
    ):
        raise HTTPException(
            status_code=403,
            detail="You are not allowed to delete this notification"
        )

    await delete_notification(notification_id)

    return {
        "message": "Notification deleted successfully!"
    }
