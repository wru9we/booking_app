import asyncio
from datetime import date

from fastapi import APIRouter, Depends, HTTPException, status
from fastapi_cache.decorator import cache
from pydantic import TypeAdapter

from bookings.schemas import SBooking
from bookings.service import BookingService
from tasks.tasks import send_booking_confirmation_template
from users.dependencies import get_current_user
from users.models import Users

router = APIRouter(
    prefix="/bookings",
    tags=["Бронирования"],
)


@router.get("")
@cache(expire=20)
async def get_my_bookings(user: Users = Depends(get_current_user)) -> list[SBooking]:
    return await BookingService.find_all(user_id=user["id"])


@router.get("/{booking_id}")
@cache(expire=10)
async def get_booking_id(booking_id: int, user: Users = Depends(get_current_user)) -> SBooking | None:
    my_booking = await BookingService.find_by_id(booking_id, user_id=user["id"])
    if not my_booking:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Бронирование не найдено")
    return my_booking


@router.post("")
async def add_booking(
    room_id: int,
    date_from: date,
    date_to: date,
    user: Users = Depends(get_current_user),
):
    booking = await BookingService.add(user["id"], room_id, date_from, date_to)
    if not booking:
        raise HTTPException(status_code=status.HTTP_409_CONFLICT)
    
    booking_dict = TypeAdapter(SBooking).validate_python(booking).model_dump()
    send_booking_confirmation_template.delay(booking_dict, user["email"])
    return booking_dict

@router.delete("/{booking_id}")
async def remove_booking(
    booking_id: int,
    current_user: Users = Depends(get_current_user),
):
    await BookingService.delete(id=booking_id, user_id=current_user.id)