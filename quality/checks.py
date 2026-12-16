"""Pre-dbt data-quality checks on the raw layer. Blocking checks stop the pipeline; warnings are logged."""
import duckdb

CHECKS = [
    # (name, sql returning a count of bad rows, blocking?)
    ("negative_or_null_cost", "select count(*) from raw_traces where total_cost_usd is null or total_cost_usd < 0", True),
    ("null_trace_id", "select count(*) from raw_traces where trace_id is null", True),
    ("future_timestamps", "select count(*) from raw_traces where cast(timestamp as timestamp) > now()", True),
    ("duplicate_trace_ids", "select count(*) from (select trace_id from raw_traces group by 1 having count(*) > 1)", False),
    ("missing_user_id", "select count(*) from raw_traces where user_id is null or trim(user_id) = ''", False),
    ("orphan_scores", "select count(*) from raw_scores s left join raw_traces t using (trace_id) where t.trace_id is null", False),
    ("freshness_days_stale", "select date_diff('day', max(cast(timestamp as date)), current_date) from raw_traces", False),
]


def run_checks(db_path):
    con = duckdb.connect(db_path, read_only=True)
    ok = True
    for name, sql, blocking in CHECKS:
        n = con.execute(sql).fetchone()[0]
        status = "PASS" if n == 0 else ("FAIL" if blocking else "WARN")
        print(f"[quality] {status:4} {name}: {n}")
        if n and blocking:
            ok = False
    con.close()
    return ok
