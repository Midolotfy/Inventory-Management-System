import database


def sell(client, sku, quantity):
    data = {"sku": sku, "quantity": quantity}
    response = client.post("/sell-product", data=data, follow_redirects=True)
    return response.text


def test_sell_product(client, products):
    page = sell(client, "C-3", 3)
    assert "Sale completed successfully!" in page
    assert database.get_product_by_id(1)[5] == 7


def test_sell_all_stock(client, products):
    sell(client, "C-3", 10)
    assert database.get_product_by_id(1)[5] == 0


def test_sell_more_than_stock(client, products):
    page = sell(client, "C-3", 11)
    assert "Not enough stock available." in page
    assert database.get_product_by_id(1)[5] == 10


def test_sell_unknown_sku(client, products):
    page = sell(client, "X-9", 1)
    assert "Product SKU not found." in page


def test_sell_zero(client, products):
    page = sell(client, "C-3", 0)
    assert "Quantity must be greater than zero." in page


def test_sell_invalid_quantity(client, products):
    page = sell(client, "C-3", "abc")
    assert "Please enter a valid quantity." in page
