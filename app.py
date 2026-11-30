from flask import Flask, render_template, request, redirect
from database import get_all_products, add_product

app = Flask(__name__)

@app.route("/")
def home():
    products = get_all_products()
    return render_template("index.html", products=products)

@app.route("/add-product", methods=["POST"])
def add_product_route():
    name = request.form["name"]
    category = request.form["category"]
    price = request.form["price"]
    quantity = request.form["quantity"]
    min_stock = request.form["min_stock"]

    add_product(name, category, price, quantity, min_stock)

    return redirect("/")