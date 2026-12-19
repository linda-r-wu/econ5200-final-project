# Part 7: AI Methodology Appendix (P.R.I.M.E.)

## Entry 1: Comparing the Estimates

**Prep:** Act as a data scientist reviewing my evaluation of the MTA’s new subway fare gates. I have a naive estimate of +35,561.50 weekly entries and a difference-in-differences estimate of −6.15 index points.

**Request:** Explain how I can compare the two estimates fairly. Write Python that reruns the DiD using raw weekly entries so I can see how much of the naive estimate came from the pilot stations already being busier before the rollout.

**Iterate:** Use pandas and statsmodels, and reuse my existing dataframe. Keep the same stations and weeks in the DiD. I also tried putting both estimates on the indexed scale and got −6.15 for both, so explain why that happened.

**Mechanism Check:** Show how I can verify the raw DiD by subtracting the pre-rollout pilot-comparison gap from the post-rollout gap. Explain why setting each station’s pre-rollout average to 100 removes that starting gap in the indexed comparison.

**Evaluate:** Once I have both estimates in raw entries, what can I say about why the naive estimate looked so positive? Is the indexed DiD still the better number to use for my 5% decision rule?

---

## Entry 2: What the MTA Should Do

**Prep:** Act as a NYC policymaker deciding whether similar stations should move up the MTA’s fare-gate rollout list. Before looking at the results, I set a 5% increase in recorded entries as my cutoff.

**Request:** My main estimate is −6.15 index points, with a 95% confidence interval of −15.48 to +3.17. Adding controls moves the estimate to +3.03. Given those results, what would you recommend the MTA do now, and what would make you revisit that decision?

**Iterate:** Keep the recommendation short and easy to explain in a video. Say what you’d do at the low end of the interval, and account for the fact that only two stations got the gates in my study.

**Mechanism Check:** Look at the gap between the groups before the rollout and explain how it could bias my estimate if it kept shrinking anyway. Also explain how a service disruption could move recorded entries between stations, and how I could check for that.

**Evaluate:** Given the 5% cutoff and the uncertainty in my results, is there enough evidence to change the rollout order? What would the MTA need to measure to make a decision specifically about fare evasion?

---

## Entry 3: Building the Dashboard

**Prep:** Act as a data scientist helping me turn my Colab analysis into a basic Streamlit dashboard. I already have a fitted model, an estimate, a standard error, and a confidence interval.

**Request:** Show me exactly what to put in `src/analysis.py` and which notebook cell should write `results.json`. Then write the Streamlit code that reads the JSON and shows how changing the number of stations changes the projected weekly entries and the confidence interval.

**Iterate:** Keep my notebook’s `app_py` triple-quoted string so the cell writes `app.py` for me. Use my existing `df` and `did` objects, and explain where the files go in GitHub and why Colab might say it can’t find `src`.

**Mechanism Check:** Show me how to check that `results.json` matches my notebook output. Then walk me through what should happen to the projected change, interval, and cost if I go from two stations to four while keeping the cost per station fixed.

**Evaluate:** Check whether the dashboard makes the assumptions clear, especially when I select more stations than were in the pilot. Tell me what should stay in the analysis module and what the app can calculate from the saved results.
