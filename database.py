
import os
import sqlite3
from datetime import datetime

# Full paths, so the app works no matter where it is started from
PROJECT_FOLDER = os.path.dirname(os.path.abspath(__file__))
DATABASE = os.path.join(PROJECT_FOLDER, "inventory.db")
SCHEMA = os.path.join(PROJECT_FOLDER, "schema.sql")


def init_db():
    connection = sqlite3.connect(DATABASE)

    with open(SCHEMA, "r") as file:
        sql_script = file.read()

    connection.executescript(sql_script)
    connection.close()

    print("Database created successfully!")


# Allowed sort options for the products list.
# Only these values can go into ORDER BY, so the user can't inject SQL.
SORT_OPTIONS = {
    "name_asc": "name COLLATE NOCASE ASC",
    "name_desc": "name COLLATE NOCASE DESC",
    "price_asc": "price ASC",
    "price_desc": "price DESC",
    "quantity_asc": "quantity ASC",
    "quantity_desc": "quantity DESC",
    "sku_asc": "sku ASC",
}


def get_order_by(sort_option):
    # Unknown or empty sort options fall back to the default order (by id)
    return SORT_OPTIONS.get(sort_option, "id ASC")


def get_connection():
    connection = sqlite3.connect(DATABASE)
    return connection


def get_all_products(sort_option=""):
    connection = get_connection()
    cursor = connection.cursor()

    cursor.execute("""
    SELECT id, sku, name, category, price, quantity, min_stock
    FROM products
    ORDER BY """ + get_order_by(sort_option))

    products = cursor.fetchall()
    connection.close()

    return products


def add_product(sku, name, category, price, quantity, min_stock):
    connection = get_connection()

    try:
        cursor = connection.cursor()

        quantity = int(quantity)

        cursor.execute("""
            INSERT INTO products (
                sku, name, category, price, quantity, min_stock
            )
            VALUES (?, ?, ?, ?, ?, ?)
        """, (sku, name, category, price, quantity, min_stock))

        if quantity > 0:
            cursor.execute("""
                INSERT INTO stock_movements (
                    sku,
                    product_name,
                    quantity_changed,
                    movement_type,
                    movement_date
                )
                VALUES (?, ?, ?, ?, ?)
            """, (
                sku,
                name,
                quantity,
                "Stock Increase",
                datetime.now().strftime("%Y-%m-%d %H:%M:%S")
            ))

        connection.commit()

    except Exception:
        connection.rollback()
        raise

    finally:
        connection.close()


def update_product(product_id, sku, name, category, price, quantity, min_stock):
    connection = get_connection()

    try:
        cursor = connection.cursor()

        cursor.execute("""
            SELECT quantity
            FROM products
            WHERE id = ?
        """, (product_id,))

        old_product = cursor.fetchone()

        if old_product is None:
            return

        old_quantity = old_product[0]
        new_quantity = int(quantity)

        cursor.execute("""
            UPDATE products
            SET sku = ?, name = ?, category = ?,
                price = ?, quantity = ?, min_stock = ?
            WHERE id = ?
        """, (
            sku, name, category, price,
            new_quantity, min_stock, product_id
        ))

        if new_quantity > old_quantity:
            movement_type = "Stock Increase"
            quantity_changed = new_quantity - old_quantity

        elif new_quantity < old_quantity:
            movement_type = "Stock Decrease"
            quantity_changed = old_quantity - new_quantity

        else:
            movement_type = None
            quantity_changed = 0

        if movement_type:
            cursor.execute("""
                INSERT INTO stock_movements (
                    sku,
                    product_name,
                    quantity_changed,
                    movement_type,
                    movement_date
                )
                VALUES (?, ?, ?, ?, ?)
            """, (
                sku,
                name,
                quantity_changed,
                movement_type,
                datetime.now().strftime("%Y-%m-%d %H:%M:%S")
            ))

        connection.commit()

    except Exception:
        connection.rollback()
        raise

    finally:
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


def search_products(search_term, sort_option=""):
    connection = get_connection()
    cursor = connection.cursor()

    cursor.execute("""
        SELECT id, sku, name, category, price, quantity, min_stock
        FROM products
        WHERE sku LIKE ? OR name LIKE ? OR category LIKE ?
        ORDER BY """ + get_order_by(sort_option), (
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

    # Make old SKUs uppercase. IGNORE skips a SKU if the uppercase one is taken.
    cursor.execute("UPDATE OR IGNORE products SET sku = UPPER(TRIM(sku))")

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS stock_movements (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            sku TEXT NOT NULL,
            product_name TEXT NOT NULL,
            quantity_changed INTEGER NOT NULL,
            movement_type TEXT NOT NULL CHECK (
                movement_type IN (
                    'Sale',
                    'Stock Increase',
                    'Stock Decrease'
                )
            ),
            movement_date TEXT NOT NULL
        )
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


def filter_products_by_category(category, sort_option=""):
    connection = get_connection()
    cursor = connection.cursor()

    cursor.execute("""
        SELECT id, sku, name, category, price, quantity, min_stock
        FROM products
        WHERE category = ?
        ORDER BY """ + get_order_by(sort_option), (category,))

    products = cursor.fetchall()
    connection.close()

    return products


def search_products_by_category(search_term, category, sort_option=""):
    connection = get_connection()
    cursor = connection.cursor()

    cursor.execute("""
        SELECT id, sku, name, category, price, quantity, min_stock
        FROM products
        WHERE (sku LIKE ? OR name LIKE ? OR category LIKE ?)
        AND category = ?
        ORDER BY """ + get_order_by(sort_option), (
        '%' + search_term + '%',
        '%' + search_term + '%',
        '%' + search_term + '%',
        category
    ))

    products = cursor.fetchall()
    connection.close()

    return products


def sell_product(sku, quantity):
    connection = get_connection()

    try:
        cursor = connection.cursor()

        cursor.execute("""
            SELECT name, quantity
            FROM products
            WHERE sku = ?
        """, (sku,))

        product = cursor.fetchone()

        if product is None:
            return "not_found"

        product_name = product[0]
        current_quantity = product[1]

        if quantity > current_quantity:
            return "insufficient_stock"

        cursor.execute("""
            UPDATE products
            SET quantity = quantity - ?
            WHERE sku = ?
        """, (quantity, sku))

        cursor.execute("""
            INSERT INTO stock_movements (
                sku,
                product_name,
                quantity_changed,
                movement_type,
                movement_date
            )
            VALUES (?, ?, ?, ?, ?)
        """, (
            sku,
            product_name,
            quantity,
            "Sale",
            datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        ))

        connection.commit()

        return "success"

    except Exception:
        connection.rollback()
        raise

    finally:
        connection.close()


def get_stock_movements():
    connection = get_connection()
    cursor = connection.cursor()

    cursor.execute("""
        SELECT
            id,
            sku,
            product_name,
            quantity_changed,
            movement_type,
            movement_date
        FROM stock_movements
        ORDER BY id DESC
    """)

    movements = cursor.fetchall()
    connection.close()

    return movements
