-- Add database constraints and key relationships.
USE ecommerce_bi;

ALTER TABLE customers
    ADD CONSTRAINT chk_customer_age CHECK (age >= 18 AND age <= 100),
    ADD CONSTRAINT uq_customers_email UNIQUE (email),
    ADD CONSTRAINT uq_customers_phone UNIQUE (phone);

ALTER TABLE products
    ADD CONSTRAINT chk_cost_price CHECK (cost_price >= 0),
    ADD CONSTRAINT chk_selling_price CHECK (selling_price >= 0),
    ADD CONSTRAINT chk_margin CHECK (selling_price >= cost_price);

ALTER TABLE orders
    ADD CONSTRAINT fk_orders_customer
        FOREIGN KEY (customer_id) REFERENCES customers(customer_id)
        ON UPDATE CASCADE ON DELETE CASCADE;

ALTER TABLE order_items
    ADD CONSTRAINT fk_order_items_order
        FOREIGN KEY (order_id) REFERENCES orders(order_id)
        ON UPDATE CASCADE ON DELETE CASCADE,
    ADD CONSTRAINT fk_order_items_product
        FOREIGN KEY (product_id) REFERENCES products(product_id)
        ON UPDATE CASCADE ON DELETE RESTRICT,
    ADD CONSTRAINT chk_order_items_quantity CHECK (quantity > 0),
    ADD CONSTRAINT chk_order_items_discount CHECK (discount >= 0 AND discount <= 1),
    ADD CONSTRAINT chk_order_items_total CHECK (total_amount >= 0);

ALTER TABLE payments
    ADD CONSTRAINT fk_payments_order
        FOREIGN KEY (order_id) REFERENCES orders(order_id)
        ON UPDATE CASCADE ON DELETE CASCADE,
    ADD CONSTRAINT chk_payment_status CHECK (payment_status IN ('Paid', 'Pending', 'Failed'));

ALTER TABLE shipping
    ADD CONSTRAINT fk_shipping_order
        FOREIGN KEY (order_id) REFERENCES orders(order_id)
        ON UPDATE CASCADE ON DELETE CASCADE,
    ADD CONSTRAINT chk_shipping_cost CHECK (shipping_cost >= 0),
    ADD CONSTRAINT chk_delivery_date CHECK (delivery_date >= ship_date);

ALTER TABLE returns
    ADD CONSTRAINT fk_returns_order
        FOREIGN KEY (order_id) REFERENCES orders(order_id)
        ON UPDATE CASCADE ON DELETE CASCADE,
    ADD CONSTRAINT chk_refund_amount CHECK (refund_amount >= 0);
