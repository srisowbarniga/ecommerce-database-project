USE ecommerce_db;

-- Q1. Top 5 best-selling products by units sold (JOIN + GROUP BY)
SELECT p.name, SUM(oi.quantity) AS units_sold, SUM(oi.quantity*oi.unit_price) AS revenue
FROM order_items oi
JOIN products p ON p.product_id = oi.product_id
JOIN orders o   ON o.order_id = oi.order_id
WHERE o.status <> 'CANCELLED'
GROUP BY p.product_id, p.name
ORDER BY units_sold DESC
LIMIT 5;

-- Q2. Monthly revenue (excluding cancelled orders)
SELECT DATE_FORMAT(ordered_at,'%Y-%m') AS month, COUNT(*) AS orders, SUM(total_amount) AS revenue
FROM orders
WHERE status <> 'CANCELLED'
GROUP BY month
ORDER BY month;

-- Q3. Revenue by top-level category (self-join on categories)
SELECT COALESCE(parent.name, c.name) AS top_category,
       SUM(oi.quantity*oi.unit_price) AS revenue
FROM order_items oi
JOIN orders o     ON o.order_id = oi.order_id AND o.status <> 'CANCELLED'
JOIN products p   ON p.product_id = oi.product_id
JOIN categories c ON c.category_id = p.category_id
LEFT JOIN categories parent ON parent.category_id = c.parent_id
GROUP BY top_category
ORDER BY revenue DESC;

-- Q4. Customers who have never placed an order (LEFT JOIN)
SELECT c.customer_id, c.full_name, c.email
FROM customers c
LEFT JOIN orders o ON o.customer_id = c.customer_id
WHERE o.order_id IS NULL;

-- Q5. Repeat customers with lifetime spend (HAVING)
SELECT c.full_name, COUNT(o.order_id) AS orders, SUM(o.total_amount) AS lifetime_value
FROM customers c
JOIN orders o ON o.customer_id = c.customer_id AND o.status <> 'CANCELLED'
GROUP BY c.customer_id, c.full_name
HAVING COUNT(o.order_id) > 1
ORDER BY lifetime_value DESC;

-- Q6. Low-stock products that need restocking (catalog management)
SELECT product_id, name, stock FROM products WHERE stock < 10 AND is_active ORDER BY stock;

-- Q7. Average rating and review count per product (subquery in WHERE)
SELECT p.name, ROUND(AVG(r.rating),2) AS avg_rating, COUNT(*) AS reviews
FROM reviews r JOIN products p ON p.product_id = r.product_id
GROUP BY p.product_id, p.name
HAVING COUNT(*) >= 2
ORDER BY avg_rating DESC, reviews DESC;

-- Q8. Products priced above the average price of their own category (correlated subquery)
SELECT p.name, p.price
FROM products p
WHERE p.price > (SELECT AVG(p2.price) FROM products p2 WHERE p2.category_id = p.category_id)
ORDER BY p.price DESC;

-- Q9. Payment method split and failure rate
SELECT method, COUNT(*) AS payments,
       SUM(status='FAILED') AS failed,
       ROUND(100*SUM(status='FAILED')/COUNT(*),1) AS failure_pct
FROM payments GROUP BY method ORDER BY payments DESC;

-- Q10. Products never ordered (NOT EXISTS)
SELECT p.product_id, p.name
FROM products p
WHERE NOT EXISTS (SELECT 1 FROM order_items oi WHERE oi.product_id = p.product_id);

-- Q11. Each customer's biggest order (window function, MySQL 8+)
SELECT * FROM (
  SELECT c.full_name, o.order_id, o.total_amount,
         RANK() OVER (PARTITION BY o.customer_id ORDER BY o.total_amount DESC) AS rnk
  FROM orders o JOIN customers c ON c.customer_id = o.customer_id
) t WHERE rnk = 1;

-- Q12. Index demo: compare EXPLAIN with and without idx_orders_date
--      (FK indexes cannot be dropped, so we use the date index for the demo)
EXPLAIN SELECT * FROM orders WHERE ordered_at BETWEEN '2026-03-01' AND '2026-03-31';
-- ALTER TABLE orders DROP INDEX idx_orders_date;
-- EXPLAIN SELECT * FROM orders WHERE ordered_at BETWEEN '2026-03-01' AND '2026-03-31';  -- type=ALL (full scan), rows ~85
-- CREATE INDEX idx_orders_date ON orders(ordered_at);                                   -- type=range, fewer rows
