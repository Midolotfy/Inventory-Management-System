import pytest

import database

MOUSE = {
    "sku": "A-1",
    "name": "Mouse",
    "category": "Electronics",
    "price": "250",
    "quantity": "10",
    "min_stock": "5"
}

# These bugs are not fixed yet, so the tests are expected to fail (xfail).
# Remove the xfail line after fixing the bug.


@pytest.mark.xfail(strict=True)
def test_edit_to_existing_sku(client, products):
    response = client.post("/edit-product/1", data=MOUSE)
    assert response.status_code < 500


@pytest.mark.xfail(strict=True)
def test_edit_to_negative_price(client, products):
    data = MOUSE.copy()
    data["price"] = "-1"
    response = client.post("/edit-product/3", data=data)
    assert response.status_code < 500


@pytest.mark.xfail(strict=True)
def test_add_negative_price_message(client):
    data = MOUSE.copy()
    data["price"] = "-1"
    response = client.post("/add-product", data=data, follow_redirects=True)
    assert "This SKU already exists" not in response.text


@pytest.mark.xfail(strict=True)
def test_sell_sku_added_with_space(client):
    data = MOUSE.copy()
    data["sku"] = "A-1 "
    client.post("/add-product", data=data)
    client.post("/sell-product", data={"sku": "A-1 ", "quantity": "1"})
    assert database.get_product_by_id(1)[5] == 9
