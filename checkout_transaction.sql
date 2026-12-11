USE ecommerce_db;

-- Checkout for ONE product per call (keeps the demo simple).
-- Atomic: lock stock row -> validate -> create order + item + payment -> reduce stock -> COMMIT.
DROP PROCEDURE IF EXISTS place_order;
DELIMITER //
CREATE PROCEDURE place_order(
    IN p_customer INT, IN p_address INT, IN p_product INT,
    IN p_qty INT, IN p_method VARCHAR(20))
BEGIN
    DECLARE v_stock INT; DECLARE v_price DECIMAL(10,2); DECLARE v_order INT;
    DECLARE EXIT HANDLER FOR SQLEXCEPTION
    BEGIN
        ROLLBACK;
        RESIGNAL;
    END;

    START TRANSACTION;
        SELECT stock, price INTO v_stock, v_price
        FROM products WHERE product_id = p_product AND is_active = TRUE
        FOR UPDATE;                                   -- row lock prevents overselling

        IF v_stock IS NULL OR v_stock < p_qty THEN
            SIGNAL SQLSTATE '45000' SET MESSAGE_TEXT = 'Insufficient stock or product inactive';
        END IF;

        INSERT INTO orders(customer_id, address_id, status, total_amount)
        VALUES (p_customer, p_address, 'PAID', v_price * p_qty);
        SET v_order = LAST_INSERT_ID();

        INSERT INTO order_items(order_id, product_id, quantity, unit_price)
        VALUES (v_order, p_product, p_qty, v_price);

        INSERT INTO payments(order_id, method, status, paid_at)
        VALUES (v_order, p_method, 'SUCCESS', NOW());

        UPDATE products SET stock = stock - p_qty WHERE product_id = p_product;
    COMMIT;
    SELECT v_order AS new_order_id, 'ORDER PLACED' AS result;
END //
DELIMITER ;

-- ---- DEMO ----
SELECT product_id, name, stock FROM products WHERE product_id = 1;

-- 1) Success case
CALL place_order(1, 1, 1, 2, 'UPI');
SELECT product_id, name, stock FROM products WHERE product_id = 1;   -- stock reduced by 2

-- 2) Failure case: qty more than stock -> ROLLBACK, nothing is saved
CALL place_order(1, 1, 1, 9999, 'UPI');
SELECT COUNT(*) AS orders_after_failed_attempt FROM orders;           -- unchanged
