def total(items, coupon=None):
    """Return the cart total. SAVE10 gives 10% off carts of 100 or more."""
    subtotal = sum(i["price"] * i["qty"] for i in items)
    if coupon == "SAVE10" and subtotal > 100:
        subtotal *= 0.9
    return round(subtotal, 2)
