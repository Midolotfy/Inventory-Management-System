# Software Requirements Specification (SRS)

**Project:** Inventory Management System

**Team:** Mohammed Ahmed Lotfy (team leader), Youssef Hany Shell, Zeyad Shawky Farag, Karim Omar Fouad

## 1. Introduction

This document explains what our system should do. The system is a website that helps a small shop keep track of its products and stock.

There is one type of user: a shop employee. There is no login. Customers, suppliers and payments are not part of the project.

**SKU** means a unique code for each product, such as `PRD-001`.

## 2. Functional requirements

These are the things the user can do.

**Products**

1. The user can see all products and their details.
2. The user can add a product with a SKU, name, category, price, quantity and minimum stock.
3. The user can edit a product.
4. The user can delete a product after confirming.
5. Two products cannot have the same SKU. Small and capital letters count as the same, so `prd-001` is the same as `PRD-001`.
6. The system shows an error if a field is empty or a number is not valid.

**Dashboard**

7. The dashboard shows the number of products, the units in stock and the total inventory value.
8. Each product is marked as in stock, low stock or out of stock.

**Search and sort**

9. The user can search by SKU, name or category.
10. The user can filter products by category.
11. The user can sort products by name, price, quantity or SKU.

**Selling**

12. The user can sell a product by entering its SKU and a quantity.
13. The quantity in stock goes down after a sale.
14. The system refuses a sale if the SKU does not exist or there is not enough stock.

**Low stock and history**

15. The low stock page shows products that are at or below their minimum stock.
16. The history page shows stock added, stock removed and sales, with the date and time.

**Export**

17. The user can download all products as a CSV file.

## 3. Non-functional requirements

These describe how the system should work.

1. **Easy to use:** every main page can be opened from the navigation bar.
2. **Works on phones:** the pages fit small screens.
3. **Keeps data:** products and history are still there after a restart.
4. **Correct data:** price, quantity and minimum stock must be between 0 and 1,000,000.
5. **Secure:** user input cannot change the database commands.
6. **Tested:** the main features have automated tests.
7. **Online:** the website can be opened from a public link.

## 4. Use cases

![Use case diagram](diagrams/use-case.png)

**Add a product**

1. The user fills in the product form and clicks Add Product.
2. The system saves the product and shows a success message.
3. If the SKU already exists or the details are not valid, the system shows an error.

**Edit a product**

1. The user clicks Edit next to a product.
2. The user changes the details and clicks Save Changes.
3. The system saves the changes.
4. If the SKU belongs to another product or the details are not valid, the system shows an error.

**Delete a product**

1. The user clicks Delete next to a product.
2. The system asks the user to confirm.
3. The system removes the product.

**Find a product**

1. The user types a word, or chooses a category or sort order.
2. The user clicks Search.
3. The system shows the matching products.

**Sell a product**

1. The user enters the SKU and quantity and clicks Sell.
2. The system lowers the stock and saves the sale in the history.
3. If the SKU is wrong or there is not enough stock, the system shows an error.

**Check stock**

1. The user opens the Low Stock or Stock History page.
2. The system shows the low stock products or the list of stock changes.

**Export products**

1. The user clicks Export CSV on the dashboard.
2. The system downloads a file called `inventory.csv` with all the products.
