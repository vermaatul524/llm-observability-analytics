with bounds as (
    select min(call_date) as d0, max(call_date) as d1 from {{ ref('stg_traces') }}
),
days as (
    select cast(unnest(generate_series(d0, d1, interval 1 day)) as date) as date_day from bounds
)
select
    date_day,
    year(date_day)      as year,
    month(date_day)     as month,
    strftime(date_day, '%Y-%m') as year_month,
    dayofweek(date_day) as day_of_week,
    dayofweek(date_day) in (0, 6) as is_weekend
from days
