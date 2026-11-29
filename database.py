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