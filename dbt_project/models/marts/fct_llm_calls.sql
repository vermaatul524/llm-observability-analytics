-- Grain: one row per LLM trace. Quality score is averaged where several exist.
with scores as (
    select trace_id, avg(score_value) as quality_score
    from {{ ref('stg_scores') }}
    where score_name = 'answer_quality'
    group by trace_id
)
select
    t.trace_id,
    t.called_at,
    t.call_date,
    m.model_key,
    u.use_case_key,
    t.user_id,
    t.input_tokens,
    t.output_tokens,
    t.total_tokens,
    t.latency_seconds,
    t.total_cost_usd,
    t.is_error,
    s.quality_score
from {{ ref('stg_traces') }} t
join {{ ref('dim_model') }} m      on m.model_name = t.model
join {{ ref('dim_use_case') }} u   on u.use_case_name = t.use_case
left join scores s                 on s.trace_id = t.trace_id
