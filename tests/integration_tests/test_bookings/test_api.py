from httpx import AsyncClient
import pytest
import asyncio


async def test_concurrent_booking_does_not_overbook(authenticated_ac: AsyncClient):
    room_id = 1
    quantity = 5
    requests_count = 12
    async def book():
        return await authenticated_ac.post("/bookings", params={
            "room_id": room_id,
            "date_from": "2031-01-10",
            "date_to": "2031-01-15",
        })
    responses = await asyncio.gather(*[book() for _ in range(requests_count)])
    status_codes = [response.status_code for response in responses]
    assert status_codes.count(200) == quantity
    assert status_codes.count(409) == requests_count - quantity

@pytest.mark.parametrize("room_id,date_from,date_to,status_code", [
    *[(4, "2030-05-01", "2030-05-15", 200)]*8,
    (4, "2030-05-01", "2030-05-15", 409),
    (4, "2030-05-01", "2030-05-15", 409),
])
async def test_add_and_get_booking(room_id,date_from,date_to,status_code,
                                   authenticated_ac: AsyncClient):
    response = await authenticated_ac.post("/bookings", params={
        "room_id": room_id,
        "date_from": date_from,
        "date_to": date_to,
    })

    assert response.status_code == status_code