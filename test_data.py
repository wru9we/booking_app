import asyncio
import json
from datetime import datetime
from pathlib import Path

from sqlalchemy import func, insert, select

from datebase import async_session_maker
from hotels.models import Hotels
from rooms.models import Rooms
from users.models import Users
from bookings.models import Bookings

DATA = Path("tests")

def load(name: str):
    return json.loads((DATA / f"mock_{name}.json").read_text())

async def seed():
    async with async_session_maker() as session:

        hotels = load("hotels")
        rooms = load("rooms")
        users = load("users")
        bookings = load("bookings")
        for b in bookings:
            b["date_from"] = datetime.strptime(b["date_from"], "%Y-%m-%d").date()
            b["date_to"] = datetime.strptime(b["date_to"], "%Y-%m-%d").date()

        await session.execute(insert(Hotels).values(hotels))
        await session.execute(insert(Rooms).values(rooms))
        await session.execute(insert(Users).values(users))
        await session.execute(insert(Bookings).values(bookings))
        await session.commit()

if __name__ == "__main__":
    asyncio.run(seed())