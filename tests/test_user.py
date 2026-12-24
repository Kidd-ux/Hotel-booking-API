async def test_reg(client):
    res = await client.post(
        "/register", json={"email": "test_user@gmail.com", "password": "password"}
    )
    assert res.status_code == 201
    assert res.json()["email"] == "test_user@gmail.com"
    assert "password" not in res.json()
    assert "hashed_password" not in res.json()

    res_2 = await client.post(
        "/register", json={"email": "test_user@gmail.com", "password": "password"}
    )
    assert res_2.status_code == 409
