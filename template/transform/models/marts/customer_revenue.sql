with completed as (
    select
        customer_id,
        count(*) as orders,
        sum(amount) as revenue,
        max(ordered_at) as last_order_at
    from {{ ref('stg_orders') }}
    where status = 'completed'
    group by customer_id
)

select
    customers.customer_id,
    customers.customer_name,
    customers.country,
    coalesce(completed.orders, 0) as orders,
    coalesce(completed.revenue, 0) as revenue,
    completed.last_order_at
from {{ ref('stg_customers') }} as customers
left join completed on customers.customer_id = completed.customer_id
