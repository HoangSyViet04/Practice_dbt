select 
    customer_id,
    lifetime_value
from {{ ref('dim_customers')}}
where lifetime_value < 0
-- Tìm các dòng vi phạm: nếu có dòng nào âm tiền, bài test sẽ báo FAIL