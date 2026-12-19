import json
from pathlib import Path

import pandas as pd
import statsmodels.formula.api as smf


PILOT_STATIONS = [377, 619]
ALL_STATIONS = PILOT_STATIONS + [374, 375, 376, 167, 228, 231]

START = "2025-09-08"
END = "2026-03-16"
LAUNCH_WEEK = pd.Timestamp("2025-12-15")
FIRST_POST_WEEK = pd.Timestamp("2026-01-05")


def load_data():
    months = pd.period_range("2025-09", "2026-03", freq="M")
    columns = [
        "transit_timestamp",
        "station_complex_id",
        "station_complex",
        "payment_method",
        "ridership",
    ]
    station_ids = [str(station) for station in ALL_STATIONS]
    pieces = []

    for month in months:
        url = (
            "https://data.transitlab.nyc/v1/subway_hourly_ridership/"
            f"year={month.year}/month={month.month:02d}/{month}.parquet"
        )
        data = pd.read_parquet(url, columns=columns)
        pieces.append(data[data["station_complex_id"].astype(str).isin(station_ids)])

    raw = pd.concat(pieces, ignore_index=True)
    raw = raw.rename(columns={"ridership": "entries"})
    raw["station_complex_id"] = raw["station_complex_id"].astype(int)
    raw["date"] = pd.to_datetime(raw["transit_timestamp"]).dt.normalize()

    return raw[(raw["date"] >= START) & (raw["date"] < END)].copy()


def clean_data(raw):
    required = ["date", "station_complex_id", "station_complex", "payment_method", "entries"]
    data = raw.dropna(subset=required).copy()

    day = data["date"].dt.day_of_week
    data["week"] = data["date"] - pd.to_timedelta(day, unit="D")
    data["weekend_entries"] = data["entries"].where(day >= 5, 0)
    data["omny_entries"] = data["entries"].where(
        data["payment_method"].str.lower() == "omny", 0
    )

    weekly = data.groupby(["station_complex_id", "week"], as_index=False).agg(
        station=("station_complex", "first"),
        entries=("entries", "sum"),
        weekend_entries=("weekend_entries", "sum"),
        omny_entries=("omny_entries", "sum"),
        days_observed=("date", "nunique"),
    )

    # Exclude the launch week and the next two holiday weeks.
    weekly = weekly[
        (weekly["week"] < LAUNCH_WEEK) | (weekly["week"] >= FIRST_POST_WEEK)
    ]

    # Keep weeks with all seven days for all eight stations.
    complete = weekly[weekly["days_observed"] == 7]
    counts = complete.groupby("week")["station_complex_id"].nunique()
    keep_weeks = counts[counts == len(ALL_STATIONS)].index
    df = complete[complete["week"].isin(keep_weeks)].copy()

    df["treated"] = df["station_complex_id"].isin(PILOT_STATIONS).astype(int)
    df["post"] = (df["week"] >= FIRST_POST_WEEK).astype(int)
    df["treated_post"] = df["treated"] * df["post"]
    df["weekend_share"] = df["weekend_entries"] / df["entries"]
    df["omny_share"] = df["omny_entries"] / df["entries"]

    before = df[df["post"] == 0]
    baseline = before.groupby("station_complex_id")["entries"].mean()
    df["entry_index"] = 100 * df["entries"] / df["station_complex_id"].map(baseline)

    return df


def fit_did(df):
    return smf.ols(
        "entry_index ~ treated_post + C(station_complex_id) + C(week)",
        data=df,
    ).fit(cov_type="cluster", cov_kwds={"groups": df["station_complex_id"]})


def leave_one_out(df):
    estimates = {}
    for station in PILOT_STATIONS:
        smaller = df[df["station_complex_id"] != station]
        estimates[station] = fit_did(smaller).params["treated_post"]
    return estimates


def write_results(df, did):
    low, high = did.conf_int().loc["treated_post"]
    pilot_before = df[(df["treated"] == 1) & (df["post"] == 0)]

    results = {
        "question": "What happens to subway entries with new fare gates?",
        "estimate": float(did.params["treated_post"]),
        "se": float(did.bse["treated_post"]),
        "ci_low": float(low),
        "ci_high": float(high),
        "n": len(df),
        "baseline": float(pilot_before["entries"].mean()),
        "pilot_complexes": len(PILOT_STATIONS),
    }

    output = json.dumps(results, indent=2)
    path = Path(__file__).resolve().parents[1] / "results.json"
    path.write_text(output + "\n", encoding="utf-8")
    print(output)


if __name__ == "__main__":
    df = clean_data(load_data())
    write_results(df, fit_did(df))