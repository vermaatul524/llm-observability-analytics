-- Deduplicate at-least-once ingestion, standardise types, flag incomplete rows.
with ranked as (
    select
        *,
        row_number() over (partition by trace_id order by timestamp) as rn
    from {{ source('raw', 'raw_traces') }}
)
select
    trace_id,
    cast(timestamp as timestamp)            as called_at,
    cast(timestamp as date)                 as call_date,
    use_case,
    model,
    nullif(trim(user_id), '')               as user_id,
    input_tokens,
    output_tokens,
    input_tokens + output_tokens            as total_tokens,
    latency_seconds,
    total_cost_usd,
    status,
    (status = 'ERROR')                      as is_error
from ranked
where rn = 1
