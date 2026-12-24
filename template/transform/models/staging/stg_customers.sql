select
    id as customer_id,
    name as customer_name,
    nullif(country, '') as country
from {{ source('raw', 'customers') }}
