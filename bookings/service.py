from datetime import date

from sqlalchemy import and_, func, insert, or_, select

from bookings.models import Bookings
from datebase import async_session_maker
from rooms.models import Rooms
from service.base import BaseService


class BookingService(BaseService):
    model = Bookings

    @classmethod
    async def find_by_id(cls, model_id: int, user_id: int):
        return await cls.find_one_or_none(id=model_id, user_id=user_id)
    
    @classmethod
    async def add(
        cls,
        user_id: int,
        room_id: int,
        date_from: date,
        date_to: date,
    ):
       '''
       WITH booked_rooms AS (
            SELECT * FROM bookings
            WHERE room_id = 1 AND
            (date_from >= '2023-05-15' AND date_from <= '2023-06-20') OR
            (date_from <= '2023-05-15' AND date_to > '2023-05-15')
        )
        SELECT rooms.quantity - COUNT(booked_room.room_id) FROM rooms
        LEFT JOIN booked_rooms ON booked_rooms.room_id = rooms.id
        WHERE rooms.id = 1
        GROUP BY rooms.quantity, booked_rooms.room_id
       '''
       async with async_session_maker() as session:
        room = await session.execute(
            select(Rooms).where(Rooms.id == room_id).with_for_update()
        )
        room = room.scalar_one_or_none()
        if not room:
            return None
            
        booked_rooms = select(Bookings).where(
            and_(
                Bookings.room_id == room_id,
                or_(
                    and_(
                        Bookings.date_from >= date_from,
                        Bookings.date_from <= date_to
                    ),
                    and_(
                        Bookings.date_from <= date_from,
                        Bookings.date_to > date_from
                    ),
                )
            )
        ).cte("booked_rooms")
        '''
        SELECT rooms.quantity - COUNT(booked_room.room_id) FROM rooms
            LEFT JOIN booked_rooms ON booked_rooms.room_id = rooms.id
            WHERE rooms.id = 1
            GROUP BY rooms.quantity, booked_rooms.room_id
        '''                
        get_rooms_left = select(
            (Rooms.quantity - func.count(booked_rooms.c.room_id)).label("rooms_left")
                ).select_from(Rooms).join(
                    booked_rooms, booked_rooms.c.room_id == Rooms.id, isouter=True
                ).where(Rooms.id == room_id).group_by(
                    Rooms.quantity, booked_rooms.c.room_id
                )
        
        # print(rooms_left.compile(engine, compile_kwargs={"literal_binds": True}))

        rooms_left = await session.execute(get_rooms_left)
        rooms_left = rooms_left.scalar()

        if rooms_left > 0:
            get_price = select(Rooms.price).filter_by(id=room_id)
            price = await session.execute(get_price)
            price: int = price.scalar()
            add_booking = insert(Bookings).values(
                room_id=room_id,
                user_id=user_id,
                date_from=date_from,
                date_to=date_to,
                price=price,
            ).returning(Bookings)

            new_booking = await session.execute(add_booking)
            await session.commit()
            return new_booking.scalar()
        else:
           return None
