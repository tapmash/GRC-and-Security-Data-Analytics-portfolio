# Minimum z-score required to treat a daily failure spike as anomalous
Z_THRESHOLD = 3

# Minimum daily failed-login count required before a spike can be flagged
MIN_COUNT = 5

"""Reusable detection logic shared by the analysis script and the Streamlit dashboard."""

import numpy as np
import pandas as pd

# Minimum z-score required to treat a failure spike as anomalous
Z_THRESHOLD = 3

# Minimum failed-login count required before a spike can be flagged
MIN_COUNT = 5

WINDOW = np.timedelta64(60, "m")
GRID_MINUTES = 5

METHODS = ["Daily standard", "Daily robust", "Hourly", "Rolling 60-min", "Combined (any)"]


def flag_mask(count, z, z_thr, min_cnt):
    """Count and z-score conditions. A missing z (zero spread) passes, so the count decides."""
    return (count >= min_cnt) & ((z >= z_thr) | z.isna())


def compute_daily_scores(df_full):
    """Zero-filled user x date grid with standard and robust (median/MAD) z-scores."""
    users = sorted(df_full["username"].dropna().unique().tolist())
    all_dates = pd.date_range(df_full["event_date"].min(), df_full["event_date"].max(), freq="D")
    grid = pd.MultiIndex.from_product(
        [users, all_dates], names=["username", "event_date"]
    ).to_frame(index=False)

    daily = (
        df_full[df_full["is_failure"] == 1]
        .groupby(["username", "event_date"])
        .size()
        .reset_index(name="failed_logins")
    )
    scores = grid.merge(daily, on=["username", "event_date"], how="left")
    scores["failed_logins"] = scores["failed_logins"].fillna(0).astype(int)

    grp = scores.groupby("username")["failed_logins"]
    scores["mean_failures"] = grp.transform("mean")
    scores["std_failures"] = grp.transform("std")
    scores["z_score"] = (
        scores["failed_logins"] - scores["mean_failures"]
    ) / scores["std_failures"].replace(0, np.nan)

    scores["median_failures"] = grp.transform("median")
    scores["abs_dev"] = (scores["failed_logins"] - scores["median_failures"]).abs()
    dev = scores.groupby("username")["abs_dev"]
    scores["mad_failures"] = dev.transform("median")
    meanad = dev.transform("mean")

    # MAD > 0: scaled-MAD z. MAD == 0: mean-absolute-deviation fallback. Both 0: NaN.
    conditions = [
        scores["mad_failures"] > 0,
        (scores["mad_failures"] == 0) & (meanad > 0),
    ]
    choices = [
        0.6745 * (scores["failed_logins"] - scores["median_failures"]) / scores["mad_failures"],
        (scores["failed_logins"] - scores["median_failures"]) / (1.253314 * meanad),
    ]
    scores["robust_z_score"] = np.select(conditions, choices, default=np.nan)
    return scores.drop(columns=["abs_dev"])


def compute_hourly_scores(df_full):
    """Zero-filled user x hour grid with hourly z-scores."""
    users = sorted(df_full["username"].dropna().unique().tolist())
    start = df_full["timestamp_utc"].min().floor("D")
    end = df_full["timestamp_utc"].max().floor("D") + pd.Timedelta(hours=23)
    hours = pd.date_range(start, end, freq="h")
    grid = pd.MultiIndex.from_product(
        [users, hours], names=["username", "event_hour"]
    ).to_frame(index=False)

    hourly = (
        df_full[df_full["is_failure"] == 1]
        .groupby(["username", "event_hour"])
        .size()
        .reset_index(name="failed_logins")
    )
    scores = grid.merge(hourly, on=["username", "event_hour"], how="left")
    scores["failed_logins"] = scores["failed_logins"].fillna(0).astype(int)

    grp = scores.groupby("username")["failed_logins"]
    scores["hourly_mean"] = grp.transform("mean")
    scores["hourly_std"] = grp.transform("std")
    scores["hourly_z"] = (
        scores["failed_logins"] - scores["hourly_mean"]
    ) / scores["hourly_std"].replace(0, np.nan)
    return scores


def compute_rolling_events(df_full):
    """Failed events with a trailing 60-minute count and a z-score against a 5-minute-grid baseline."""
    events = (
        df_full[df_full["is_failure"] == 1]
        .sort_values(["username", "timestamp_utc"])
        .reset_index(drop=True)
        .copy()
    )
    # Sorted by user then time, so the grouped result lines up row-for-row
    rolling = (
        events.groupby("username")
        .rolling("60min", on="timestamp_utc")["is_failure"]
        .sum()
    )
    events["rolling_count"] = rolling.to_numpy().astype(int)

    # Baseline: each user's trailing-60-minute count sampled every 5 minutes, zero-filled
    start = df_full["timestamp_utc"].min().floor("D")
    end = df_full["timestamp_utc"].max().floor("D") + pd.Timedelta(days=1) - pd.Timedelta(
        minutes=GRID_MINUTES
    )
    grid_np = (
        pd.date_range(start, end, freq=f"{GRID_MINUTES}min")
        .tz_convert(None)
        .to_numpy()
        .astype("datetime64[ns]")
    )
    ts_all = events["timestamp_utc"].dt.tz_convert(None).to_numpy().astype("datetime64[ns]")

    rows = []
    for user in sorted(df_full["username"].dropna().unique()):
        ts_u = ts_all[(events["username"] == user).to_numpy()]
        counts = np.searchsorted(ts_u, grid_np, side="right") - np.searchsorted(
            ts_u, grid_np - WINDOW, side="right"
        )
        rows.append(
            {"username": user, "roll_mean": counts.mean(), "roll_std": counts.std(ddof=1)}
        )
    events = events.merge(pd.DataFrame(rows), on="username", how="left")
    events["rolling_z"] = (
        events["rolling_count"] - events["roll_mean"]
    ) / events["roll_std"].replace(0, np.nan)
    return events


def _rolling_detected(events, z_thr, min_cnt):
    """A failed event is detected if it lies in the 60 minutes ending at a flagged event."""
    flagged = flag_mask(events["rolling_count"], events["rolling_z"], z_thr, min_cnt).to_numpy()
    ts_all = events["timestamp_utc"].dt.tz_convert(None).to_numpy().astype("datetime64[ns]")
    detected = np.zeros(len(events), dtype=bool)
    for user in events["username"].unique():
        pos = np.flatnonzero((events["username"] == user).to_numpy())
        ends = ts_all[pos][flagged[pos]]
        if len(ends) == 0:
            continue
        ts_u = ts_all[pos]
        covered = np.zeros(len(pos), dtype=bool)
        for end in ends:
            covered |= (ts_u > end - WINDOW) & (ts_u <= end)
        detected[pos] = covered
    return pd.Series(detected, index=events.index)


def detect_all(daily, hourly, events, z_thr, min_cnt):
    """Boolean Series (indexed like `events`) of detected failed events, per method."""
    day_key = lambda f: f["username"] + "|" + f["event_date"].dt.strftime("%Y-%m-%d")
    hour_key = lambda f: f["username"] + "|" + f["event_hour"].dt.strftime("%Y-%m-%d %H")

    flag_std = flag_mask(daily["failed_logins"], daily["z_score"], z_thr, min_cnt)
    flag_rob = flag_mask(daily["failed_logins"], daily["robust_z_score"], z_thr, min_cnt)
    flag_hr = flag_mask(hourly["failed_logins"], hourly["hourly_z"], z_thr, min_cnt)

    event_days = day_key(events)
    detected = {
        "Daily standard": event_days.isin(day_key(daily[flag_std])),
        "Daily robust": event_days.isin(day_key(daily[flag_rob])),
        "Hourly": hour_key(events).isin(hour_key(hourly[flag_hr])),
        "Rolling 60-min": _rolling_detected(events, z_thr, min_cnt),
    }
    detected["Combined (any)"] = (
        detected["Daily standard"]
        | detected["Daily robust"]
        | detected["Hourly"]
        | detected["Rolling 60-min"]
    )
    return detected


def score(det, truth):
    """Event-level confusion counts and rates (percent). Universe = failed events."""
    tp = int((det & truth).sum())
    fp = int((det & ~truth).sum())
    fn = int((~det & truth).sum())
    tn = int((~det & ~truth).sum())
    return {
        "TP": tp,
        "FP": fp,
        "FN": fn,
        "TN": tn,
        "precision_%": round(tp / (tp + fp) * 100, 2) if tp + fp else np.nan,
        "recall_%": round(tp / (tp + fn) * 100, 2) if tp + fn else np.nan,
        "FPR_%": round(fp / (fp + tn) * 100, 2) if fp + tn else np.nan,
    }


def investigate(df_full, events, detected_combined):
    """Summarise flagged failures per user and list successful logins within 24h afterwards.

    Uses detection flags only; no ground-truth labels.
    """
    flagged = events[detected_combined]
    if flagged.empty:
        return pd.DataFrame(), pd.DataFrame(), flagged

    summary = (
        flagged.groupby("username")
        .agg(
            flagged_failures=("event_id", "count"),
            first_flagged=("timestamp_utc", "min"),
            last_flagged=("timestamp_utc", "max"),
            distinct_ips=("source_ip", "nunique"),
            distinct_devices=("device", "nunique"),
            distinct_countries=("source_country", "nunique"),
            top_failure_reason=("failure_reason", lambda s: s.mode().iat[0]),
            source_ips=("source_ip", lambda s: ", ".join(sorted(s.unique()))),
            devices=("device", lambda s: ", ".join(sorted(s.unique()))),
        )
        .reset_index()
    )

    frames = []
    for _, row in summary.iterrows():
        after = df_full[
            (df_full["username"] == row["username"])
            & (df_full["is_success"] == 1)
            & (df_full["timestamp_utc"] > row["last_flagged"])
            & (df_full["timestamp_utc"] <= row["last_flagged"] + pd.Timedelta(hours=24))
        ][["username", "timestamp_utc", "source_ip", "source_country", "device", "mfa_result"]].copy()
        after["ip_seen_in_flagged_failures"] = after["source_ip"].isin(
            flagged.loc[flagged["username"] == row["username"], "source_ip"]
        )
        frames.append(after)
    successes = pd.concat(frames, ignore_index=True)
    summary["successes_within_24h"] = (
        summary["username"].map(successes["username"].value_counts()).fillna(0).astype(int)
    )
    return summary, successes, flagged