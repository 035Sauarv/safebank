def test_history_shows_other_person(client):
    body = {"payment_id": "pay_1", "account_id": 1, "to_account_id": 2, "amount": 3000}
    client.post("/reserve", json=body)
    client.post("/reservations/pay_1/commit")

    ravi = client.get("/accounts/1/entries").json()
    aman = client.get("/accounts/2/entries").json()

    assert (ravi[0]["amount"], ravi[0]["other_person"]) == (-3000, "Aman")
    assert (aman[0]["amount"], aman[0]["other_person"]) == (3000, "Ravi")
