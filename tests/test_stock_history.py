import database


def edit_quantity(client, quantity):
    client.post("/edit-product/1", data={
        "sku": "C-3",
        "name": "Laptop",
        "category": "Electronics",
        "price": "15000",
        "quantity": quantity,
        "min_stock": "3"
    })


def test_empty_history(client):
    page = client.get("/stock-history").text
    assert "No stock movements recorded yet." in page


def test_history_after_adding(client):
    database.add_product("C-3", "Laptop", "Electronics", 15000, 10, 3)
    page = client.get("/stock-history").text
    assert "Laptop" in page
    assert "+10" in page
    assert "Stock Increase" in page


def test_history_after_sale(client, products):
    client.post("/sell-product", data={"sku": "C-3", "quantity": "3"})
    # the newest movement is first
    movement = database.get_stock_movements()[0]
    assert movement[1] == "C-3"
    assert movement[3] == 3
    assert movement[4] == "Sale"


def test_history_after_increasing_quantity(client, products):
    edit_quantity(client, 15)
    movement = database.get_stock_movements()[0]
    assert movement[3] == 5
    assert movement[4] == "Stock Increase"


def test_history_after_decreasing_quantity(client, products):
    edit_quantity(client, 4)
    movement = database.get_stock_movements()[0]
    assert movement[3] == 6
    assert movement[4] == "Stock Decrease"


def test_history_same_quantity(client, products):
    before = len(database.get_stock_movements())
    edit_quantity(client, 10)
    assert len(database.get_stock_movements()) == before
