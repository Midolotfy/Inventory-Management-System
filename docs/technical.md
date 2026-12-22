# Technical Documentation

This document explains how our Inventory Management System is built.

## 1. Technologies

- **Python and Flask:** run the website
- **SQLite:** stores the data
- **HTML and CSS:** the pages and their design
- **pytest:** tests the code
- **GitHub Actions:** runs the tests automatically
- **PythonAnywhere:** hosts the website

## 2. How to run it

1. Install the packages: `python -m pip install -r requirements.txt`
2. Start the website: `python app.py`
3. Open http://127.0.0.1:5000 in a browser.

The database file `inventory.db` is created automatically the first time.

## 3. Project files

| File or folder | What it does |
|---|---|
| `app.py` | Handles the pages and forms |
| `database.py` | Reads and saves data |
| `schema.sql` | Creates the products table |
| `templates/` | The HTML pages |
| `static/style.css` | The design |
| `tests/` | The automated tests |
| `docs/` | The documents and scrum notes |

## 4. How it works

`app.py` receives a request from the browser and calls a function in `database.py`. That function reads or changes the database. Then `app.py` shows the page.

![Architecture diagram](diagrams/architecture.png)

For example, when the user sells a product:

1. The form sends the SKU and quantity to `/sell-product`.
2. `app.py` checks that the quantity is a whole number above zero.
3. `sell_product()` in `database.py` checks the stock, lowers the quantity and saves the sale in the history.
4. The user goes back to the dashboard and sees a message.

![Sequence diagram for selling a product](diagrams/sequence-sell-product.png)

### Class diagram

Our code uses functions, not classes, so this diagram shows the two Python files and the two database tables.

![Class diagram](diagrams/class.png)

### Checking the input

`read_product_form()` in `app.py` checks the form when a product is added or edited. It removes extra spaces, makes the SKU uppercase, and checks that no field is empty and that the numbers are between 0 and 1,000,000. If something is wrong, the user sees a message and nothing is saved.

## 5. Database

**`products`** stores the products.

| Column | Meaning |
|---|---|
| `id` | Product number, created automatically |
| `sku` | Unique product code |
| `name` | Product name |
| `category` | Product category |
| `price` | Price in EGP |
| `quantity` | Units in stock |
| `min_stock` | The level where the product counts as low stock |

**`stock_movements`** stores the history.

| Column | Meaning |
|---|---|
| `id` | Movement number, created automatically |
| `sku` | Product code |
| `product_name` | Product name |
| `quantity_changed` | How many units were added or removed |
| `movement_type` | Sale, Stock Increase or Stock Decrease |
| `movement_date` | Date and time |

## 6. Routes

| Address | What it does |
|---|---|
| `/` | Shows the dashboard, with search, filter and sort |
| `/add-product` | Adds a product |
| `/edit-product/<id>` | Shows the edit page and saves the changes |
| `/delete-product/<id>` | Deletes a product |
| `/sell-product` | Sells a product |
| `/low-stock` | Shows low stock products |
| `/stock-history` | Shows the stock history |
| `/export-csv` | Downloads all products as a CSV file |

## 7. Testing

Run the tests with `python -m pytest`.

The tests use a temporary database, so they do not change the real data. GitHub Actions also runs them on every pull request and every push to `main`.

## 8. Deployment

The website runs on PythonAnywhere: https://molotfy73.pythonanywhere.com/

To update it after a change is merged into `main`:

1. Open a Bash console on PythonAnywhere.
2. Run `cd ~/Inventory-Management-System` and then `git pull`.
3. Click Reload on the Web tab.

The live database is not on GitHub, so updating the website does not change its products.
