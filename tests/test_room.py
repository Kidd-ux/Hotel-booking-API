async def test_get_room(client):
    res = await client.get("/rooms")
    assert res.status_code == 200
    assert res.json() == []
