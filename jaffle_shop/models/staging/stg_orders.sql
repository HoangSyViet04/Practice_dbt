select 
    id as order_id,
    user_id as customer_idd,
    order_date,
    status as order_status
from {{ source('jaffle_raw','orders') }}
  