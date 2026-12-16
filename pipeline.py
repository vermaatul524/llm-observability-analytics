"""End-to-end pipeline: load CSVs -> DuckDB raw layer -> data-quality gate -> dbt build -> exports.

Run:  python pipeline.py
"""
import subprocess, sys
from pathlib import Path
import duckdb

ROOT = Path(__file__).parent
DB = ROOT / "warehouse.duckdb"


def load_raw():
    con = duckdb.connect(str(DB))
    con.execute(f"create or replace table raw_traces as select * from read_csv_auto('{ROOT/'data'/'traces.csv'}')")
    con.execute(f"create or replace table raw_scores as select * from read_csv_auto('{ROOT/'data'/'scores.csv'}')")
    n = con.execute("select count(*) from raw_traces").fetchone()[0]
    con.close()
    print(f"[load] raw_traces rows: {n}")


def quality_gate():
    from quality.checks import run_checks
    ok = run_checks(str(DB))
    if not ok:
        print("[quality] blocking failures found - stopping before dbt")
        sys.exit(1)


def dbt_build():
    cmd = ["dbt", "build", "--project-dir", "dbt_project", "--profiles-dir", "dbt_project"]
    r = subprocess.run(cmd, cwd=ROOT)
    if r.returncode != 0:
        sys.exit(r.returncode)


def export_marts():
    out = ROOT / "powerbi" / "extracts"
    out.mkdir(parents=True, exist_ok=True)
    con = duckdb.connect(str(DB))
    for t in ["fct_llm_calls", "dim_model", "dim_use_case", "dim_date",
              "mart_daily_cost", "mart_model_performance", "mart_user_adoption"]:
        con.execute(f"copy {t} to '{out/(t+'.csv')}' (header, delimiter ',')")
    con.close()
    print(f"[export] CSV extracts written to {out}")


if __name__ == "__main__":
    load_raw()
    quality_gate()
    dbt_build()
    export_marts()
