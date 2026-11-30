import sqlite3

def init_db():
    connection = sqlite3.connect("inventory.db")

    with open("schema.sql", "r") as file:
        sql_script = file.read()

    connection.executescript(sql_script)
    connection.close()

    print("Database created successfully!")


def get_connection():
    connection = sqlite3.connect("inventory.db")
    return connection

def get_all_products():
    connection = get_connection()

    cursor = connection.cursor()

    cursor.execute("SELECT * FROM products")

    products = cursor.fetchall()

    connection.close()

    return products

def add_product(name, category, price, quantity, min_stock):
    connection = get_connection()
    cursor = connection.cursor()

    cursor.execute("""
        INSERT INTO products (name, category, price, quantity, min_stock)
        VALUES (?, ?, ?, ?, ?)
    """, (name, category, price, quantity, min_stock))

    connection.commit()


    connection.close()

def update_product(product_id, name, category, price, quantity, min_stock):
    connection = get_connection()
    cursor = connection.cursor()

    cursor.execute("""
        UPDATE products
        SET name = ?, category = ?, price = ?, quantity = ?, min_stock = ?
        WHERE id = ?
    """, (name, category, price, quantity, min_stock, product_id))

    connection.commit()
    connection.close()


def delete_product(product_id):
    connection = get_connection()
    cursor = connection.cursor()

    cursor.execute("""
        DELETE FROM products
        WHERE id = ?
    """, (product_id,))

    connection.commit()
    connection.close()


def search_products(search_term):
    connection = get_connection()
    cursor = connection.cursor()

    cursor.execute("""
        SELECT * FROM products
        WHERE name LIKE ? OR category LIKE ?
    """, ('%' + search_term + '%', '%' + search_term + '%'))

    products = cursor.fetchall()

    connection.close()

    return products

def get_low_stock_products():
    connection = get_connection()
    cursor = connection.cursor()

    cursor.execute("""
        SELECT * FROM products
        WHERE quantity <= min_stock
    """)

    products = cursor.fetchall()
    connection.close()

    return products

def get_product_by_id(product_id):
    connection = get_connection()
    cursor = connection.cursor()

    cursor.execute("""
        SELECT * FROM products
        WHERE id = ?
    """, (product_id,))

    product = cursor.fetchone()
    connection.close()

    return product

def get_inventory_summary():
    connection = get_connection()
    cursor = connection.cursor()

    cursor.execute("""
        SELECT
            COUNT(*),
            COALESCE(SUM(quantity), 0),
            COALESCE(SUM(price * quantity), 0)
        FROM products
    """)

    summary = cursor.fetchone()
    connection.close()

    return summary
