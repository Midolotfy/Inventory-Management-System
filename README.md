# Inventory Management System

A website that helps a small shop keep track of its products and stock. We built it for our Software Engineering course.

Deployed website link: https://molotfy73.pythonanywhere.com/

## Features

- Add, edit and delete products
- Search, filter and sort products
- Sell a product by its SKU
- See which products are low on stock
- See the history of stock changes
- See the total number of products, units and inventory value
- Download all products as a CSV file

## How to run it

You need Python 3 and Git.

1. Download the project:

   ```
   git clone https://github.com/Midolotfy/Inventory-Management-System.git
   cd Inventory-Management-System
   ```

2. Create a virtual environment and turn it on:

   ```
   python -m venv venv
   venv\Scripts\activate
   ```

   On Mac or Linux, the second command is `source venv/bin/activate`.

3. Install the packages:

   ```
   python -m pip install -r requirements.txt
   ```

4. Start the website:

   ```
   python app.py
   ```

5. Open http://127.0.0.1:5000 in your browser.

To run the tests, use `python -m pytest`.

## Built with

Python, Flask, SQLite, HTML and CSS.

## Deployment

The website is hosted on PythonAnywhere. GitHub Actions runs the tests on every pull request and every push to `main`.

## Documents

- [Software Requirements Specification](docs/SRS.md)
- [Technical documentation](docs/technical.md)
- [Diagrams](docs/diagrams/)
- [Scrum notes](docs/scrum/)

## Team

- Mohammed Ahmed Lotfy
- Youssef Hany Shell
- Zeyad Shawky Farag
- Karim Omar Fouad
