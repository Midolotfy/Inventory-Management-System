import database


def test_low_stock_page(client, products):
    page = client.get("/low-stock").text
    assert "Mouse" in page
    assert "Water" in page
    assert "Laptop" not in page


def test_quantity_equal_to_minimum(client):
    database.add_product("P-1", "Pen", "Office", 5, 10, 10)
    page = client.get("/low-stock").text
    assert "Pen" in page


def test_no_low_stock_products(client):
    page = client.get("/low-stock").text
    assert "All products are above their minimum stock level." in page
