-- Create indexes for frequent BI and reporting queries.
USE ecommerce_bi;

CREATE INDEX idx_orders_customer_id ON orders(customer_id);
CREATE INDEX idx_orders_order_date ON orders(order_date);
CREATE INDEX idx_orders_order_status ON orders(order_status);

CREATE INDEX idx_order_items_order_id ON order_items(order_id);
CREATE INDEX idx_order_items_product_id ON order_items(product_id);
CREATE INDEX idx_order_items_total_amount ON order_items(total_amount);

CREATE INDEX idx_products_category ON products(category);
CREATE INDEX idx_products_sub_category ON products(sub_category);
CREATE INDEX idx_products_brand ON products(brand);

CREATE INDEX idx_payments_order_id ON payments(order_id);
CREATE INDEX idx_payments_status ON payments(payment_status);
CREATE INDEX idx_payments_method ON payments(payment_method);

CREATE INDEX idx_shipping_order_id ON shipping(order_id);
CREATE INDEX idx_shipping_mode ON shipping(shipping_mode);
CREATE INDEX idx_shipping_cost ON shipping(shipping_cost);

CREATE INDEX idx_returns_order_id ON returns(order_id);
CREATE INDEX idx_returns_reason ON returns(return_reason);

CREATE INDEX idx_customers_city ON customers(city);
CREATE INDEX idx_customers_state ON customers(state);
