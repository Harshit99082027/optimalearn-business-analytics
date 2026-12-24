"""Cohort retention and completion analysis on SIMULATED data (fixed seed).

Six monthly cohorts of paid learners tracked over a 12-week course.
Weekly activity is simulated with learner-level engagement heterogeneity;
completion requires activity in at least 9 of 12 weeks plus a simulated assessment pass.
No Optima Learn data was used.
"""
import json
from pathlib import Path

import numpy as np
import pandas as pd

rng = np.random.default_rng(20261225)
OUT = Path(__file__).parent / "outputs"
OUT.mkdir(exist_ok=True)

COHORTS = ["2026-01", "2026-02", "2026-03", "2026-04", "2026-05", "2026-06"]
WEEKS = 12
records = []
for ci, cohort in enumerate(COHORTS):
    n = int(rng.integers(620, 940))
    # engagement propensity rises slightly in later cohorts (better onboarding assumption)
    engage = rng.beta(2.2 + 0.25 * ci, 2.0, n)
    alive = np.ones(n, dtype=bool)
    weekly_active = []
    active_w2 = np.zeros(n, dtype=bool)
    active_weeks = np.zeros(n, dtype=int)
    for w in range(1, WEEKS + 1):
        p_stay = np.clip(0.905 + 0.085 * engage - 0.004 * w, 0.05, 0.99)
        p_return = 0.06 + 0.18 * engage  # lapsed learners can reactivate
        p_active = np.where(alive, p_stay, p_return)
        alive = rng.random(n) < p_active
        active_weeks += alive
        weekly_active.append(int(alive.sum()))
        if w == 2:
            active_w2 = alive.copy()
    completed = (active_weeks >= 9) & (rng.random(n) < 0.62 + 0.35 * engage)
    records.append({
        "cohort": cohort, "learners": n,
        **{f"week_{w}_active": weekly_active[w - 1] for w in range(1, WEEKS + 1)},
        "completed": int(completed.sum()),
        "active_week2": int(active_w2.sum()),
        "completed_if_active_w2": int((completed & active_w2).sum()),
        "completed_if_inactive_w2": int((completed & ~active_w2).sum()),
    })

df = pd.DataFrame(records)
df["week4_retention_pct"] = (100 * df.week_4_active / df.learners).round(1)
df["week12_retention_pct"] = (100 * df.week_12_active / df.learners).round(1)
df["completion_pct"] = (100 * df.completed / df.learners).round(1)
df.to_csv(OUT / "simulated_cohort_retention.csv", index=False)

total = df.learners.sum(); completed = df.completed.sum()
act2 = df.active_week2.sum(); inact2 = total - act2
comp_act = df.completed_if_active_w2.sum(); comp_inact = df.completed_if_inactive_w2.sum()

# Scenario: mentor check-in recovers 15% of learners inactive by week 2 back
# to the active group's completion rate.
recovered = 0.15 * inact2 * (comp_act / act2 - comp_inact / inact2)

metrics = {
    "data": "simulated, seed 20261225",
    "cohorts": len(df), "learners": int(total), "completed": int(completed),
    "overall_completion_pct": round(100 * completed / total, 1),
    "week4_retention_pct": round(100 * df.week_4_active.sum() / total, 1),
    "week12_retention_pct": round(100 * df.week_12_active.sum() / total, 1),
    "first_cohort_completion_pct": float(df.completion_pct.iloc[0]),
    "last_cohort_completion_pct": float(df.completion_pct.iloc[-1]),
    "completion_if_active_week2_pct": round(100 * comp_act / act2, 1),
    "completion_if_inactive_week2_pct": round(100 * comp_inact / inact2, 1),
    "inactive_by_week2_share_pct": round(100 * inact2 / total, 1),
    "scenario_recover_15pct_inactive_extra_completions": round(recovered),
    "scenario_new_completion_pct": round(100 * (completed + recovered) / total, 1),
}
(OUT / "simulated_metrics.json").write_text(json.dumps(metrics, indent=2))
print(df[["cohort", "learners", "week4_retention_pct", "week12_retention_pct", "completion_pct"]].to_string(index=False))
print(json.dumps(metrics, indent=2))
