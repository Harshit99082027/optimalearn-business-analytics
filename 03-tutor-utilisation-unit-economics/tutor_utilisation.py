"""Tutor utilisation and batch unit economics on SIMULATED data (fixed seed).

40 tutors across subjects, one simulated month: contracted hours, delivered
teaching hours, batch sizes, learner fees and tutor pay. Contribution is
fee revenue minus tutor pay and a per-learner platform/support cost.
No Optima Learn data was used.
"""
import json
from pathlib import Path

import numpy as np
import pandas as pd

rng = np.random.default_rng(20261226)
OUT = Path(__file__).parent / "outputs"
OUT.mkdir(exist_ok=True)

SUBJECTS = {  # subject: (tutors, fee per learner per month INR, pay per delivered hour INR)
    "Mathematics": (14, 2499, 650),
    "Science": (11, 2299, 600),
    "English": (9, 1999, 520),
    "Coding": (6, 3499, 900),
}
PLATFORM_COST_PER_LEARNER = 180  # INR/month, simulated assumption

rows = []
tid = 0
for subject, (n_tutors, fee, pay) in SUBJECTS.items():
    for _ in range(n_tutors):
        tid += 1
        contracted = float(rng.choice([60, 80, 100, 120]))
        utilisation = float(np.clip(rng.normal(0.68, 0.14), 0.32, 0.95))
        delivered = round(contracted * utilisation, 1)
        batches = max(1, int(round(delivered / 12)))  # ~12 teaching hrs per batch-month
        avg_batch = float(np.clip(rng.normal(9.5, 2.4), 4, 16))
        learners = int(round(batches * avg_batch))
        revenue = learners * fee
        tutor_cost = delivered * pay
        contribution = revenue - tutor_cost - learners * PLATFORM_COST_PER_LEARNER
        rows.append({
            "tutor_id": f"T{tid:02d}", "subject": subject,
            "contracted_hours": contracted, "delivered_hours": delivered,
            "utilisation_pct": round(100 * utilisation, 1),
            "batches": batches, "learners": learners,
            "fee_per_learner_inr": fee, "pay_per_hour_inr": pay,
            "revenue_inr": revenue, "tutor_cost_inr": round(tutor_cost),
            "contribution_inr": round(contribution),
            "contribution_per_learner_inr": round(contribution / learners),
        })

df = pd.DataFrame(rows)
df.to_csv(OUT / "simulated_tutor_month.csv", index=False)
by_subject = df.groupby("subject").agg(
    tutors=("tutor_id", "count"), learners=("learners", "sum"),
    utilisation_pct=("utilisation_pct", "mean"),
    revenue_inr=("revenue_inr", "sum"), contribution_inr=("contribution_inr", "sum"),
).round(1)
by_subject["contribution_margin_pct"] = (100 * by_subject.contribution_inr / by_subject.revenue_inr).round(1)
by_subject.to_csv(OUT / "simulated_subject_summary.csv")

idle_hours = float((df.contracted_hours - df.delivered_hours).sum())
low = df[df.utilisation_pct < 55]
# Scenario: fill half the idle hours of sub-55% tutors at their current
# learners-per-delivered-hour and subject economics.
extra_contrib = 0.0
for _, r in low.iterrows():
    fill_hours = 0.5 * (r.contracted_hours - r.delivered_hours)
    learners_per_hour = r.learners / r.delivered_hours
    extra_learners = fill_hours * learners_per_hour
    extra_contrib += extra_learners * (r.fee_per_learner_inr - PLATFORM_COST_PER_LEARNER) - fill_hours * r.pay_per_hour_inr

metrics = {
    "data": "simulated, seed 20261226",
    "tutors": int(len(df)), "learners": int(df.learners.sum()),
    "mean_utilisation_pct": round(float(df.utilisation_pct.mean()), 1),
    "idle_contracted_hours": round(idle_hours),
    "tutors_below_55pct_utilisation": int(len(low)),
    "monthly_revenue_inr": int(df.revenue_inr.sum()),
    "monthly_contribution_inr": int(df.contribution_inr.sum()),
    "contribution_margin_pct": round(100 * df.contribution_inr.sum() / df.revenue_inr.sum(), 1),
    "contribution_per_learner_inr": round(df.contribution_inr.sum() / df.learners.sum()),
    "best_subject_margin": by_subject.contribution_margin_pct.idxmax(),
    "best_subject_margin_pct": float(by_subject.contribution_margin_pct.max()),
    "weakest_subject_margin": by_subject.contribution_margin_pct.idxmin(),
    "weakest_subject_margin_pct": float(by_subject.contribution_margin_pct.min()),
    "scenario_fill_half_idle_low_util_extra_contribution_inr": round(extra_contrib),
    "scenario_extra_contribution_pct": round(100 * extra_contrib / df.contribution_inr.sum(), 1),
}
(OUT / "simulated_metrics.json").write_text(json.dumps(metrics, indent=2))
print(by_subject.to_string())
print(json.dumps(metrics, indent=2))
