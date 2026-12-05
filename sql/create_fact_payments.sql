
DROP TABLE IF EXISTS warehouse.fact_payments;

CREATE TABLE warehouse.fact_payments AS

SELECT
    order_id,
    payment_sequential,
    payment_type,
    payment_installments,
    payment_value

FROM staging.payments;
