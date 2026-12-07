select 
    id as payment_id,
    order_id,
    payment_method,
    status as payment_status,
    amount / 100.0 as amount_usd
from {{  source('jaffle_raw','payments')    }}
 