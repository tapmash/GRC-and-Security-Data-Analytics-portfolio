from pathlib import Path

import numpy as np
import pandas as pd
import matplotlib.pyplot as plt

from src.detection import MIN_COUNT, Z_THRESHOLD

# Prevent pandas from truncating columns or wrapping lines narrowly
pd.set_option("display.max_columns", None)
pd.set_option("display.max_rows", None)
pd.set_option("display.width", 1000)

project_dir = Path(__file__).resolve().parent
data_path = project_dir / "data" / "logins_dataset.csv"
results_dir = project_dir / "results"
charts_dir = project_dir / "charts"
results_dir.mkdir(parents=True, exist_ok=True)
charts_dir.mkdir(parents=True, exist_ok=True)

df = pd.read_csv(data_path)


# ---------------------------------------------------------------------------
# Dataset inspection (already run; output saved in outputs/dataset_inspection.txt)
# ---------------------------------------------------------------------------
# output_dir = project_dir / "outputs"
# output_path = output_dir / "dataset_inspection.txt"
# output_dir.mkdir(parents=True, exist_ok=True)
#
# with open(output_path, "w", encoding="utf-8") as report:
#     def write_section(title: str, content) -> None:
#         header = f"\n--- {title} ---"
#         print(header)
#         print(header, file=report)
#
#         if callable(content):
#             content(None)
#             content(report)
#         else:
#             print(content)
#             print(content, file=report)
#
#     write_section("Shape", df.shape)
#     write_section("First 5 Rows", df.head())
#     write_section("Last 5 Rows", df.tail())
#     write_section("Columns", list(df.columns))
#     write_section("Info", lambda buf: df.info(buf=buf))
#     write_section("Describe", df.describe(include="all"))
#     write_section("Missing Values Per Column", df.isnull().sum())
#     write_section("Total Duplicate Rows", int(df.duplicated().sum()))


# ---------------------------------------------------------------------------
# Data preparation
# ---------------------------------------------------------------------------
df["timestamp_utc"] = pd.to_datetime(df["timestamp_utc"], utc=True)
df["event_hour"] = df["timestamp_utc"].dt.floor("h")
df["event_date"] = pd.to_datetime(df["event_date"])


# ---------------------------------------------------------------------------
# Login metrics and summary table
# ---------------------------------------------------------------------------
total_logins = len(df)
successful_logins = int((df["auth_result"] == "SUCCESS").sum())
failed_logins = int((df["auth_result"] == "FAILURE").sum())
failure_rate = round(failed_logins / total_logins * 100, 2)

# print(f"Total logins: {total_logins}")
# print(f"Successful logins: {successful_logins}")
# print(f"Failed logins: {failed_logins}")
# print(f"Failure rate: {failure_rate}%")

# dtype=object keeps the counts as whole numbers next to the decimal rate
summary_table = pd.DataFrame({
    "Metric": [
        "Total logins",
        "Successful logins",
        "Failed logins",
        "Failure rate (%)",
    ],
    "Value": pd.Series([
        total_logins,
        successful_logins,
        failed_logins,
        failure_rate,
    ], dtype=object),
})
summary_table.to_csv(results_dir / "login_summary.csv", index=False)
# print(summary_table)


# ---------------------------------------------------------------------------
# Analytical views
# ---------------------------------------------------------------------------
# df_full is used for all detection and evaluation.
# df_baseline is for comparison charts only and is never used to detect anomalies.
df_full = df.copy()
df_baseline = df[df["is_anomalous_scenario"] == False].copy()

# print(f"df_full shape: {df_full.shape}")
# print(f"df_baseline shape: {df_baseline.shape}")
# print(f"df_full failed logins: {(df_full['is_failure'] == 1).sum()}")
# print(f"df_baseline failed logins: {(df_baseline['is_failure'] == 1).sum()}")


# ---------------------------------------------------------------------------
# Daily failed logins: line chart
# ---------------------------------------------------------------------------
daily_failures_full = (
    df_full[df_full["is_failure"] == 1]
    .groupby("event_date")
    .size()
    .reset_index(name="failed_logins")
)
daily_failures_baseline = (
    df_baseline[df_baseline["is_failure"] == 1]
    .groupby("event_date")
    .size()
    .reset_index(name="failed_logins")
)

# print(f"daily_failures_full rows: {len(daily_failures_full)}")
# print(f"daily_failures_baseline rows: {len(daily_failures_baseline)}")
# print(daily_failures_full.sort_values("failed_logins", ascending=False).head(3))

plt.figure(figsize=(12, 5))
plt.plot(
    daily_failures_full["event_date"],
    daily_failures_full["failed_logins"],
    label="All events",
)
plt.plot(
    daily_failures_baseline["event_date"],
    daily_failures_baseline["failed_logins"],
    label="Normal baseline",
)
plt.title("Daily Failed Logins: All Events vs. Normal Baseline")
plt.xlabel("Event Date")
plt.ylabel("Failed Logins")
plt.legend()
plt.grid(True, alpha=0.3)
plt.xticks(rotation=45)
plt.tight_layout()
plt.savefig(charts_dir / "daily_failed_logins.png", dpi=150)
plt.close()


# ---------------------------------------------------------------------------
# Failed logins by username
# ---------------------------------------------------------------------------
user_failures_full = (
    df_full[df_full["is_failure"] == 1]
    .groupby("username")
    .size()
    .reset_index(name="failed_logins")
    .sort_values("failed_logins", ascending=False)
)
user_failures_baseline = (
    df_baseline[df_baseline["is_failure"] == 1]
    .groupby("username")
    .size()
    .reset_index(name="failed_logins")
    .sort_values("failed_logins", ascending=False)
)

# print(user_failures_full.head(3))
# print(user_failures_baseline.head(3))

fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(14, 5), sharey=True)

ax1.bar(user_failures_full["username"], user_failures_full["failed_logins"])
ax1.set_title("All Events")
ax1.set_xlabel("Username")
ax1.set_ylabel("Failed Logins")
ax1.tick_params(axis="x", rotation=45)

ax2.bar(user_failures_baseline["username"], user_failures_baseline["failed_logins"])
ax2.set_title("Normal Baseline")
ax2.set_xlabel("Username")
ax2.set_ylabel("Failed Logins")
ax2.tick_params(axis="x", rotation=45)

fig.suptitle("Failed Logins by Username: All Events vs. Normal Baseline")
plt.tight_layout()
plt.savefig(charts_dir / "failed_logins_by_user.png", dpi=150)
plt.close()


# ---------------------------------------------------------------------------
# Failed logins by hour
# ---------------------------------------------------------------------------
hour_failures_full = (
    df_full[df_full["is_failure"] == 1]["event_hour_utc"]
    .value_counts()
    .reindex(range(24), fill_value=0)
)
hour_failures_baseline = (
    df_baseline[df_baseline["is_failure"] == 1]["event_hour_utc"]
    .value_counts()
    .reindex(range(24), fill_value=0)
)

# print(hour_failures_full.sort_values(ascending=False).head(3))
# print(hour_failures_baseline.sort_values(ascending=False).head(3))

fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(14, 5), sharey=True)
hours = list(range(24))

ax1.bar(hours, hour_failures_full.values)
ax1.set_title("All Events")
ax1.set_xlabel("Hour (UTC)")
ax1.set_ylabel("Failed Logins")
ax1.set_xticks(hours)

ax2.bar(hours, hour_failures_baseline.values)
ax2.set_title("Normal Baseline")
ax2.set_xlabel("Hour (UTC)")
ax2.set_ylabel("Failed Logins")
ax2.set_xticks(hours)

fig.suptitle("Failed Logins by Hour (UTC): All Events vs. Normal Baseline")
plt.tight_layout()
plt.savefig(charts_dir / "failed_logins_by_hour.png", dpi=150)
plt.close()


# ---------------------------------------------------------------------------
# Failed logins by source country
# ---------------------------------------------------------------------------
country_failures_full = (
    df_full[df_full["is_failure"] == 1]["source_country"]
    .value_counts()
)
# Same country order as the full view so the two charts line up
country_failures_baseline = (
    df_baseline[df_baseline["is_failure"] == 1]["source_country"]
    .value_counts()
    .reindex(country_failures_full.index, fill_value=0)
)

# print(country_failures_full)
# print(country_failures_baseline)

fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(14, 5), sharey=True)

ax1.bar(country_failures_full.index, country_failures_full.values)
ax1.set_title("All Events")
ax1.set_xlabel("Source Country")
ax1.set_ylabel("Failed Logins")
ax1.tick_params(axis="x", rotation=45)

ax2.bar(country_failures_baseline.index, country_failures_baseline.values)
ax2.set_title("Normal Baseline")
ax2.set_xlabel("Source Country")
ax2.set_ylabel("Failed Logins")
ax2.tick_params(axis="x", rotation=45)

fig.suptitle("Failed Logins by Source Country: All Events vs. Normal Baseline")
plt.tight_layout()
plt.savefig(charts_dir / "failed_logins_by_country.png", dpi=150)
plt.close()


# ---------------------------------------------------------------------------
# Failure reasons
# ---------------------------------------------------------------------------
full_failures_df = df_full[df_full["is_failure"] == 1]
reason_counts_full = (
    full_failures_df["failure_reason"]
    .value_counts()
    .reset_index(name="failed_logins")
)
reason_order = reason_counts_full["failure_reason"].tolist()
total_full_failures = len(full_failures_df)
reason_counts_full["percentage"] = (
    reason_counts_full["failed_logins"] / total_full_failures * 100
).round(2)

baseline_failures_df = df_baseline[df_baseline["is_failure"] == 1]
reason_counts_baseline = (
    baseline_failures_df["failure_reason"]
    .value_counts()
    .reindex(reason_order, fill_value=0)
    .reset_index(name="failed_logins")
)
total_baseline_failures = len(baseline_failures_df)
reason_counts_baseline["percentage"] = (
    reason_counts_baseline["failed_logins"] / total_baseline_failures * 100
).round(2)

# print(reason_counts_full)
# print(reason_counts_baseline)

fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(14, 5), sharey=True)

ax1.bar(reason_counts_full["failure_reason"], reason_counts_full["failed_logins"])
ax1.set_title("All Events")
ax1.set_xlabel("Failure Reason")
ax1.set_ylabel("Failed Logins")
ax1.tick_params(axis="x", rotation=15)

ax2.bar(reason_counts_baseline["failure_reason"], reason_counts_baseline["failed_logins"])
ax2.set_title("Normal Baseline")
ax2.set_xlabel("Failure Reason")
ax2.set_ylabel("Failed Logins")
ax2.tick_params(axis="x", rotation=15)

fig.suptitle("Failed Logins by Failure Reason: All Events vs. Normal Baseline")
plt.tight_layout()
plt.savefig(charts_dir / "failure_reasons.png", dpi=150)
plt.close()

reason_counts_full.to_csv(results_dir / "failure_reasons_full.csv", index=False)
reason_counts_baseline.to_csv(results_dir / "failure_reasons_baseline.csv", index=False)


# ---------------------------------------------------------------------------
# MFA results
# ---------------------------------------------------------------------------
mfa_table_full = pd.crosstab(df_full["mfa_result"], df_full["auth_result"])
mfa_table_baseline = pd.crosstab(df_baseline["mfa_result"], df_baseline["auth_result"])

# print(mfa_table_full)
# print(mfa_table_baseline)

mfa_table_full.to_csv(results_dir / "mfa_results_full.csv")
mfa_table_baseline.to_csv(results_dir / "mfa_results_baseline.csv")


# ---------------------------------------------------------------------------
# Devices and source IPs
# ---------------------------------------------------------------------------
device_failures = (
    pd.concat(
        [
            df_full[df_full["is_failure"] == 1]["device"]
            .value_counts()
            .rename("all_events"),
            df_baseline[df_baseline["is_failure"] == 1]["device"]
            .value_counts()
            .rename("normal_baseline"),
        ],
        axis=1,
    )
    .fillna(0)
    .astype(int)
    .sort_values("all_events", ascending=False)
)

ip_failures = (
    pd.concat(
        [
            df_full[df_full["is_failure"] == 1]["source_ip"]
            .value_counts()
            .rename("all_events"),
            df_baseline[df_baseline["is_failure"] == 1]["source_ip"]
            .value_counts()
            .rename("normal_baseline"),
        ],
        axis=1,
    )
    .fillna(0)
    .astype(int)
    .sort_values("all_events", ascending=False)
)

# print(device_failures)
# print(ip_failures)

device_failures.to_csv(results_dir / "device_failures.csv")
ip_failures.to_csv(results_dir / "ip_failures.csv")


# ---------------------------------------------------------------------------
# User x date grid (zero-filled so days without failures count in the baseline)
# ---------------------------------------------------------------------------
users = sorted(df_full["username"].dropna().unique().tolist())
all_dates = pd.date_range(
    start=df_full["event_date"].min(),
    end=df_full["event_date"].max(),
    freq="D",
)

user_date_grid = pd.MultiIndex.from_product(
    [users, all_dates],
    names=["username", "event_date"],
).to_frame(index=False)

# print(f"user_date_grid shape: {user_date_grid.shape}")

user_daily_failures = (
    df_full[df_full["is_failure"] == 1]
    .groupby(["username", "event_date"])
    .size()
    .reset_index(name="failed_logins")
)

user_daily_grid = pd.merge(
    user_date_grid,
    user_daily_failures,
    on=["username", "event_date"],
    how="left",
)
user_daily_grid["failed_logins"] = (
    user_daily_grid["failed_logins"].fillna(0).astype(int)
)

# print(f"user_daily_grid shape: {user_daily_grid.shape}")
# print(f"Sum of failed_logins: {user_daily_grid['failed_logins'].sum()}")
# print(
#     user_daily_grid[
#         (user_daily_grid["username"] == "user07")
#         & (user_daily_grid["event_date"] == pd.Timestamp("2026-10-24"))
#     ]
# )


# ---------------------------------------------------------------------------
# Daily standard z-scores
# ---------------------------------------------------------------------------
user_baseline = (
    user_daily_grid.groupby("username")
    .agg(
        mean_failures=("failed_logins", "mean"),
        std_failures=("failed_logins", "std"),
    )
    .reset_index()
)

# print(user_baseline.sort_values("std_failures", ascending=False).head(5))

daily_scores = pd.merge(
    user_daily_grid,
    user_baseline,
    on="username",
    how="left",
)

# A standard deviation of 0 becomes NaN to avoid division by zero;
# the flagging step then lets the minimum count decide on its own.
safe_std = daily_scores["std_failures"].replace(0, np.nan)
daily_scores["z_score"] = (
    daily_scores["failed_logins"] - daily_scores["mean_failures"]
) / safe_std

# print(daily_scores.sort_values("z_score", ascending=False).head(5))
# print(f"Rows with z_score >= {Z_THRESHOLD}: {(daily_scores['z_score'] >= Z_THRESHOLD).sum()}")


# ---------------------------------------------------------------------------
# Daily robust z-scores (median / MAD)
# ---------------------------------------------------------------------------
user_robust = (
    daily_scores.groupby("username")["failed_logins"]
    .median()
    .reset_index(name="median_failures")
)

daily_scores = pd.merge(
    daily_scores,
    user_robust,
    on="username",
    how="left",
)

daily_scores["abs_dev"] = (
    daily_scores["failed_logins"] - daily_scores["median_failures"]
).abs()

user_spread = (
    daily_scores.groupby("username")
    .agg(
        mad_failures=("abs_dev", "median"),
        meanad_failures=("abs_dev", "mean"),
    )
    .reset_index()
)

user_robust = pd.merge(
    user_robust,
    user_spread,
    on="username",
    how="left",
)

# print(user_robust.sort_values("mad_failures", ascending=True).head(5))

daily_scores = pd.merge(
    daily_scores,
    user_robust[["username", "mad_failures", "meanad_failures"]],
    on="username",
    how="left",
)

# MAD > 0: standard scaled-MAD formula.
# MAD == 0: fall back to the mean absolute deviation (1.253314 factor).
# Both 0: NaN, and the minimum count decides on its own.
conditions = [
    daily_scores["mad_failures"] > 0,
    (daily_scores["mad_failures"] == 0) & (daily_scores["meanad_failures"] > 0),
]
choices = [
    0.6745 * (daily_scores["failed_logins"] - daily_scores["median_failures"]) / daily_scores["mad_failures"],
    (daily_scores["failed_logins"] - daily_scores["median_failures"]) / (1.253314 * daily_scores["meanad_failures"]),
]
daily_scores["robust_z_score"] = np.select(conditions, choices, default=np.nan)

# print(daily_scores.sort_values("robust_z_score", ascending=False).head(5))


# ---------------------------------------------------------------------------
# Daily anomaly flags
# ---------------------------------------------------------------------------
# A missing z-score (zero spread) passes the z condition, so the count decides.
count_ok = daily_scores["failed_logins"] >= MIN_COUNT

daily_scores["flag_standard"] = count_ok & (
    (daily_scores["z_score"] >= Z_THRESHOLD) | daily_scores["z_score"].isna()
)
daily_scores["flag_robust"] = count_ok & (
    (daily_scores["robust_z_score"] >= Z_THRESHOLD)
    | daily_scores["robust_z_score"].isna()
)

# print(f"Flagged (standard): {daily_scores['flag_standard'].sum()}")
# print(f"Flagged (robust): {daily_scores['flag_robust'].sum()}")


# ---------------------------------------------------------------------------
# Daily anomaly results table
# ---------------------------------------------------------------------------
result_cols = [
    "username",
    "event_date",
    "failed_logins",
    "mean_failures",
    "std_failures",
    "z_score",
    "median_failures",
    "mad_failures",
    "robust_z_score",
    "flag_standard",
    "flag_robust",
]
daily_results = daily_scores[result_cols].copy()

status_conditions = [
    daily_results["flag_standard"] & daily_results["flag_robust"],
    daily_results["flag_standard"] & (~daily_results["flag_robust"]),
    daily_results["flag_robust"] & (~daily_results["flag_standard"]),
]
status_choices = ["Both methods", "Standard only", "Robust only"]
daily_results["anomaly_status"] = np.select(
    status_conditions,
    status_choices,
    default="Normal",
)

# Rounded only after the flags are calculated, so rounding cannot change a flag
cols_to_round = [
    "mean_failures",
    "std_failures",
    "z_score",
    "median_failures",
    "mad_failures",
    "robust_z_score",
]
daily_results[cols_to_round] = daily_results[cols_to_round].round(2)

# print(daily_results["anomaly_status"].value_counts())
# print(daily_results[daily_results["anomaly_status"] != "Normal"])

daily_results.to_csv(results_dir / "daily_anomaly_results.csv", index=False)

# Standard vs. robust comparison (result: the two methods flag identical rows)
# diff_flags = daily_scores["flag_standard"] != daily_scores["flag_robust"]
# print(f"Rows where the two methods disagree: {diff_flags.sum()}")


# ---------------------------------------------------------------------------
# Hourly detection
# ---------------------------------------------------------------------------
all_hours = pd.date_range(
    start="2026-10-01 00:00",
    end="2026-10-30 23:00",
    freq="h",
    tz="UTC",
)

user_hour_grid = pd.MultiIndex.from_product(
    [users, all_hours],
    names=["username", "event_hour"],
).to_frame(index=False)

user_hourly_failures = (
    df_full[df_full["is_failure"] == 1]
    .groupby(["username", "event_hour"])
    .size()
    .reset_index(name="failed_logins")
)

hourly_scores = pd.merge(
    user_hour_grid,
    user_hourly_failures,
    on=["username", "event_hour"],
    how="left",
)
hourly_scores["failed_logins"] = (
    hourly_scores["failed_logins"].fillna(0).astype(int)
)

# print(f"hourly_scores shape: {hourly_scores.shape}")
# print(f"Sum of failed_logins: {hourly_scores['failed_logins'].sum()}")

hourly_baseline = (
    hourly_scores.groupby("username")
    .agg(
        hourly_mean=("failed_logins", "mean"),
        hourly_std=("failed_logins", "std"),
    )
    .reset_index()
)

hourly_scores = pd.merge(
    hourly_scores,
    hourly_baseline,
    on="username",
    how="left",
)

safe_hourly_std = hourly_scores["hourly_std"].replace(0, np.nan)
hourly_scores["hourly_z"] = (
    hourly_scores["failed_logins"] - hourly_scores["hourly_mean"]
) / safe_hourly_std

# Hourly counts are mostly 0, so a single failure already scores a high z;
# the minimum count is what keeps the hourly flags meaningful.
hourly_scores["flag_hourly"] = (hourly_scores["failed_logins"] >= MIN_COUNT) & (
    (hourly_scores["hourly_z"] >= Z_THRESHOLD) | hourly_scores["hourly_z"].isna()
)

hourly_cols = [
    "username",
    "event_hour",
    "failed_logins",
    "hourly_mean",
    "hourly_std",
    "hourly_z",
    "flag_hourly",
]
hourly_results = hourly_scores[hourly_cols].copy()
hourly_results[["hourly_mean", "hourly_std", "hourly_z"]] = hourly_results[
    ["hourly_mean", "hourly_std", "hourly_z"]
].round(2)

hourly_results.to_csv(results_dir / "hourly_anomaly_results.csv", index=False)

# print(f"Flagged hourly rows: {hourly_results['flag_hourly'].sum()}")
# print(hourly_results[hourly_results["flag_hourly"]])


# ---------------------------------------------------------------------------
# Rolling 60-minute failure counts
# ---------------------------------------------------------------------------
# Sorted by user then time so the grouped rolling result lines up row-for-row.
# Each count is the trailing 60 minutes ending at that failed event (inclusive).
failed_events = (
    df_full[df_full["is_failure"] == 1]
    .sort_values(["username", "timestamp_utc"])
    .reset_index(drop=True)
    .copy()
)

rolling_counts = (
    failed_events.groupby("username")
    .rolling("60min", on="timestamp_utc")["is_failure"]
    .sum()
)

# Assigned by position: the grouped result is indexed by timestamp, not by row
failed_events["rolling_count"] = rolling_counts.to_numpy().astype(int)

# print(f"failed_events shape: {failed_events.shape}")
# print(f"Missing rolling_count: {failed_events['rolling_count'].isna().sum()}")
# print(
#     failed_events.sort_values("rolling_count", ascending=False)
#     .loc[:, ["username", "timestamp_utc", "rolling_count"]]
#     .head(5)
# )

# ===========================================================================
# PASTE THIS BLOCK AT THE END OF login_anomaly_analysis.py
# ===========================================================================


# ---------------------------------------------------------------------------
# Rolling 60-minute detection: baseline, z-scores and flags
# ---------------------------------------------------------------------------
# Baseline = each user's trailing-60-minute failure count sampled every 5 minutes
# over the whole period, zero-filled. A baseline built from failed events only
# would let a burst inflate its own mean and standard deviation.
WINDOW = np.timedelta64(60, "m")
grid_start = df_full["timestamp_utc"].min().floor("D")
grid_end = (
    df_full["timestamp_utc"].max().floor("D")
    + pd.Timedelta(days=1)
    - pd.Timedelta(minutes=5)
)
grid_np = (
    pd.date_range(grid_start, grid_end, freq="5min")
    .tz_convert(None)
    .to_numpy()
    .astype("datetime64[ns]")
)

ts_all = failed_events["timestamp_utc"].dt.tz_convert(None).to_numpy().astype("datetime64[ns]")
user_positions = {
    u: np.flatnonzero((failed_events["username"] == u).to_numpy()) for u in users
}

roll_rows = []
for u, pos in user_positions.items():
    ts_u = ts_all[pos]
    counts = (
        np.searchsorted(ts_u, grid_np, side="right")
        - np.searchsorted(ts_u, grid_np - WINDOW, side="right")
    )
    roll_rows.append(
        {"username": u, "roll_mean": counts.mean(), "roll_std": counts.std(ddof=1)}
    )

failed_events = failed_events.merge(pd.DataFrame(roll_rows), on="username", how="left")

# Zero spread -> NaN z-score; the minimum count then decides on its own.
safe_roll_std = failed_events["roll_std"].replace(0, np.nan)
failed_events["rolling_z"] = (
    failed_events["rolling_count"] - failed_events["roll_mean"]
) / safe_roll_std

failed_events["flag_rolling"] = (failed_events["rolling_count"] >= MIN_COUNT) & (
    (failed_events["rolling_z"] >= Z_THRESHOLD) | failed_events["rolling_z"].isna()
)

rolling_results = failed_events[
    ["username", "timestamp_utc", "rolling_count", "roll_mean", "roll_std",
     "rolling_z", "flag_rolling"]
].copy()
rolling_results[["roll_mean", "roll_std", "rolling_z"]] = rolling_results[
    ["roll_mean", "roll_std", "rolling_z"]
].round(2)
rolling_results.to_csv(results_dir / "rolling_anomaly_results.csv", index=False)

print("\n--- Rolling 60-Minute Detection ---")
print(f"Flagged rolling events: {failed_events['flag_rolling'].sum()}")
print(failed_events.loc[failed_events["flag_rolling"], "username"].value_counts())
print(
    "Flagged window ends: "
    f"{failed_events.loc[failed_events['flag_rolling'], 'timestamp_utc'].min()} to "
    f"{failed_events.loc[failed_events['flag_rolling'], 'timestamp_utc'].max()}"
)


# ---------------------------------------------------------------------------
# Detection for any threshold pair (used for the default run and sensitivity)
# ---------------------------------------------------------------------------
def day_key(frame):
    return frame["username"] + "|" + frame["event_date"].dt.strftime("%Y-%m-%d")


def hour_key(frame):
    return frame["username"] + "|" + frame["event_hour"].dt.strftime("%Y-%m-%d %H")


event_day_key = day_key(failed_events)
event_hour_key = hour_key(failed_events)
daily_scores["day_key"] = day_key(daily_scores)
hourly_scores["hour_key"] = hour_key(hourly_scores)


def rolling_detected(z_thr, min_cnt):
    """A failed event is detected if it lies inside the 60 minutes ending at a flagged event."""
    flagged = (failed_events["rolling_count"] >= min_cnt) & (
        (failed_events["rolling_z"] >= z_thr) | failed_events["rolling_z"].isna()
    )
    flagged_np = flagged.to_numpy()
    detected = np.zeros(len(failed_events), dtype=bool)
    for pos in user_positions.values():
        ends = ts_all[pos][flagged_np[pos]]
        if len(ends) == 0:
            continue
        ts_u = ts_all[pos]
        covered = np.zeros(len(pos), dtype=bool)
        for end in ends:
            covered |= (ts_u > end - WINDOW) & (ts_u <= end)
        detected[pos] = covered
    return pd.Series(detected, index=failed_events.index)


def detect_all(z_thr, min_cnt):
    d = daily_scores
    h = hourly_scores
    flag_std = (d["failed_logins"] >= min_cnt) & (
        (d["z_score"] >= z_thr) | d["z_score"].isna()
    )
    flag_rob = (d["failed_logins"] >= min_cnt) & (
        (d["robust_z_score"] >= z_thr) | d["robust_z_score"].isna()
    )
    flag_hr = (h["failed_logins"] >= min_cnt) & (
        (h["hourly_z"] >= z_thr) | h["hourly_z"].isna()
    )
    detected = {
        "Daily standard": event_day_key.isin(d.loc[flag_std, "day_key"]),
        "Daily robust": event_day_key.isin(d.loc[flag_rob, "day_key"]),
        "Hourly": event_hour_key.isin(h.loc[flag_hr, "hour_key"]),
        "Rolling 60-min": rolling_detected(z_thr, min_cnt),
    }
    detected["Combined (any)"] = (
        detected["Daily standard"]
        | detected["Daily robust"]
        | detected["Hourly"]
        | detected["Rolling 60-min"]
    )
    return detected


detected_default = detect_all(Z_THRESHOLD, MIN_COUNT)


# ---------------------------------------------------------------------------
# Investigation (flags only, no labels)
# ---------------------------------------------------------------------------
flagged_events = failed_events[detected_default["Combined (any)"]]

investigation = (
    flagged_events.groupby("username")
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
        countries=("source_country", lambda s: ", ".join(sorted(s.unique()))),
    )
    .reset_index()
)

# Successful logins by the same user within 24 hours after the last flagged failure
success_frames = []
for _, row in investigation.iterrows():
    after = df_full[
        (df_full["username"] == row["username"])
        & (df_full["is_success"] == 1)
        & (df_full["timestamp_utc"] > row["last_flagged"])
        & (df_full["timestamp_utc"] <= row["last_flagged"] + pd.Timedelta(hours=24))
    ][["username", "timestamp_utc", "source_ip", "source_country", "device", "mfa_result"]].copy()
    after["ip_seen_in_flagged_failures"] = after["source_ip"].isin(
        flagged_events.loc[flagged_events["username"] == row["username"], "source_ip"]
    )
    success_frames.append(after)

post_failure_successes = pd.concat(success_frames, ignore_index=True)
investigation["successes_within_24h"] = investigation["username"].map(
    post_failure_successes["username"].value_counts()
).fillna(0).astype(int)

investigation.to_csv(results_dir / "investigation_flagged_users.csv", index=False)
post_failure_successes.to_csv(results_dir / "post_failure_successes.csv", index=False)

print("\n--- Investigation: Flagged Users (no labels used) ---")
print(investigation.drop(columns=["source_ips", "devices", "countries"]).to_string(index=False))
print("\nSource IPs / devices / countries of flagged failures:")
print(investigation[["username", "source_ips", "devices", "countries"]].to_string(index=False))
print("\nSuccessful logins within 24h after the last flagged failure:")
print(post_failure_successes.to_string(index=False) if len(post_failure_successes) else "None")


# ---------------------------------------------------------------------------
# Evaluation (labels used only from here on)
# ---------------------------------------------------------------------------
# Universe = failed events. Positives = injected failures; negatives = all other failures.
truth = failed_events["is_anomalous_scenario"].astype(bool)


def score(det, truth_labels):
    tp = int((det & truth_labels).sum())
    fp = int((det & ~truth_labels).sum())
    fn = int((~det & truth_labels).sum())
    tn = int((~det & ~truth_labels).sum())
    return {
        "TP": tp,
        "FP": fp,
        "FN": fn,
        "TN": tn,
        "precision_%": round(tp / (tp + fp) * 100, 2) if tp + fp else np.nan,
        "recall_%": round(tp / (tp + fn) * 100, 2) if tp + fn else np.nan,
        "FPR_%": round(fp / (fp + tn) * 100, 2) if fp + tn else np.nan,
    }


performance = pd.DataFrame(
    [{"method": m, **score(d, truth)} for m, d in detected_default.items()]
)
performance.to_csv(results_dir / "detection_performance.csv", index=False)

print("\n--- Detection Performance (z >= {}, count >= {}) ---".format(Z_THRESHOLD, MIN_COUNT))
print(f"Failed events: {len(truth)} | injected (positive): {int(truth.sum())}")
print(performance.to_string(index=False))


# ---------------------------------------------------------------------------
# Sensitivity analysis: full 3 x 3 grid for every method
# ---------------------------------------------------------------------------
# The default (z = 3, count = 5) was fixed in advance and is not tuned on this one attack.
SENS_Z = [2.5, 3, 4]
SENS_COUNT = [3, 5, 10]

sens_rows = []
for z_thr in SENS_Z:
    for min_cnt in SENS_COUNT:
        for method, det in detect_all(z_thr, min_cnt).items():
            sens_rows.append(
                {"method": method, "z_threshold": z_thr, "min_count": min_cnt,
                 **score(det, truth)}
            )

sensitivity = pd.DataFrame(sens_rows).sort_values(["method", "z_threshold", "min_count"])
sensitivity.to_csv(results_dir / "sensitivity_analysis.csv", index=False)

print("\n--- Sensitivity Analysis ---")
print(sensitivity.to_string(index=False))