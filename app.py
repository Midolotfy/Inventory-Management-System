import sqlite3
from flask import Flask, render_template, request, redirect, flash
from database import (
    init_db,
    migrate_database,
    get_all_products,
    add_product,
    delete_product,
    get_product_by_id,
    update_product,
    search_products,
    search_products_by_category,
    get_low_stock_products,
    get_all_categories,
    filter_products_by_category,
    sell_product,
    get_inventory_summary,
    get_stock_movements
)

app = Flask(__name__)
app.secret_key = "inventory-secret-key"
init_db()
migrate_database()


@app.route("/")
def home():
    search_term = request.args.get("search", "")
    selected_category = request.args.get("category", "")
    selected_sort = request.args.get("sort", "")

    if search_term and selected_category:
        products = search_products_by_category(
            search_term, selected_category, selected_sort
        )

    elif selected_category:
        products = filter_products_by_category(
            selected_category, selected_sort
        )

    elif search_term:
        products = search_products(search_term, selected_sort)

    else:
        products = get_all_products(selected_sort)

    categories = get_all_categories()
    inventory_summary = get_inventory_summary()

    return render_template(
        "index.html",
        products=products,
        search_term=search_term,
        categories=categories,
        selected_category=selected_category,
        selected_sort=selected_sort,
        inventory_summary=inventory_summary
    )


@app.route("/add-product", methods=["POST"])
def add_product_route():
    sku = request.form["sku"]
    name = request.form["name"]
    category = request.form["category"]
    price = request.form["price"]
    quantity = request.form["quantity"]
    min_stock = request.form["min_stock"]

    try:
        add_product(sku, name, category, price, quantity, min_stock)
        flash("Product added successfully!", "success")

    except sqlite3.IntegrityError as error:
        error_message = str(error)

        if "UNIQUE constraint failed: products.sku" in error_message:
            flash("This SKU already exists. Please use a different SKU.", "error")

        elif "CHECK constraint failed" in error_message:
            flash("Invalid product details. Price, quantity, and minimum stock must be zero or greater.", "error")

        else:
            flash("Could not add product. Please check the product details.", "error")

    return redirect("/")


@app.route("/sell-product", methods=["POST"])
def sell_product_route():
    sku = request.form["sku"].strip()
    quantity = request.form["quantity"]

    try:
        quantity = int(quantity)

        if quantity <= 0:
            flash("Quantity must be greater than zero.", "error")
            return redirect("/")

        result = sell_product(sku, quantity)

        if result == "success":
            flash("Sale completed successfully!", "success")

        elif result == "not_found":
            flash("Product SKU not found.", "error")

        elif result == "insufficient_stock":
            flash("Not enough stock available.", "error")

    except ValueError:
        flash("Please enter a valid quantity.", "error")

    return redirect("/")


@app.route("/delete-product/<int:product_id>", methods=["POST"])
def delete_product_route(product_id):
    delete_product(product_id)
    return redirect("/")


@app.route("/edit-product/<int:product_id>")
def edit_product_route(product_id):
    product = get_product_by_id(product_id)

    if product is None:
        return "Product not found", 404

    return render_template("edit_product.html", product=product)


@app.route("/edit-product/<int:product_id>", methods=["POST"])
def update_product_route(product_id):
    sku = request.form["sku"]
    name = request.form["name"]
    category = request.form["category"]
    price = request.form["price"]
    quantity = request.form["quantity"]
    min_stock = request.form["min_stock"]

    update_product(product_id, sku, name, category, price, quantity, min_stock)

    return redirect("/")


@app.route("/low-stock")
def low_stock_route():
    products = get_low_stock_products()
    return render_template("low_stock.html", products=products)


@app.route("/stock-history")
def stock_history_route():
    movements = get_stock_movements()

    return render_template(
        "stock_history.html",
        movements=movements
    )
if __name__ == "__main__":
    app.run(debug=True)