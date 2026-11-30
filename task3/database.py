
import sqlite3

from pathlib import Path

# Database location
BASE_DIR = Path(__file__).resolve().parent.parent
DB_PATH = BASE_DIR / "data" / "orders.db"


# Create database and orders table
def create_database():

    DB_PATH.parent.mkdir(parents=True, exist_ok=True)

    connection = sqlite3.connect(DB_PATH)

    cursor = connection.cursor()

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS orders (
            order_id INTEGER PRIMARY KEY,
            customer_id INTEGER,
            product TEXT,
            status TEXT
        )
    """)

    # Insert sample orders
    orders = [
        (1042, 2, "Premium Software", "Out for delivery"),
        (1043, 1, "Basic Software", "Processing"),
        (1044, 3, "Enterprise Software", "Delivered")
    ]

    cursor.executemany("""
        INSERT OR IGNORE INTO orders
        VALUES (?, ?, ?, ?)
    """, orders)

    connection.commit()
    connection.close()


# Retrieve order status
def get_order_status(order_id):

    connection = sqlite3.connect(DB_PATH)

    cursor = connection.cursor()

    cursor.execute(
        "SELECT order_id, customer_id, product, status FROM orders WHERE order_id = ?",
        (order_id,)
    )

    result = cursor.fetchone()

    connection.close()

    if result is None:
        return {
            "error": f"Order {order_id} not found"
        }

    return {
        "order_id": result[0],
        "customer_id": result[1],
        "product": result[2],
        "status": result[3]
    }


if __name__ == "__main__":

    create_database()

    print("Database created successfully!")

    print(get_order_status(1042))
