import database

KEYBOARD = {
    "sku": "K-1",
    "name": "Keyboard",
    "category": "Electronics",
    "price": "500",
    "quantity": "20",
    "min_stock": "5"
}


def test_home_page(client, products):
    response = client.get("/")
    assert response.status_code == 200
    assert "Laptop" in response.text
    assert "Water" in response.text
    assert "Mouse" in response.text


def test_inventory_summary(products):
    summary = database.get_inventory_summary()
    assert summary[0] == 3
    assert summary[1] == 12
    assert summary[2] == 150500


def test_status_badges(client, products):
    page = client.get("/").text
    assert "In stock" in page
    assert "Low stock" in page
    assert "Out of stock" in page


def test_add_product(client):
    response = client.post("/add-product", data=KEYBOARD, follow_redirects=True)
    assert "Product added successfully!" in response.text

    product = database.get_product_by_id(1)
    assert product == (1, "K-1", "Keyboard", "Electronics", 500, 20, 5)


def test_add_duplicate_sku(client):
    client.post("/add-product", data=KEYBOARD)
    response = client.post("/add-product", data=KEYBOARD, follow_redirects=True)
    assert "This SKU already exists" in response.text
    assert len(database.get_all_products()) == 1


def test_edit_page(client, products):
    response = client.get("/edit-product/1")
    assert response.status_code == 200
    assert "Laptop" in response.text


def test_edit_page_product_not_found(client):
    response = client.get("/edit-product/999")
    assert response.status_code == 404


def test_edit_product(client, products):
    client.post("/edit-product/1", data=KEYBOARD)
    product = database.get_product_by_id(1)
    assert product == (1, "K-1", "Keyboard", "Electronics", 500, 20, 5)


def test_delete_product(client, products):
    client.post("/delete-product/1")
    assert database.get_product_by_id(1) is None
    assert len(database.get_all_products()) == 2
