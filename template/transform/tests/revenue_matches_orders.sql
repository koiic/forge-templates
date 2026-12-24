-- Fails if a join drops or duplicates money on its way to the mart.
with totals as (
    select
        (select sum(revenue) from {{ ref('customer_revenue') }}) as mart,
        (select sum(amount) from {{ ref('stg_orders') }} where status = 'completed') as orders
)

select * from totals
where coalesce(mart, 0) <> coalesce(orders, 0)
