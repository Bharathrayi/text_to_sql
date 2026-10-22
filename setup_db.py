import sqlite3

def init_database():
    conn = sqlite3.connect("ecommerce.db")
    cursor = conn.cursor()

    # Table 1: Customers
    cursor.execute("""
    CREATE TABLE IF NOT EXISTS customers (
        customer_id INTEGER PRIMARY KEY AUTOINCREMENT,
        name TEXT NOT NULL,
        email TEXT NOT NULL,
        city TEXT NOT NULL,
        signup_date DATE NOT NULL
    );
    """)

    # Table 2: Orders (linked by customer_id)
    cursor.execute("""
    CREATE TABLE IF NOT EXISTS orders (
        order_id INTEGER PRIMARY KEY AUTOINCREMENT,
        customer_id INTEGER NOT NULL,
        order_date DATE NOT NULL,
        amount REAL NOT NULL,
        status TEXT NOT NULL,
        FOREIGN KEY (customer_id) REFERENCES customers (customer_id)
    );
    """)

    # Clear existing rows to prevent duplicate inserts if run multiple times
    cursor.execute("DELETE FROM orders;")
    cursor.execute("DELETE FROM customers;")

    # Seed Customers
    customers_data = [
        ("Alice Johnson", "alice@example.com", "Hyderabad", "2025-01-10"),
        ("Bob Smith", "bob@example.com", "Bengaluru", "2025-02-14"),
        ("Charlie Lee", "charlie@example.com", "Mumbai", "2025-03-01"),
        ("Diana Prince", "diana@example.com", "Hyderabad", "2025-03-15"),
        ("Evan Wright", "evan@example.com", "Delhi", "2025-04-02")
    ]

    # Seed Orders
    orders_data = [
        (1, "2025-04-01", 12500.0, "DELIVERED"),
        (1, "2025-04-15", 3400.0, "DELIVERED"),
        (2, "2025-04-20", 22000.0, "DELIVERED"),
        (3, "2025-05-02", 4500.0, "CANCELLED"),
        (4, "2025-05-10", 18700.0, "DELIVERED"),
        (2, "2025-05-12", 5100.0, "DELIVERED"),
        (5, "2025-05-14", 8900.0, "PROCESSING")
    ]

    cursor.executemany(
        "INSERT INTO customers (name, email, city, signup_date) VALUES (?, ?, ?, ?)",
        customers_data
    )
    cursor.executemany(
        "INSERT INTO orders (customer_id, order_date, amount, status) VALUES (?, ?, ?, ?)",
        orders_data
    )

    conn.commit()
    conn.close()
    print("[SUCCESS] Database created and seeded successfully: ecommerce.db")

if __name__ == "__main__":
    init_database()