-- Latency percentiles, cost per call and quality by model and use case.
select
    m.model_name,
    m.provider,
    u.use_case_name,
    count(*)                                         as calls,
    sum(f.total_cost_usd)                            as cost_usd,
    sum(f.total_cost_usd) / count(*)                 as cost_per_call,
    quantile_cont(f.latency_seconds, 0.50)           as latency_p50_s,
    quantile_cont(f.latency_seconds, 0.95)           as latency_p95_s,
    avg(f.quality_score)                             as avg_quality,
    avg(f.is_error::int)                             as error_rate,
    sum(f.total_cost_usd) / nullif(sum(case when f.quality_score >= 0.8 then 1 end), 0) as cost_per_good_answer,
    rank() over (partition by u.use_case_name order by sum(f.total_cost_usd) desc) as cost_rank_in_use_case
from {{ ref('fct_llm_calls') }} f
join {{ ref('dim_model') }} m    using (model_key)
join {{ ref('dim_use_case') }} u using (use_case_key)
group by m.model_name, m.provider, u.use_case_name
