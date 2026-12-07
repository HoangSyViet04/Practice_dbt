SELECT
    customer_id,
    first_name,
    last_name,
    number_of_orders,
    lifetime_value
FROM {{ ref('dim_customers') }}
WHERE lifetime_value > 0
ORDER BY lifetime_value DESC