def test_export_csv(client, products):
    response = client.get("/export-csv")
    assert response.status_code == 200
    assert "inventory.csv" in response.headers["Content-Disposition"]

    lines = response.text.splitlines()
    assert lines[0] == "ID,SKU,Name,Category,Price,Quantity,Minimum Stock"
    assert lines[1] == "1,C-3,Laptop,Electronics,15000.0,10,3"
    assert len(lines) == 4


def test_export_csv_with_no_products(client):
    lines = client.get("/export-csv").text.splitlines()
    assert len(lines) == 1
