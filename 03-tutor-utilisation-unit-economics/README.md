# Tutor Utilisation and Batch Unit Economics

**Simulated data.** Tutor hours, batch sizes, fees and pay are assumptions
(fixed seed 20261226); no Optima Learn data was used.

## Question
How fully are contracted tutor hours used, what contribution does a learner
generate by subject, and what is filling idle tutor capacity worth?

## Method
One simulated month for 40 tutors across Mathematics, Science, English and
Coding: contracted versus delivered hours, batches, learners, fee revenue,
tutor pay per delivered hour and a Rs 180 per learner platform and support
cost. Contribution is revenue minus tutor pay and platform cost, before
acquisition cost and overhead.

## Findings (simulated)
- Mean utilisation is 65.3% across 40 tutors and 1,891 learners, leaving
  1,270 idle contracted hours in the month; 13 tutors sit below 55%.
- Monthly contribution is Rs 28.51 lakh on Rs 47.33 lakh revenue, a 60.2%
  margin before acquisition cost and overhead, or Rs 1,508 per learner.
- Coding carries the strongest subject margin at 65.5% against 50.8% for
  Science, so subject mix and batch fill matter as much as headline fees.
- Scenario: filling half the idle hours of sub-55% tutors at their current
  learners per hour adds Rs 2.62 lakh monthly contribution, +9.2%, with no
  new tutor hiring.

## Run
`python3 tutor_utilisation.py` writes `outputs/simulated_tutor_month.csv`,
`outputs/simulated_subject_summary.csv` and `outputs/simulated_metrics.json`.
