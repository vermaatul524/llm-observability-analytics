"""Generate a synthetic LLM-trace export shaped like a Langfuse trace/observation export.

All data is SYNTHETIC. Replace with real exports via ingestion/langfuse_export.py.
"""
import random, uuid, csv, datetime as dt
from pathlib import Path

random.seed(42)
OUT = Path(__file__).resolve().parent.parent / "data"
OUT.mkdir(exist_ok=True)

MODELS = {  # model: (input $/1M tokens, output $/1M tokens, base latency s)
    "gpt-4o": (2.50, 10.00, 2.2),
    "gpt-4o-mini": (0.15, 0.60, 0.9),
    "claude-sonnet": (3.00, 15.00, 2.6),
    "claude-haiku": (0.80, 4.00, 0.8),
}
USE_CASES = ["doc-intelligence-rag", "procurement-assistant", "policy-compliance-check", "internal-chatbot"]
USERS = [f"user_{i:03d}" for i in range(1, 41)]
START = dt.date(2026, 9, 1)
DAYS = 90

rows, scores = [], []
for d in range(DAYS):
    day = START + dt.timedelta(days=d)
    n = int(random.gauss(220 + d * 2, 25))          # usage grows over time
    if d == 55:
        n *= 4                                       # injected usage spike (anomaly)
    for _ in range(max(n, 20)):
        model = random.choices(list(MODELS), weights=[3, 5, 2, 3])[0]
        pin, pout, base = MODELS[model]
        tin = max(50, int(random.lognormvariate(6.6, 0.7)))
        tout = max(20, int(random.lognormvariate(5.4, 0.6)))
        latency = max(0.2, random.gauss(base + tout / 400, 0.4))
        if random.random() < 0.01:
            latency *= 6                             # injected slow calls
        ts = dt.datetime.combine(day, dt.time(random.randint(7, 20), random.randint(0, 59), random.randint(0, 59)))
        tid = str(uuid.uuid4())
        status = "ERROR" if random.random() < 0.015 else "OK"
        # intentionally dirty rows so data-quality checks have something to catch
        user = random.choice(USERS) if random.random() > 0.004 else ""
        cost = (tin * pin + tout * pout) / 1_000_000
        rows.append([tid, ts.isoformat(), random.choice(USE_CASES), model, user, tin, tout,
                     round(latency, 3), round(cost, 6), status])
        if random.random() < 0.35:
            q = min(1.0, max(0.0, random.gauss(0.82 if "mini" not in model and "haiku" not in model else 0.76, 0.1)))
            scores.append([str(uuid.uuid4()), tid, "answer_quality", round(q, 3)])

# duplicate a few rows to simulate at-least-once ingestion
for r in random.sample(rows, 15):
    rows.append(r)

with open(OUT / "traces.csv", "w", newline="") as f:
    w = csv.writer(f)
    w.writerow(["trace_id", "timestamp", "use_case", "model", "user_id", "input_tokens", "output_tokens",
                "latency_seconds", "total_cost_usd", "status"])
    w.writerows(rows)
with open(OUT / "scores.csv", "w", newline="") as f:
    w = csv.writer(f)
    w.writerow(["score_id", "trace_id", "name", "value"])
    w.writerows(scores)
print(f"traces={len(rows)} scores={len(scores)}")
