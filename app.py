import os
import sqlite3
import csv
import io
from flask import Flask, render_template, request, redirect, flash, Response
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
# The real key is set on the server, this one is only for local use
app.secret_key = os.environ.get("SECRET_KEY", "local-dev-key")
init_db()
migrate_database()

MAX_NUMBER = 1000000


# Used by both add and edit. Returns None if something is wrong.
def read_product_form():
    sku = request.form["sku"].strip().upper()
    name = request.form["name"].strip()
    category = request.form["category"].strip()

    if not sku or not name or not category:
        flash("SKU, name, and category cannot be empty.", "error")
        return None

    try:
        price = float(request.form["price"])
        quantity = int(request.form["quantity"])
        min_stock = int(request.form["min_stock"])
    except ValueError:
        flash("Price, quantity, and minimum stock must be valid numbers.", "error")
        return None

    for number in (price, quantity, min_stock):
        if not 0 <= number <= MAX_NUMBER:
            flash("Price, quantity, and minimum stock must be between 0 and 1,000,000.", "error")
            return None

    return sku, name, category, price, quantity, min_stock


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
    product = read_product_form()

    if product is None:
        return redirect("/")

    try:
        add_product(*product)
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
    sku = request.form["sku"].strip().upper()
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
    product = read_product_form()

    if product is None:
        return redirect("/")

    try:
        update_product(product_id, *product)

    except sqlite3.IntegrityError:
        flash("This SKU already exists. Please use a different SKU.", "error")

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
@app.route("/export-csv")
def export_csv():
    products = get_all_products()

    output = io.StringIO()
    writer = csv.writer(output)

    writer.writerow([
        "ID",
        "SKU",
        "Name",
        "Category",
        "Price",
        "Quantity",
        "Minimum Stock"
    ])

    writer.writerows(products)

    return Response(
        output.getvalue(),
        mimetype="text/csv",
        headers={
            "Content-Disposition": "attachment; filename=inventory.csv"
        }
    )
if __name__ == "__main__":
    app.run(debug=True)
