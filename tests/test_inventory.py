import pytest
from app.inventory import add_stock, low_stock, remove_stock


@pytest.mark.core
def test_add_stock():
    stock = {}
    assert add_stock(stock, "pen", 5) == 5
    assert add_stock(stock, "pen", 3) == 8


@pytest.mark.core
def test_remove_stock():
    stock = {"pen": 10}
    assert remove_stock(stock, "pen", 4) == 6


@pytest.mark.core
def test_low_stock():
    stock = {"pen": 2, "book": 10, "ruler": 5}
    assert low_stock(stock, 5) == ["pen", "ruler"]


def test_remove_stock_exceeds_raises():
    stock = {"pen": 3}
    with pytest.raises(ValueError):
        remove_stock(stock, "pen", 5)


def test_add_negative_raises():
    with pytest.raises(ValueError):
        add_stock({}, "pen", -1)


def test_low_stock_empty():
    assert low_stock({}, 5) == []
