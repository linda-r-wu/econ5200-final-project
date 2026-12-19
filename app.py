
import json
from pathlib import Path

import plotly.graph_objects as go
import streamlit as st

st.set_page_config(page_title="MTA Fare Gate Pilot", layout="wide")

results_path = Path(__file__).with_name("results.json")
with results_path.open(encoding="utf-8") as file:
    r = json.load(file)

st.title(r["question"])
st.caption(f"Difference-in-differences, {r['n']:,} station-weeks")
st.write(
    f"Pilot estimate: {r['estimate']:+.2f} index points "
    f"(standard error: {r['se']:.2f})."
)

st.sidebar.header("Your scenario")
reach = st.sidebar.number_input(
    "Station complexes to upgrade",
    min_value=1,
    value=r["pilot_complexes"],
    step=1,
)
cost = st.sidebar.number_input(
    "Installation cost per complex ($)",
    min_value=0.0,
    value=0.0,
    step=1000.0,
)

# Convert index points to weekly entries using the pilot average.
scale = r["baseline"] * reach / 100
total = r["estimate"] * scale
total_lo = r["ci_low"] * scale
total_hi = r["ci_hi"] * scale if "ci_hi" in r else r["ci_high"] * scale

c1, c2, c3 = st.columns(3)
c1.metric("Estimated change in weekly entries", f"{total:+,.0f}")
c2.metric("95% confidence interval", f"{total_lo:+,.0f} to {total_hi:+,.0f}")
c3.metric("Total installation cost", f"${cost * reach:,.0f}")

if reach > r["pilot_complexes"]:
    st.warning(
        "This scenario extrapolates beyond the two pilot complexes. "
        "Other stations could respond differently."
    )

fig = go.Figure(go.Scatter(
    x=[total],
    y=["Your scenario"],
    mode="markers",
    error_x={
        "type": "data",
        "symmetric": False,
        "array": [total_hi - total],
        "arrayminus": [total - total_lo],
    },
))
fig.add_vline(x=0, line_dash="dash", line_color="gray")
fig.update_layout(
    xaxis_title="Change in recorded entries per week",
    height=270,
    template="plotly_white",
)
st.plotly_chart(fig)

st.caption(
    f"This scenario assumes each complex starts at {r['baseline']:,.0f} "
    "recorded entries per week and responds like the pilot stations."
)
st.info(
    "The gap was already shrinking before the rollout, "
    "so treat the estimate as suggestive."
)
