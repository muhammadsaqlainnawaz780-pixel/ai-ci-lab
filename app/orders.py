def parse_orders(lines):
    """Turn lines like "1,pen,10,1.50" into a list of dicts
    with keys id, item, qty, price (correct types)."""
    orders = []
    for line in lines:
        parts = line.split(",")
        if len(parts) != 4:
            raise ValueError(f"Invalid order line: {line}")
        orders.append({
            "id": int(parts[0].strip()),
            "item": parts[1].strip(),
            "qty": int(parts[2].strip()),
            "price": float(parts[3].strip()),
        })
    return orders


def order_total(order):
    """Return qty * price rounded to 2 decimals."""
    return round(order["qty"] * order["price"], 2)
