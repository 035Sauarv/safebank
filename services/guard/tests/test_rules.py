def test_small_first_payment_is_allowed(guard):
    assert guard.pay(3000) == "ALLOW"


def test_large_first_payment_is_held(guard):
    assert guard.pay(5000) == "HOLD"


def test_small_payment_does_not_unlock_a_large_one(guard):
    assert guard.pay(3000) == "ALLOW"
    assert guard.pay(50000) == "HOLD"


def test_small_payments_add_up(guard):
    assert guard.pay(3000) == "ALLOW"
    assert guard.pay(3000) == "HOLD"


def test_receiver_is_trusted_after_a_day(guard):
    guard.pay(3000)
    guard.two_days_later()

    assert guard.pay(50000) == "ALLOW"


def test_sixth_payment_in_a_minute_is_blocked(guard):
    decisions = [guard.pay(100) for _ in range(6)]

    assert decisions == ["ALLOW"] * 5 + ["BLOCK"]


def test_daily_limit(guard):
    guard.pay(3000)
    guard.two_days_later()

    assert guard.pay(60000) == "ALLOW"
    assert guard.pay(60000) == "BLOCK"
