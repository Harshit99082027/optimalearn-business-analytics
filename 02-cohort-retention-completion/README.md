# Cohort Retention and Course Completion

**Simulated data.** Six monthly cohorts, learner engagement and weekly
activity are assumptions (fixed seed 20261225); no Optima Learn data was used.

## Question
How do paid cohorts retain over a 12-week course, does week-2 activity flag
completion risk early, and what is recovering early lapsed learners worth?

## Method
4,721 simulated learners in six monthly cohorts. Weekly activity follows a
Markov process with learner-level engagement heterogeneity and a small
reactivation probability for lapsed learners. Completion requires activity
in at least 9 of 12 weeks plus a simulated assessment pass. Later cohorts
carry a slightly higher engagement assumption to model better onboarding.

## Findings (simulated)
- 56.6% overall completion (2,673 of 4,721), with week-4 retention at 83.0%
  and week-12 activity at 66.9%.
- Completion rose from 53.7% in the first cohort to 60.2% in the last under
  the improving-onboarding assumption.
- Week-2 activity is a strong early flag: learners active in week 2 complete
  at 61.1% against 14.8% for those inactive, and 9.7% of learners are
  inactive by week 2.
- Scenario: a mentor check-in recovering 15% of week-2 inactive learners to
  the active group's completion rate adds 32 completions and lifts overall
  completion to 57.3%.

## Run
`python3 cohort_retention.py` writes `outputs/simulated_cohort_retention.csv`
and `outputs/simulated_metrics.json`.
