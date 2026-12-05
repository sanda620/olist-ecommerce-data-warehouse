
-- ============================================
-- PRIMARY KEY CONSTRAINTS
-- ============================================

ALTER TABLE warehouse.dim_customer
ADD CONSTRAINT pk_dim_customer
PRIMARY KEY (customer_id);

ALTER TABLE warehouse.dim_product
ADD CONSTRAINT pk_dim_product
PRIMARY KEY (product_id);

ALTER TABLE warehouse.dim_seller
ADD CONSTRAINT pk_dim_seller
PRIMARY KEY (seller_id);

ALTER TABLE warehouse.dim_date
ADD CONSTRAINT pk_dim_date
PRIMARY KEY (date_key);

ALTER TABLE warehouse.fact_sales
ADD CONSTRAINT pk_fact_sales
PRIMARY KEY (order_id, order_item_id);

ALTER TABLE warehouse.fact_payments
ADD CONSTRAINT pk_fact_payments
PRIMARY KEY (order_id, payment_sequential);


-- ============================================
-- FOREIGN KEY CONSTRAINTS
-- ============================================

ALTER TABLE warehouse.fact_sales
ADD CONSTRAINT fk_sales_customer
FOREIGN KEY (customer_id)
REFERENCES warehouse.dim_customer(customer_id);

ALTER TABLE warehouse.fact_sales
ADD CONSTRAINT fk_sales_product
FOREIGN KEY (product_id)
REFERENCES warehouse.dim_product(product_id);

ALTER TABLE warehouse.fact_sales
ADD CONSTRAINT fk_sales_seller
FOREIGN KEY (seller_id)
REFERENCES warehouse.dim_seller(seller_id);


-- ============================================
-- ADDITIONAL INDEXES
-- ============================================

-- Useful for payment-to-order joins.
CREATE INDEX idx_fact_payments_order_id
ON warehouse.fact_payments(order_id);

-- Useful for filtering and joining sales by customer.
CREATE INDEX idx_fact_sales_customer_id
ON warehouse.fact_sales(customer_id);

-- Useful for product analysis.
CREATE INDEX idx_fact_sales_product_id
ON warehouse.fact_sales(product_id);

-- Useful for seller analysis.
CREATE INDEX idx_fact_sales_seller_id
ON warehouse.fact_sales(seller_id);

-- Useful for order-level sales analysis.
CREATE INDEX idx_fact_sales_order_id
ON warehouse.fact_sales(order_id);
