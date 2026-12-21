import sqlite3

import database


def test_data_is_kept_after_restart(products):
    database.init_db()
    database.migrate_database()
    assert len(database.get_all_products()) == 3


def test_old_database_gets_sku():
    # old version of the products table without the sku column
    connection = sqlite3.connect(database.DATABASE)
    connection.execute("DROP TABLE products")
    connection.execute("""
        CREATE TABLE products (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT,
            category TEXT,
            price REAL,
            quantity INTEGER,
            min_stock INTEGER
        )
    """)
    connection.execute("""
        INSERT INTO products (name, category, price, quantity, min_stock)
        VALUES ('Old Laptop', 'Electronics', 9000, 2, 1)
    """)
    connection.commit()
    connection.close()

    database.migrate_database()
    product = database.get_product_by_id(1)
    assert product[1] == "LEGACY-0001"
    assert product[2] == "Old Laptop"
