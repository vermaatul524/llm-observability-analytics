# Power BI semantic model

Import the CSVs in `powerbi/extracts/` (produced by `python pipeline.py`). Star schema:

- `fct_llm_calls[model_key]` -> `dim_model[model_key]` (many-to-one, single direction)
- `fct_llm_calls[use_case_key]` -> `dim_use_case[use_case_key]`
- `fct_llm_calls[call_date]` -> `dim_date[date_day]`  (mark `dim_date` as the Date table)

## Measures (table `_Measures`)

```dax
Total Cost = SUM ( fct_llm_calls[total_cost_usd] )

Calls = COUNTROWS ( fct_llm_calls )

Cost per Call = DIVIDE ( [Total Cost], [Calls] )

Total Tokens = SUM ( fct_llm_calls[total_tokens] )

Avg Latency (s) = AVERAGE ( fct_llm_calls[latency_seconds] )

P95 Latency (s) =
PERCENTILEX.INC ( fct_llm_calls, fct_llm_calls[latency_seconds], 0.95 )

Error Rate =
DIVIDE ( COUNTROWS ( FILTER ( fct_llm_calls, fct_llm_calls[is_error] = TRUE () ) ), [Calls] )

Avg Quality = AVERAGE ( fct_llm_calls[quality_score] )

Good Answers = COUNTROWS ( FILTER ( fct_llm_calls, fct_llm_calls[quality_score] >= 0.8 ) )

Cost per Good Answer = DIVIDE ( [Total Cost], [Good Answers] )

Cost MTD = TOTALMTD ( [Total Cost], dim_date[date_day] )

Cost Prior Month = CALCULATE ( [Total Cost], DATEADD ( dim_date[date_day], -1, MONTH ) )

Cost MoM % = DIVIDE ( [Total Cost] - [Cost Prior Month], [Cost Prior Month] )

Cost 7D Avg =
AVERAGEX (
    DATESINPERIOD ( dim_date[date_day], MAX ( dim_date[date_day] ), -7, DAY ),
    [Total Cost]
)

Active Users = DISTINCTCOUNT ( fct_llm_calls[user_id] )
```

## Suggested report pages
1. **Executive summary** - Total Cost, Cost MoM %, Calls, Avg Quality, trend line with Cost 7D Avg.
2. **Model comparison** - cost per call, P95 latency, quality, cost per good answer by model.
3. **Use cases** - cost and quality by use case; error rate.
4. **Adoption** - active users per week (`mart_user_adoption`).
5. **Data health** - freshness and quality-check results.

Row-level security: add a role filtering `dim_use_case[use_case_name]` for use-case owners.

> The `.pbix` itself is not included - build it in Power BI Desktop from these tables and measures.
