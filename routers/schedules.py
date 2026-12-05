
from datetime import date

from fastapi import APIRouter, HTTPException, Depends, Query
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.exc import IntegrityError
from sqlalchemy import select, func

from models import Schedule, UpdateSchedule, ScheduleResponse, ScheduleListResponse
from dbEngine import (
    get_db,
    Schedule as ScheduleModel,
    get_schedule,
    insert_schedule,
    update_schedule,
    delete_schedule
)
from dependencies import get_current_admin, UserModel

router = APIRouter(
    prefix="/schedules",
    tags=["Schedules"]
)


# GET ALL SCHEDULES - SEARCH, FILTER, PAGINATION
@router.get("", response_model=ScheduleListResponse)
async def get_all_schedules(
    skip: int = Query(0, ge=0),
    limit: int = Query(10, ge=1, le=100),
    official_id: int | None = None,
    schedule_date: date | None = None,
    is_available: bool | None = None,
    db: AsyncSession = Depends(get_db)
):
    statement = select(ScheduleModel)
    count_statement = select(func.count()).select_from(ScheduleModel)

    if official_id is not None:
        statement = statement.where(
            ScheduleModel.official_id == official_id
        )
        count_statement = count_statement.where(
            ScheduleModel.official_id == official_id
        )

    if schedule_date is not None:
        statement = statement.where(
            ScheduleModel.schedule_date == schedule_date
        )
        count_statement = count_statement.where(
            ScheduleModel.schedule_date == schedule_date
        )

    if is_available is not None:
        statement = statement.where(
            ScheduleModel.is_available == is_available
        )
        count_statement = count_statement.where(
            ScheduleModel.is_available == is_available
        )

    total = await db.scalar(count_statement)

    result = await db.scalars(
        statement.order_by(ScheduleModel.id).offset(skip).limit(limit)
    )

    schedules = result.all()

    return {
        "total": total,
        "skip": skip,
        "limit": limit,
        "schedules": schedules
    }


# GET SCHEDULE BY ID
@router.get("/{schedule_id}", response_model=ScheduleResponse)
async def get_schedule_by_id(schedule_id: int):
    schedule = await get_schedule(schedule_id)

    if schedule is None:
        raise HTTPException(
            status_code=404,
            detail="Schedule not found"
        )

    return schedule


# CREATE SCHEDULE - ADMIN ONLY

@router.post("", status_code=201)
async def create_schedule(
    schedule: Schedule,
    current_user: UserModel = Depends(get_current_admin)
):
    new_schedule = await insert_schedule(
        official_id=schedule.official_id,
        schedule_date=schedule.schedule_date,
        start_time=schedule.start_time,
        end_time=schedule.end_time,
        max_appointments=schedule.max_appointments
    )

    return {
        "message": "Schedule created successfully!",
        "schedule_id": new_schedule.id
    }


# UPDATE SCHEDULE - ADMIN ONLY

@router.put("/{schedule_id}")
async def edit_schedule(
    schedule_id: int,
    schedule: UpdateSchedule,
    current_user: UserModel = Depends(get_current_admin)
):
    updated_schedule = await update_schedule(
        schedule_id=schedule_id,
        schedule_date=schedule.schedule_date,
        start_time=schedule.start_time,
        end_time=schedule.end_time,
        max_appointments=schedule.max_appointments,
        is_available=schedule.is_available
    )

    if updated_schedule is None:
        raise HTTPException(
            status_code=404,
            detail="Schedule not found"
        )

    return {
        "message": "Schedule updated successfully!",
        "schedule_id": updated_schedule.id
    }


# DELETE SCHEDULE - ADMIN ONLY

@router.delete("/{schedule_id}")
async def remove_schedule(
    schedule_id: int,
    current_user: UserModel = Depends(get_current_admin)
):
    try:
        deleted = await delete_schedule(schedule_id)

        if not deleted:
            raise HTTPException(
                status_code=404,
                detail="Schedule not found"
            )

        return {
            "message": "Schedule deleted successfully!"
        }

    except IntegrityError:
        raise HTTPException(
            status_code=409,
            detail="Cannot delete schedule because it has existing appointments"
        )
