import database


def get_names(products):
    names = []
    for product in products:
        names.append(product[2])
    return names


def test_search_by_name(client, products):
    page = client.get("/?search=lap").text
    assert "Laptop" in page
    assert "Mouse" not in page


def test_search_by_sku(client, products):
    page = client.get("/?search=A-1").text
    assert "Mouse" in page
    assert "Laptop" not in page


def test_search_no_results(client, products):
    page = client.get("/?search=zzz").text
    assert "Laptop" not in page
    assert "Water" not in page
    assert "Mouse" not in page


def test_filter_by_category(client, products):
    page = client.get("/?category=Electronics").text
    assert "Laptop" in page
    assert "Mouse" in page
    assert "Water" not in page


def test_search_in_category(client, products):
    # both Laptop and Water have the letter "a"
    page = client.get("/?search=a&category=Drinks").text
    assert "Water" in page
    assert "Laptop" not in page


def test_categories_not_repeated(products):
    assert database.get_all_categories() == [("Drinks",), ("Electronics",)]


def test_sort_by_name(products):
    names = get_names(database.get_all_products("name_asc"))
    assert names == ["Laptop", "Mouse", "Water"]

    names = get_names(database.get_all_products("name_desc"))
    assert names == ["Water", "Mouse", "Laptop"]


def test_sort_by_price(products):
    names = get_names(database.get_all_products("price_asc"))
    assert names == ["Water", "Mouse", "Laptop"]

    names = get_names(database.get_all_products("price_desc"))
    assert names == ["Laptop", "Mouse", "Water"]


def test_sort_by_quantity(products):
    names = get_names(database.get_all_products("quantity_asc"))
    assert names == ["Water", "Mouse", "Laptop"]

    names = get_names(database.get_all_products("quantity_desc"))
    assert names == ["Laptop", "Mouse", "Water"]


def test_sort_by_sku(products):
    names = get_names(database.get_all_products("sku_asc"))
    assert names == ["Mouse", "Water", "Laptop"]


def test_unknown_sort(products):
    names = get_names(database.get_all_products("abc"))
    assert names == ["Laptop", "Water", "Mouse"]


def test_sort_on_page(client, products):
    page = client.get("/?sort=price_asc").text
    assert page.index("Water") < page.index("Mouse") < page.index("Laptop")
