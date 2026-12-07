with customers as (
    select * from {{ ref('stg_customers')}}
),
orders as (
    select * from {{ ref('stg_orders') }}
),
payments as ( 
    select * from {{ ref('stg_payments')}}
),

customer_orders AS (
    SELECT
        o.customer_id,
        MIN(o.order_date) AS first_order_date,
        MAX(o.order_date) AS most_recent_order_date,
        COUNT(DISTINCT o.order_id) AS number_of_orders,
        COALESCE(
            SUM(CASE WHEN p.payment_status = 'success' THEN p.amount_usd ELSE 0 END),
            0
        ) AS lifetime_value
    FROM orders o
    LEFT JOIN payments p ON o.order_id = p.order_id
    GROUP BY o.customer_id
)

SELECT
    c.customer_id,
    c.first_name,
    c.last_name,
    co.first_order_date,
    co.most_recent_order_date,
    COALESCE(co.number_of_orders, 0) AS number_of_orders,
    COALESCE(co.lifetime_value, 0) AS lifetime_value
FROM customers c
LEFT JOIN customer_orders co ON c.customer_id = co.customer_id