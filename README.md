# Which Subway Stations Should the MTA Prioritize for New Fare Gates?

ECON 5200 Final Project · Linda Wu

[Live dashboard](https://econ5200-final-project-fyswmlidsccq7pxqjtuwjw.streamlit.app/) · [Project video](https://youtu.be/tjxdeTAEiVg) · [Peer Q&A](https://github.com/linda-r-wu/econ5200-final-project/issues) · [AI methodology](ai-methodology.md)

## The question

Did the new fare gates increase weekly recorded subway entries enough for the MTA to move similar stations up the rollout list? I looked at Broadway–Lafayette/Bleecker Street and Third Avenue–138th Street, where the gates went in on December 19, 2025. Before estimating the effect, I picked a **5% increase** as the gain I’d want to see before changing the rollout order.

## What I did

I used [MTA hourly subway ridership data from TransitLab](https://docs.transitlab.nyc/datasets/subway-hourly-ridership/) and grouped recorded entries by station complex and week. My sample has **192 station-weeks**, with two pilot complexes and six comparison complexes. I left out the launch week and the next two holiday weeks.

I compared how weekly entries changed at the pilot and comparison complexes before and after the rollout. This is a difference-in-differences design. I set each station’s pre-rollout average to 100 so I could compare changes relative to its usual traffic. For that comparison to reflect the gate effect, the two groups would’ve needed to follow similar trends without the rollout.

## What I found

| Comparison | Estimate |
|---|---:|
| Raw gap after the rollout | +35,561.50 weekly entries per complex |
| Difference-in-differences using raw entries | −3,521.94 weekly entries per complex |
| Main difference-in-differences estimate | −6.15 index points |
| Estimate with weekend ridership and OMNY controls | +3.03 index points |

The main estimate was **−6.15 index points**, with a standard error of **4.76** and a **95% confidence interval of −15.48 to +3.17**. The pilot stations were already ahead by **39,083.44 weekly entries per complex** before the rollout, which helps explain why the raw comparison looked so positive.

I reran the model after dropping each pilot complex in turn. The estimates stayed negative at **−8.83** and **−3.47** points, although the size of the drop changed. The wild cluster bootstrap gave a **p-value of 0.2422**. The adjusted model had a **robustness value of 10.1%**, and an unmeasured factor about as strong as my weekend ridership benchmark could explain away **99.3%** of that adjusted estimate if it pushed in the right direction.

## What could be driving the result

The gap was already shrinking before the new gates went in, so the main estimate could be too low if that trend would’ve continued anyway. Service changes could also move riders between stations and push the estimate in either direction. I haven’t matched station-weeks to service advisories. Weekend ridership also made up a bigger share of entries at the pilot stations, and accounting for weekend ridership and OMNY use changed the sign of the estimate. Together, those checks make me cautious about attributing the change to the gates.

## Recommendation

I’d **keep the current rollout order**, including at the low end of the interval. Even the positive adjusted estimate falls below my 5% cutoff. I’d revisit the decision if more pilot stations showed a gain that size and it held up after accounting for service changes. This study measures recorded entries, so the MTA would also need a count of unpaid entries to assess fare evasion directly.

## Try the dashboard

Use the sidebar to change the number of station complexes or the installation cost per complex. Changing the number of complexes updates the projected change in weekly entries and its confidence interval. The app flags scenarios that go beyond the two pilot sites, since those projections assume other stations respond the same way.

## Reproduce the results

Run these commands from the repository root:

```bash
python -m pip install -r requirements.txt
python analysis.py
streamlit run app.py
```

`analysis.py` loads the data and fits the model. `app.py` reads the saved numbers from `results.json` and uses them to calculate the dashboard scenarios.

| File | What it covers |
|---|---|
| [Milestone 1 notebook](final_project_starter_milestone_one.ipynb) | Proposal and initial data exploration |
| [Milestone 2 notebook](final_project_starter_milestone_two.ipynb) | Estimates, robustness checks, and threats to identification |
| [analysis.py](analysis.py) | Data preparation, model fitting, and results export |
| [results.json](results.json) | Saved estimate, standard error, confidence interval, and baseline |
| [app.py](app.py) | Streamlit dashboard |
| [requirements.txt](requirements.txt) | Python dependencies |
| [ai-methodology.md](ai-methodology.md) | P.R.I.M.E. entries on the estimates, policy recommendation, and dashboard |
