from fastapi import HTTPException

PAYMENT = {"payment_id": "pay_1", "to_account_id": 2, "amount": 1000}
SIGNATURE = {"sign_id": "abc", "credential": {}}


def test_payment_without_a_pin_is_refused(client, ledger):
    assert client.post("/payments", json=PAYMENT).status_code == 422
    assert ledger.calls == []


def test_wrong_pin_moves_no_money(client, ledger, monkeypatch):
    def refuse(*args):
        raise HTTPException(status_code=403, detail="Your approval could not be checked")

    monkeypatch.setattr("app.auth_client.check_signature", refuse)

    assert client.post("/payments", json=PAYMENT | SIGNATURE).status_code == 403
    assert ledger.calls == []


def test_pin_covers_receiver_and_amount(client, signed, monkeypatch):
    started = []
    monkeypatch.setattr(
        "app.auth_client.start_signature", lambda token, message: started.append(message)
    )
    client.post("/payments/start", json=PAYMENT)
    client.post("/payments", json=PAYMENT | SIGNATURE)

    assert started == signed == ["pay|pay_1|1|2|1000"]
