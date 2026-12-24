select
    id as order_id,
    customer_id,
    status,
    cast(amount as decimal(12, 2)) as amount,
    ordered_at
from {{ source('raw', 'orders') }}
