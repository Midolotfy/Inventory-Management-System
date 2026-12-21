import database

MOUSE = {
    "sku": "A-1",
    "name": "Mouse",
    "category": "Electronics",
    "price": "250",
    "quantity": "10",
    "min_stock": "5"
}

# These bugs are fixed. The tests make sure they don't come back.


def test_edit_to_existing_sku(client, products):
    response = client.post("/edit-product/1", data=MOUSE)
    assert response.status_code < 500


def test_edit_to_negative_price(client, products):
    data = MOUSE.copy()
    data["price"] = "-1"
    response = client.post("/edit-product/3", data=data)
    assert response.status_code < 500


def test_add_negative_price_message(client):
    data = MOUSE.copy()
    data["price"] = "-1"
    response = client.post("/add-product", data=data, follow_redirects=True)
    assert "This SKU already exists" not in response.text


def test_sell_sku_added_with_space(client):
    data = MOUSE.copy()
    data["sku"] = "A-1 "
    client.post("/add-product", data=data)
    client.post("/sell-product", data={"sku": "A-1 ", "quantity": "1"})
    assert database.get_product_by_id(1)[5] == 9


def test_edit_to_existing_sku_message(client, products):
    response = client.post("/edit-product/1", data=MOUSE, follow_redirects=True)
    assert "This SKU already exists" in response.text
    assert database.get_product_by_id(1)[1] == "C-3"


def test_add_huge_quantity(client):
    data = MOUSE.copy()
    data["quantity"] = "5000000000000000000"
    response = client.post("/add-product", data=data, follow_redirects=True)
    assert "must be between 0 and 1,000,000" in response.text
    assert database.get_all_products() == []


def test_add_text_price(client):
    data = MOUSE.copy()
    data["price"] = "abc"
    response = client.post("/add-product", data=data, follow_redirects=True)
    assert "must be valid numbers" in response.text
    assert database.get_all_products() == []


def test_add_quantity_1e2(client):
    data = MOUSE.copy()
    data["quantity"] = "1e2"
    response = client.post("/add-product", data=data, follow_redirects=True)
    assert "must be valid numbers" in response.text


def test_add_blank_product(client):
    data = MOUSE.copy()
    data["name"] = " "
    response = client.post("/add-product", data=data, follow_redirects=True)
    assert "cannot be empty" in response.text
    assert database.get_all_products() == []


def test_sku_capital_letters(client):
    data = MOUSE.copy()
    client.post("/add-product", data=data)
    data["sku"] = "a-1"
    response = client.post("/add-product", data=data, follow_redirects=True)
    assert "This SKU already exists" in response.text

    client.post("/sell-product", data={"sku": "a-1", "quantity": "1"})
    assert database.get_product_by_id(1)[5] == 9


def test_old_lowercase_sku(client):
    database.add_product("abc", "Pen", "Office", 5, 10, 2)
    database.migrate_database()
    assert database.get_product_by_id(1)[1] == "ABC"
