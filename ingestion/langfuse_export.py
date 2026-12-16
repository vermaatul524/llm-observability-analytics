"""Pull traces and scores from a Langfuse project into the same CSV shape as the sample generator.

Uses Langfuse's public REST API (HTTP Basic auth: public key / secret key).
Set LANGFUSE_HOST, LANGFUSE_PUBLIC_KEY, LANGFUSE_SECRET_KEY.

NOTE: written against the public API docs; not exercised against a live Langfuse instance in this repo.
Check field names against your Langfuse version before relying on it.
"""
import os, csv, sys
import requests

HOST = os.environ.get("LANGFUSE_HOST", "https://cloud.langfuse.com")
AUTH = (os.environ["LANGFUSE_PUBLIC_KEY"], os.environ["LANGFUSE_SECRET_KEY"])


def paged(path, params=None):
    page = 1
    while True:
        r = requests.get(f"{HOST}{path}", auth=AUTH, params={**(params or {}), "page": page, "limit": 100}, timeout=30)
        r.raise_for_status()
        body = r.json()
        yield from body["data"]
        if page >= body["meta"]["totalPages"]:
            break
        page += 1


def main(out_dir="data"):
    os.makedirs(out_dir, exist_ok=True)
    with open(f"{out_dir}/traces.csv", "w", newline="") as f:
        w = csv.writer(f)
        w.writerow(["trace_id", "timestamp", "use_case", "model", "user_id", "input_tokens", "output_tokens",
                    "latency_seconds", "total_cost_usd", "status"])
        for t in paged("/api/public/traces"):
            w.writerow([t["id"], t.get("timestamp"), t.get("name"), None, t.get("userId"),
                        None, None, t.get("latency"), t.get("totalCost"), "OK"])
    with open(f"{out_dir}/scores.csv", "w", newline="") as f:
        w = csv.writer(f)
        w.writerow(["score_id", "trace_id", "name", "value"])
        for s in paged("/api/public/scores"):
            w.writerow([s["id"], s.get("traceId"), s.get("name"), s.get("value")])


if __name__ == "__main__":
    main(*sys.argv[1:])
