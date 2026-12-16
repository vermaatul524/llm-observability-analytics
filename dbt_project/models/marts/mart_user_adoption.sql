select
    date_trunc('week', call_date)  as week_start,
    count(distinct user_id)        as active_users,
    count(*)                       as calls,
    sum(total_cost_usd)            as cost_usd
from {{ ref('fct_llm_calls') }}
where user_id is not null
group by 1
