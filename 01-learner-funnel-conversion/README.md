# Learner Funnel Conversion and Cost per Paid Enrolment

**Simulated data.** Channel volumes, spend and stage rates are assumptions
(fixed seed 20261224); no Optima Learn data was used.

## Question
Where does an edtech acquisition funnel leak most, what does a paid enrolment
cost by channel, and what is a demo-attendance fix worth?

## Method
Learner-level simulation of 52,100 signups across five channels through
signup, demo booked, demo attended, trial started and paid enrolment, with
channel spend attached. Stage conversion and cost per paid enrolment are
computed per channel; a scenario lifts demo attendance by 10 percentage
points on the two weakest channels with downstream rates held constant.

## Findings (simulated)
- 3,475 paid enrolments from 52,100 signups, 6.67% overall, at a blended
  Rs 694 per paid enrolment on Rs 24.13 lakh spend.
- Biggest leak is signup to demo booked at 38.07% conversion; demo booked to
  attended converts 60.76% and trial to paid 44.35%.
- Referral costs Rs 175 per paid enrolment against Rs 1,240 for Paid Social,
  a 7.1x gap, so channel mix drives acquisition economics more than volume.
- Scenario: +10pp demo attendance on Paid Social and Organic Content adds
  214 paid enrolments (+6.2%) at the same spend and cuts blended cost per
  paid enrolment to Rs 654.

## Run
`python3 learner_funnel.py` writes `outputs/simulated_channel_funnel.csv`
and `outputs/simulated_metrics.json`.
