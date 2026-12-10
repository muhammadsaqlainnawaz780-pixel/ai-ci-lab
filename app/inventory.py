def add_stock(stock, item, qty):
    if qty < 0:
        raise ValueError("qty must be non-negative")
    stock[item] = stock.get(item, 0) + qty
    return stock[item]


def remove_stock(stock, item, qty):
    if qty < 0:
        raise ValueError("qty must be non-negative")
    current = stock.get(item, 0)
    if qty > current:
        raise ValueError("insufficient stock")
    stock[item] = current - qty
    return stock[item]


def low_stock(stock, threshold):
    return [item for item, qty in stock.items() if qty <= threshold]
