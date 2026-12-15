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

    cursor.execute("""
    SELECT id, sku, name, category, price, quantity, min_stock
    FROM products
""")

    products = cursor.fetchall()

    connection.close()

    return products

def add_product(sku, name, category, price, quantity, min_stock):
    connection = get_connection()

    try:
        cursor = connection.cursor()

        cursor.execute("""
            INSERT INTO products (sku, name, category, price, quantity, min_stock)
            VALUES (?, ?, ?, ?, ?, ?)
        """, (sku, name, category, price, quantity, min_stock))

        connection.commit()

    except sqlite3.IntegrityError:
        connection.rollback()
        raise

    finally:
        connection.close()

def update_product(product_id, sku, name, category, price, quantity, min_stock):
    connection = get_connection()
    cursor = connection.cursor()

    cursor.execute("""
        UPDATE products
        SET sku = ?, name = ?, category = ?, price = ?, quantity = ?, min_stock = ?
        WHERE id = ?
    """, (sku, name, category, price, quantity, min_stock, product_id))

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
        SELECT id, sku, name, category, price, quantity, min_stock
        FROM products
        WHERE sku LIKE ? OR name LIKE ? OR category LIKE ?
    """, (
        '%' + search_term + '%',
        '%' + search_term + '%',
        '%' + search_term + '%'
    ))

    products = cursor.fetchall()
    connection.close()

    return products

def get_low_stock_products():
    connection = get_connection()
    cursor = connection.cursor()

    cursor.execute("""
        SELECT id, sku, name, category, price, quantity, min_stock
        FROM products
        WHERE quantity <= min_stock
        ORDER BY quantity ASC
    """)

    products = cursor.fetchall()
    connection.close()

    return products

def get_product_by_id(product_id):
    connection = get_connection()
    cursor = connection.cursor()

    cursor.execute("""
        SELECT id, sku, name, category, price, quantity, min_stock
        FROM products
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

def migrate_database():
    connection = get_connection()
    cursor = connection.cursor()

    cursor.execute("PRAGMA table_info(products)")
    columns = [column[1] for column in cursor.fetchall()]

    if "sku" not in columns:
        cursor.execute("""
            ALTER TABLE products
            ADD COLUMN sku TEXT NOT NULL DEFAULT ''
        """)

        cursor.execute("SELECT id FROM products")

        products = cursor.fetchall()

        for product in products:
            sku = f"LEGACY-{product[0]:04d}"

            cursor.execute("""
                UPDATE products
                SET sku = ?
                WHERE id = ?
            """, (sku, product[0]))

    cursor.execute("""
        CREATE UNIQUE INDEX IF NOT EXISTS idx_products_sku
        ON products(sku)
    """)

    connection.commit()
    connection.close()

def get_all_categories():
    connection = get_connection()
    cursor = connection.cursor()

    cursor.execute("""
        SELECT DISTINCT category
        FROM products
        ORDER BY category
    """)

    categories = cursor.fetchall()
    connection.close()

    return categories

def filter_products_by_category(category):
    connection = get_connection()
    cursor = connection.cursor()

    cursor.execute("""
        SELECT id, sku, name, category, price, quantity, min_stock
        FROM products
        WHERE category = ?
    """, (category,))

    products = cursor.fetchall()
    connection.close()

    return products

def sell_product(sku, quantity):
    connection = get_connection()
    cursor = connection.cursor()

    cursor.execute("""
        SELECT quantity
        FROM products
        WHERE sku = ?
    """, (sku,))

    product = cursor.fetchone()

    if product is None:
        connection.close()
        return "not_found"

    current_quantity = product[0]

    if quantity > current_quantity:
        connection.close()
        return "insufficient_stock"

    cursor.execute("""
        UPDATE products
        SET quantity = quantity - ?
        WHERE sku = ?
    """, (quantity, sku))

    connection.commit()
    connection.close()

    return "success"