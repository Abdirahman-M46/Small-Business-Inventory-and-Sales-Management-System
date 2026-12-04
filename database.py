
import sqlite3
from pathlib import Path

# Database file location
DB_PATH = Path(__file__).parent / "data" / "inventory.db"


# =====================================
# DATABASE CONNECTION
# =====================================

def get_connection():
    return sqlite3.connect(DB_PATH)


# =====================================
# INITIALIZE DATABASE
# =====================================

def initialize_db():

    DB_PATH.parent.mkdir(parents=True, exist_ok=True)

    conn = get_connection()
    cursor = conn.cursor()

    # Create products table
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS products (
            product_id INTEGER PRIMARY KEY AUTOINCREMENT,
            product_name TEXT NOT NULL,
            category TEXT NOT NULL,
            purchase_price REAL NOT NULL,
            selling_price REAL NOT NULL,
            quantity INTEGER NOT NULL,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    """)

    # Create sales table
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS sales (
            sale_id INTEGER PRIMARY KEY AUTOINCREMENT,
            product_id INTEGER NOT NULL,
            quantity_sold INTEGER NOT NULL,
            unit_price REAL NOT NULL,
            purchase_price_at_sale REAL NOT NULL,
            total_amount REAL NOT NULL,
            sale_date TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY (product_id) REFERENCES products(product_id)
        )

        
    """)


    # Check existing sales table columns
    cursor.execute("PRAGMA table_info(sales)")

    columns = [
        column[1]
        for column in cursor.fetchall()
    ]

    # Add purchase price column if missing
    if "purchase_price_at_sale" not in columns:

        cursor.execute("""
            ALTER TABLE sales
            ADD COLUMN purchase_price_at_sale REAL NOT NULL DEFAULT 0
        """)


    conn.commit()
    conn.close()


# =====================================
# ADD PRODUCT
# =====================================

def add_product(name, category, purchase_price, selling_price, quantity):

    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute("""
        INSERT INTO products
        (product_name, category, purchase_price, selling_price, quantity)
        VALUES (?, ?, ?, ?, ?)
    """, (name, category, purchase_price, selling_price, quantity))

    conn.commit()

    product_id = cursor.lastrowid

    conn.close()

    return product_id


# =====================================
# GET ALL PRODUCTS
# =====================================

def get_products():

    conn = get_connection()
    conn.row_factory = sqlite3.Row

    cursor = conn.cursor()

    cursor.execute("""
        SELECT * FROM products
        ORDER BY product_id
    """)

    products = [dict(row) for row in cursor.fetchall()]

    conn.close()

    return products


# =====================================
# UPDATE PRODUCT
# =====================================

def update_product(
    product_id,
    name,
    category,
    purchase_price,
    selling_price,
    quantity
):

    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute("""
        UPDATE products
        SET product_name = ?,
            category = ?,
            purchase_price = ?,
            selling_price = ?,
            quantity = ?
        WHERE product_id = ?
    """, (
        name,
        category,
        purchase_price,
        selling_price,
        quantity,
        product_id
    ))

    conn.commit()
    conn.close()


# =====================================
# DELETE PRODUCT
# =====================================

def delete_product(product_id):

    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute("""
        DELETE FROM products
        WHERE product_id = ?
    """, (product_id,))

    conn.commit()
    conn.close()



# =====================================
# RECORD A SALE
# =====================================

def record_sale(product_id, quantity_sold):

    conn = get_connection()
    cursor = conn.cursor()

    try:
        # Get product information
        cursor.execute("""
            SELECT selling_price,purchase_price, quantity
            FROM products
            WHERE product_id = ?
        """, (product_id,))

        product = cursor.fetchone()

        # Check whether product exists
        if product is None:
            raise ValueError("Product not found.")

        selling_price, purchase_price, available_stock = product

        # Validate available stock
        if quantity_sold <= 0:
            raise ValueError("Quantity sold must be greater than zero.")

        if quantity_sold > available_stock:
            raise ValueError("Insufficient stock available.")

        # Calculate total sale amount
        total_amount = selling_price * quantity_sold
      
        
        
        
        # Record the sale
        cursor.execute("""
            INSERT INTO sales
            (product_id, quantity_sold, unit_price,purchase_price_at_sale, total_amount)
            VALUES (?, ?, ?, ?, ?)
        """, (
            product_id,
            quantity_sold,
            selling_price,
            purchase_price,
            total_amount
        ))

     

        

        # Reduce product stock
        cursor.execute("""
            UPDATE products
            SET quantity = quantity - ?
            WHERE product_id = ?
        """, (quantity_sold, product_id))

        # Save both operations
        conn.commit()

        return total_amount

    except Exception:
        conn.rollback()
        raise

    finally:
        conn.close()



# =====================================
# GET SALES HISTORY
# =====================================

def get_sales():

    conn = get_connection()
    conn.row_factory = sqlite3.Row

    cursor = conn.cursor()

    cursor.execute("""
        SELECT
            sales.sale_id,
            products.product_name,
            sales.quantity_sold,
            sales.unit_price,
            sales.total_amount,
            sales.sale_date
        FROM sales
        INNER JOIN products
        ON sales.product_id = products.product_id
        ORDER BY sales.sale_id DESC
    """)

    sales = [dict(row) for row in cursor.fetchall()]

    conn.close()

    return sales


# =====================================
# GET SALES ANALYTICS
# =====================================

def get_sales_analytics():

    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute("""
        SELECT
            SUM(total_amount),
            SUM(quantity_sold * purchase_price_at_sale),
            SUM(quantity_sold)
        FROM sales
    """)

    result = cursor.fetchone()

    conn.close()

    revenue = result[0] or 0
    cost_of_goods_sold = result[1] or 0
    total_units_sold = result[2] or 0

    profit = revenue - cost_of_goods_sold

    return {
        "revenue": revenue,
        "cost_of_goods_sold": cost_of_goods_sold,
        "profit": profit,
        "total_units_sold": total_units_sold
    }


def get_low_stock_products():

    conn = get_connection()
    conn.row_factory = sqlite3.Row
    cursor = conn.cursor()

    cursor.execute("""
        SELECT *
        FROM products
        WHERE quantity <= 5
        ORDER BY quantity ASC
    """)

    products = [dict(row) for row in cursor.fetchall()]

    conn.close()

    return products

def get_sales_reports():

    conn = get_connection()
    conn.row_factory = sqlite3.Row
    cursor = conn.cursor()

    # Revenue trends by date
    cursor.execute("""
        SELECT
            DATE(sale_date) AS sale_date,
            SUM(total_amount) AS revenue
        FROM sales
        GROUP BY DATE(sale_date)
        ORDER BY sale_date
    """)

    revenue_trends = [
        dict(row) for row in cursor.fetchall()
    ]

    # Best-selling products
    cursor.execute("""
        SELECT
            products.product_name,
            SUM(sales.quantity_sold) AS units_sold,
            SUM(sales.total_amount) AS revenue
        FROM sales
        JOIN products
        ON sales.product_id = products.product_id
        GROUP BY products.product_id, products.product_name
        ORDER BY units_sold DESC
    """)

    best_sellers = [
        dict(row) for row in cursor.fetchall()
    ]

    # Sales by category
    cursor.execute("""
        SELECT
            products.category,
            SUM(sales.total_amount) AS revenue
        FROM sales
        JOIN products
        ON sales.product_id = products.product_id
        GROUP BY products.category
        ORDER BY revenue DESC
    """)

    category_sales = [
        dict(row) for row in cursor.fetchall()
    ]

    conn.close()

    return {
        "revenue_trends": revenue_trends,
        "best_sellers": best_sellers,
        "category_sales": category_sales
    }