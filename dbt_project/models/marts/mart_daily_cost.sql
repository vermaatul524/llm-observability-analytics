-- Daily spend with 7-day rolling average, day-over-day change and spike flag (window functions + CTEs).
with daily as (
    select
        call_date,
        count(*)                       as calls,
        sum(total_tokens)              as tokens,
        sum(total_cost_usd)            as cost_usd,
        avg(latency_seconds)           as avg_latency_s,
        avg(is_error::int)             as error_rate
    from {{ ref('fct_llm_calls') }}
    group by call_date
),
windowed as (
    select
        *,
        avg(cost_usd) over (order by call_date rows between 6 preceding and current row) as cost_7d_avg,
        lag(cost_usd) over (order by call_date)                                          as prev_day_cost
    from daily
)
select
    *,
    (cost_usd - prev_day_cost) / nullif(prev_day_cost, 0) as dod_change,
    cost_usd > 2 * cost_7d_avg                            as is_cost_spike
from windowed
