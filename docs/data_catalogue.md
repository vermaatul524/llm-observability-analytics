# Data catalogue

| Object | Layer | Grain | Description | Owner |
|---|---|---|---|---|
| raw_traces | raw | trace (may duplicate) | Langfuse-style trace export | Data engineering |
| raw_scores | raw | score | Evaluation scores attached to traces | Data engineering |
| stg_traces | staging | trace_id | Deduplicated, typed, null-safe traces | Data engineering |
| stg_scores | staging | score_id | Renamed score columns | Data engineering |
| dim_model / dim_use_case / dim_date | mart | surrogate key | Conformed dimensions | Data engineering |
| fct_llm_calls | mart | trace_id | One row per LLM call with cost, tokens, latency, quality | Data engineering |
| mart_daily_cost | mart | call_date | Daily spend, 7-day average, spike flag | Analytics |
| mart_model_performance | mart | model x use case | Latency p50/p95, cost, quality, cost per good answer | Analytics |
| mart_user_adoption | mart | week | Weekly active users and spend | Analytics |

## Naming conventions
`raw_*` source copies, `stg_*` cleaned, `dim_*` dimensions, `fct_*` facts, `mart_*` reporting aggregates; snake_case; `_usd`, `_seconds` unit suffixes; `is_*` booleans.

## Lineage
raw_traces -> stg_traces -> (dim_model, dim_use_case, fct_llm_calls) -> mart_daily_cost, mart_model_performance, mart_user_adoption -> Power BI.
raw_scores -> stg_scores -> fct_llm_calls.
Run `dbt docs generate --project-dir dbt_project --profiles-dir dbt_project` for the interactive lineage graph.

## Access
Raw layer: data engineering only. Marts: read access for analysts; Power BI row-level security by use case.
