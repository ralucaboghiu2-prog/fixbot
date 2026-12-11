from cart import total


def test_no_coupon():
    assert total([{"price": 10, "qty": 2}]) == 20


def test_coupon_below_threshold():
    assert total([{"price": 50, "qty": 1}], "SAVE10") == 50


def test_coupon_above_threshold():
    assert total([{"price": 60, "qty": 2}], "SAVE10") == 108.0


def test_coupon_exactly_100():
    assert total([{"price": 50, "qty": 2}], "SAVE10") == 90.0
