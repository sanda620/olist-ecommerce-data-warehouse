
DROP TABLE IF EXISTS warehouse.fact_sales;

CREATE TABLE warehouse.fact_sales AS

SELECT
    oi.order_id,
    oi.order_item_id,

    o.customer_id,
    oi.product_id,
    oi.seller_id,

    o.order_purchase_timestamp,

    oi.price,
    oi.freight_value

FROM staging.order_items oi

JOIN staging.orders o
    ON oi.order_id = o.order_id

WHERE o.order_status = 'delivered';
