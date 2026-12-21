import pytest

import database


# use a temporary database so the real inventory.db is not changed
@pytest.fixture(autouse=True)
def temp_database(tmp_path, monkeypatch):
    monkeypatch.setattr(database, "DATABASE", str(tmp_path / "inventory.db"))
    database.init_db()
    database.migrate_database()


@pytest.fixture
def client():
    # imported here because app.py creates the database when imported
    from app import app
    app.config["TESTING"] = True
    return app.test_client()


@pytest.fixture
def products():
    database.add_product("C-3", "Laptop", "Electronics", 15000, 10, 3)
    database.add_product("B-2", "Water", "Drinks", 10, 0, 5)
    database.add_product("A-1", "Mouse", "Electronics", 250, 2, 5)
