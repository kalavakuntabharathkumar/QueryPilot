"""Create a compact 11-table sales database with repeatable sample data."""
import sqlite3
from pathlib import Path

SCHEMA='''
CREATE TABLE customers (customer_id INTEGER PRIMARY KEY, customer_name TEXT NOT NULL, email TEXT, region TEXT);
CREATE TABLE employees (employee_id INTEGER PRIMARY KEY, employee_name TEXT NOT NULL, region TEXT);
CREATE TABLE categories (category_id INTEGER PRIMARY KEY, category_name TEXT NOT NULL);
CREATE TABLE suppliers (supplier_id INTEGER PRIMARY KEY, supplier_name TEXT NOT NULL, country TEXT);
CREATE TABLE products (product_id INTEGER PRIMARY KEY, product_name TEXT NOT NULL, category_id INTEGER REFERENCES categories, supplier_id INTEGER REFERENCES suppliers, unit_price REAL NOT NULL);
CREATE TABLE warehouses (warehouse_id INTEGER PRIMARY KEY, warehouse_name TEXT NOT NULL, region TEXT);
CREATE TABLE inventory (inventory_id INTEGER PRIMARY KEY, product_id INTEGER REFERENCES products, warehouse_id INTEGER REFERENCES warehouses, quantity INTEGER NOT NULL);
CREATE TABLE orders (order_id INTEGER PRIMARY KEY, customer_id INTEGER REFERENCES customers, employee_id INTEGER REFERENCES employees, order_date TEXT NOT NULL, status TEXT NOT NULL, total_amount REAL NOT NULL);
CREATE TABLE order_items (order_item_id INTEGER PRIMARY KEY, order_id INTEGER REFERENCES orders, product_id INTEGER REFERENCES products, quantity INTEGER NOT NULL, unit_price REAL NOT NULL);
CREATE TABLE payments (payment_id INTEGER PRIMARY KEY, order_id INTEGER REFERENCES orders, payment_date TEXT NOT NULL, amount REAL NOT NULL, payment_method TEXT);
CREATE TABLE returns (return_id INTEGER PRIMARY KEY, order_item_id INTEGER REFERENCES order_items, return_date TEXT NOT NULL, quantity INTEGER NOT NULL, reason TEXT);
'''

def seed(path=Path("data/sales.db")):
    path.parent.mkdir(parents=True,exist_ok=True)
    if path.exists(): path.unlink()
    with sqlite3.connect(path) as db:
        db.executescript(SCHEMA)
        db.executemany("INSERT INTO customers VALUES (?,?,?,?)",[(1,"Asha Rao","asha@example.test","South"),(2,"Ravi Kumar","ravi@example.test","North"),(3,"Mina Das","mina@example.test","West")])
        db.executemany("INSERT INTO employees VALUES (?,?,?)",[(1,"Nikhil","South"),(2,"Sara","North")])
        db.executemany("INSERT INTO categories VALUES (?,?)",[(1,"Hardware"),(2,"Office")])
        db.executemany("INSERT INTO suppliers VALUES (?,?,?)",[(1,"Acme Supply","India"),(2,"Northstar Traders","India")])
        db.executemany("INSERT INTO products VALUES (?,?,?,?,?)",[(1,"Laptop Stand",1,1,1200),(2,"Wireless Mouse",1,2,650),(3,"Notebook Pack",2,1,180),(4,"Desk Lamp",1,2,950)])
        db.executemany("INSERT INTO warehouses VALUES (?,?,?)",[(1,"Hyderabad Hub","South"),(2,"Delhi Hub","North")])
        db.executemany("INSERT INTO inventory VALUES (?,?,?,?)",[(1,1,1,20),(2,2,1,50),(3,3,2,100),(4,4,2,15)])
        db.executemany("INSERT INTO orders VALUES (?,?,?,?,?,?)",[(1,1,1,"2026-01-10","shipped",1850),(2,2,2,"2026-01-12","shipped",1200),(3,3,1,"2026-02-02","processing",1130),(4,1,2,"2026-02-08","shipped",950)])
        db.executemany("INSERT INTO order_items VALUES (?,?,?,?,?)",[(1,1,1,1,1200),(2,1,2,1,650),(3,2,1,1,1200),(4,3,3,1,180),(5,3,4,1,950),(6,4,4,1,950)])
        db.executemany("INSERT INTO payments VALUES (?,?,?,?,?)",[(1,1,"2026-01-10",1850,"card"),(2,2,"2026-01-12",1200,"upi"),(3,3,"2026-02-02",1130,"card"),(4,4,"2026-02-08",950,"upi")])
        db.executemany("INSERT INTO returns VALUES (?,?,?,?,?)",[(1,2,"2026-01-15",1,"Changed mind")])
    print(f"Created {path} with 11 tables.")
if __name__=="__main__": seed()
