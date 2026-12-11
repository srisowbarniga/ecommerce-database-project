"""Generates charts from the ecommerce_db queries.
Usage:  pip install mysql-connector-python matplotlib
        set DB_USER / DB_PASS (defaults: root / empty), then:  python charts.py
"""
import os
import mysql.connector
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

con = mysql.connector.connect(host=os.getenv("DB_HOST", "localhost"),
                              user=os.getenv("DB_USER", "root"),
                              password=os.getenv("DB_PASS", ""),
                              database="ecommerce_db")
cur = con.cursor()

def run(sql):
    cur.execute(sql)
    rows = cur.fetchall()
    return [r[0] for r in rows], [float(r[1]) for r in rows]

def save(name):
    plt.tight_layout(); plt.savefig(f"charts/{name}.png", dpi=150); plt.close()

# 1. Monthly revenue
x, y = run("""SELECT DATE_FORMAT(ordered_at,'%Y-%m') m, SUM(total_amount) FROM orders
              WHERE status<>'CANCELLED' GROUP BY m ORDER BY m""")
plt.figure(figsize=(8, 4)); plt.plot(x, y, marker="o")
plt.title("Monthly Revenue (INR)"); plt.xticks(rotation=45); plt.ylabel("Revenue"); plt.grid(alpha=.3)
save("monthly_revenue")

# 2. Revenue by top-level category
x, y = run("""SELECT COALESCE(pa.name,c.name) cat, SUM(oi.quantity*oi.unit_price) rev
              FROM order_items oi JOIN orders o ON o.order_id=oi.order_id AND o.status<>'CANCELLED'
              JOIN products p ON p.product_id=oi.product_id
              JOIN categories c ON c.category_id=p.category_id
              LEFT JOIN categories pa ON pa.category_id=c.parent_id
              GROUP BY cat ORDER BY rev DESC""")
plt.figure(figsize=(7, 4)); plt.bar(x, y, color="#4C78A8")
plt.title("Revenue by Category (INR)"); plt.xticks(rotation=30)
save("revenue_by_category")

# 3. Top 5 products by units sold
x, y = run("""SELECT p.name, SUM(oi.quantity) u FROM order_items oi
              JOIN products p ON p.product_id=oi.product_id
              JOIN orders o ON o.order_id=oi.order_id AND o.status<>'CANCELLED'
              GROUP BY p.product_id, p.name ORDER BY u DESC LIMIT 5""")
plt.figure(figsize=(8, 4)); plt.barh(x[::-1], y[::-1], color="#F58518")
plt.title("Top 5 Products by Units Sold")
save("top_products")

# 4. Payment method split
x, y = run("SELECT method, COUNT(*) FROM payments GROUP BY method")
plt.figure(figsize=(5, 5)); plt.pie(y, labels=x, autopct="%1.0f%%")
plt.title("Payment Methods")
save("payment_methods")
print("Charts saved in charts/")
