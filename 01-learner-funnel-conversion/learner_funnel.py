"""Learner funnel conversion analysis on SIMULATED data (fixed seed).

Funnel: signup -> demo booked -> demo attended -> trial started -> paid enrolment.
No Optima Learn data was used; channel volumes and stage rates are assumptions
chosen to mirror a small edtech acquisition funnel.
"""
import json
from pathlib import Path

import numpy as np
import pandas as pd

rng = np.random.default_rng(20261224)
OUT = Path(__file__).parent / "outputs"
OUT.mkdir(exist_ok=True)

# channel: (signups, spend_inr, p_book, p_attend, p_trial, p_paid)
CHANNELS = {
    "Paid Social": (18400, 920000, 0.34, 0.52, 0.61, 0.38),
    "Search": (9600, 864000, 0.46, 0.63, 0.68, 0.47),
    "Referral": (5200, 156000, 0.58, 0.74, 0.72, 0.55),
    "School Partnerships": (7100, 355000, 0.41, 0.66, 0.64, 0.44),
    "Organic Content": (11800, 118000, 0.29, 0.55, 0.58, 0.35),
}

rows = []
for ch, (n, spend, pb, pa, pt, pp) in CHANNELS.items():
    # learner-level simulation so stage counts are internally consistent
    booked = rng.random(n) < pb
    attended = booked & (rng.random(n) < pa)
    trial = attended & (rng.random(n) < pt)
    paid = trial & (rng.random(n) < pp)
    rows.append({
        "channel": ch, "signups": n, "spend_inr": spend,
        "demo_booked": int(booked.sum()), "demo_attended": int(attended.sum()),
        "trial_started": int(trial.sum()), "paid_enrolments": int(paid.sum()),
    })

df = pd.DataFrame(rows)
df["signup_to_paid_pct"] = (100 * df.paid_enrolments / df.signups).round(2)
df["booked_to_attended_pct"] = (100 * df.demo_attended / df.demo_booked).round(2)
df["cost_per_paid_inr"] = (df.spend_inr / df.paid_enrolments).round(0)
df["cost_per_signup_inr"] = (df.spend_inr / df.signups).round(2)
df.to_csv(OUT / "simulated_channel_funnel.csv", index=False)

tot = df[["signups", "demo_booked", "demo_attended", "trial_started", "paid_enrolments", "spend_inr"]].sum()
stages = ["signups", "demo_booked", "demo_attended", "trial_started", "paid_enrolments"]
stage_conv = {f"{stages[i]}_to_{stages[i+1]}_pct": round(100 * tot[stages[i+1]] / tot[stages[i]], 2)
              for i in range(len(stages) - 1)}
leak_stage = min(stage_conv, key=stage_conv.get)

# Scenario: reminder + reschedule flow lifts demo attendance by 10 pp on
# Paid Social and Organic Content only (the two weakest attendance channels),
# downstream rates held at their simulated channel values.
extra_paid = 0.0
for ch in ["Paid Social", "Organic Content"]:
    r = df[df.channel == ch].iloc[0]
    p_trial = r.trial_started / r.demo_attended
    p_paid = r.paid_enrolments / r.trial_started
    extra_paid += r.demo_booked * 0.10 * p_trial * p_paid
new_cac = tot.spend_inr / (tot.paid_enrolments + extra_paid)

metrics = {
    "data": "simulated, seed 20261224",
    "signups": int(tot.signups), "paid_enrolments": int(tot.paid_enrolments),
    "spend_inr": int(tot.spend_inr),
    "overall_signup_to_paid_pct": round(100 * tot.paid_enrolments / tot.signups, 2),
    "stage_conversion_pct": stage_conv,
    "biggest_leak": leak_stage,
    "blended_cost_per_paid_inr": round(tot.spend_inr / tot.paid_enrolments, 0),
    "cheapest_channel": df.loc[df.cost_per_paid_inr.idxmin(), "channel"],
    "cheapest_cost_per_paid_inr": float(df.cost_per_paid_inr.min()),
    "dearest_channel": df.loc[df.cost_per_paid_inr.idxmax(), "channel"],
    "dearest_cost_per_paid_inr": float(df.cost_per_paid_inr.max()),
    "scenario_attendance_plus_10pp_extra_paid": round(extra_paid),
    "scenario_attendance_plus_10pp_uplift_pct": round(100 * extra_paid / tot.paid_enrolments, 1),
    "scenario_new_blended_cost_per_paid_inr": round(new_cac, 0),
}
(OUT / "simulated_metrics.json").write_text(json.dumps(metrics, indent=2))
print(df.to_string(index=False))
print(json.dumps(metrics, indent=2))
