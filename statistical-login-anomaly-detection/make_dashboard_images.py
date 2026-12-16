"""Generate dashboard-style images from the project data into the charts folder.

Run from the project root:  python make_dashboard_images.py
"""

from pathlib import Path

import matplotlib.dates as mdates
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from matplotlib.colors import LinearSegmentedColormap, to_rgba
from matplotlib.patches import FancyBboxPatch

from src.detection import (
    METHODS,
    MIN_COUNT,
    Z_THRESHOLD,
    compute_daily_scores,
    compute_hourly_scores,
    compute_rolling_events,
    detect_all,
    flag_mask,
    investigate,
    score,
)

INDIGO, RED, GREEN, AMBER, SKY = "#4F46E5", "#EF4444", "#10B981", "#F59E0B", "#0EA5E9"
PALETTE = [INDIGO, SKY, GREEN, AMBER, RED, "#8B5CF6"]
CMAP = LinearSegmentedColormap.from_list("scale", ["#93C5FD", "#6366F1", RED])
DPI = 150

project_dir = Path(__file__).resolve().parent
charts_dir = project_dir / "charts"
charts_dir.mkdir(parents=True, exist_ok=True)

# ---------------------------------------------------------------- data and detection
df = pd.read_csv(project_dir / "data" / "logins_dataset.csv")
df["timestamp_utc"] = pd.to_datetime(df["timestamp_utc"], utc=True)
df["event_date"] = pd.to_datetime(df["event_date"])
df["event_hour"] = df["timestamp_utc"].dt.floor("h")

daily_scores = compute_daily_scores(df)
hourly_scores = compute_hourly_scores(df)
events = compute_rolling_events(df)

failures = df[df["is_failure"] == 1]
total = len(df)
successful = int((df["auth_result"] == "SUCCESS").sum())
failed = int((df["auth_result"] == "FAILURE").sum())

daily_scores["flag_standard"] = flag_mask(
    daily_scores["failed_logins"], daily_scores["z_score"], Z_THRESHOLD, MIN_COUNT
)
daily_scores["flag_robust"] = flag_mask(
    daily_scores["failed_logins"], daily_scores["robust_z_score"], Z_THRESHOLD, MIN_COUNT
)
daily_hits = daily_scores[daily_scores["flag_standard"] | daily_scores["flag_robust"]]
hourly_scores["flag_hourly"] = flag_mask(
    hourly_scores["failed_logins"], hourly_scores["hourly_z"], Z_THRESHOLD, MIN_COUNT
)
hourly_hits = hourly_scores[hourly_scores["flag_hourly"]]
rolling_hits = events[
    flag_mask(events["rolling_count"], events["rolling_z"], Z_THRESHOLD, MIN_COUNT)
]
detected = detect_all(daily_scores, hourly_scores, events, Z_THRESHOLD, MIN_COUNT)
summary, successes, flagged_events = investigate(df, events, detected["Combined (any)"])
truth = events["is_anomalous_scenario"].astype(bool)
performance = pd.DataFrame([{"method": m, **score(detected[m], truth)} for m in METHODS])


# ---------------------------------------------------------------- helpers
def style_axes(ax, title, xlabel=None, ylabel=None):
    ax.set_title(title, loc="left", fontsize=12, fontweight="bold", color="#1E293B")
    ax.set_xlabel(xlabel or "")
    ax.set_ylabel(ylabel or "")
    ax.grid(axis="y", color="#E2E8F0")
    ax.set_axisbelow(True)
    for side in ("top", "right"):
        ax.spines[side].set_visible(False)


def gradient_bar(ax, labels, values, title, xlabel, ylabel="Failed logins", rotation=0):
    values = np.asarray(values, dtype=float)
    span = values.max() - values.min()
    norm = (values - values.min()) / span if span else np.zeros_like(values)
    ax.bar([str(x) for x in labels], values, color=CMAP(norm))
    style_axes(ax, title, xlabel, ylabel)
    ax.tick_params(axis="x", rotation=rotation)


def trend_series(frame):
    all_days = pd.date_range(df["event_date"].min(), df["event_date"].max(), freq="D")
    return frame.groupby("event_date").size().reindex(all_days, fill_value=0)


def plot_trend(ax, series, title, flagged_dates=None):
    ax.plot(series.index, series.values, color=INDIGO, marker="o", markersize=4)
    ax.fill_between(series.index, series.values, color=to_rgba(INDIGO, 0.15))
    if flagged_dates is not None and len(flagged_dates):
        pts = series.loc[series.index.isin(flagged_dates)]
        ax.scatter(pts.index, pts.values, marker="D", s=110, color=RED, zorder=5,
                   label="Flagged day")
        ax.legend(frameon=False, loc="upper left")
    style_axes(ax, title, "Event date", "Failed logins")
    ax.xaxis.set_major_locator(mdates.DayLocator(interval=4))
    ax.xaxis.set_major_formatter(mdates.DateFormatter("%d %b"))


def draw_table(ax, frame, title, style=None):
    ax.axis("off")
    ax.set_title(title, loc="left", fontsize=12, fontweight="bold", color=INDIGO)
    tbl = ax.table(
        cellText=frame.astype(str).values.tolist(),
        colLabels=list(frame.columns),
        loc="upper center",
        cellLoc="center",
    )
    tbl.auto_set_font_size(False)
    tbl.set_fontsize(9)
    tbl.scale(1, 1.7)
    tbl.auto_set_column_width(list(range(len(frame.columns))))
    for (r, c), cell in tbl.get_celld().items():
        cell.set_edgecolor("#E2E8F0")
        if r == 0:
            cell.set_facecolor(INDIGO)
            cell.set_text_props(color="white", fontweight="bold")
        elif style:
            colours = style(r - 1, c, frame)
            if colours:
                cell.set_facecolor(colours[0])
                cell.set_text_props(color=colours[1], fontweight="bold")


def flag_style(r, c, frame):
    if frame.columns[c].startswith("flag") and str(frame.iloc[r, c]) == "True":
        return "#FEE2E2", "#B91C1C"
    return None


def kpi_card(ax, x, label, value, colour):
    w, h = 0.23, 0.9
    ax.add_patch(FancyBboxPatch((x, 0.05), w, h, boxstyle="round,pad=0,rounding_size=0.03",
                                facecolor=to_rgba(colour, 0.10), edgecolor="none",
                                transform=ax.transAxes))
    ax.add_patch(FancyBboxPatch((x, 0.05), 0.008, h, boxstyle="square,pad=0",
                                facecolor=colour, edgecolor="none", transform=ax.transAxes))
    ax.text(x + 0.025, 0.68, label, fontsize=11, color="#64748B", transform=ax.transAxes)
    ax.text(x + 0.025, 0.25, value, fontsize=24, fontweight="bold", color=colour,
            transform=ax.transAxes)


# ---------------------------------------------------------------- 1. overview
fig = plt.figure(figsize=(14, 8.5), facecolor="#F8FAFC")
fig.text(0.04, 0.95, "Statistical Login Anomaly Detection", fontsize=22,
         fontweight="bold", color=INDIGO)
fig.text(0.04, 0.915,
         f"Rows: {total:,} | Date range: {df['event_date'].min():%Y-%m-%d} to "
         f"{df['event_date'].max():%Y-%m-%d} | Synthetic data with one simulated attack scenario",
         fontsize=10, color="#64748B")

ax_kpi = fig.add_axes([0.04, 0.72, 0.92, 0.16])
ax_kpi.axis("off")
for i, (lab, val, col) in enumerate([
    ("Total logins", f"{total:,}", INDIGO),
    ("Successful logins", f"{successful:,}", GREEN),
    ("Failed logins", f"{failed:,}", RED),
    ("Failure rate", f"{failed / total * 100:.2f}%", AMBER),
]):
    kpi_card(ax_kpi, i * 0.255, lab, val, col)

fig.text(0.04, 0.665, "Daily failed-login trend", fontsize=14, fontweight="bold",
         color="#1E293B")
ax1 = fig.add_axes([0.06, 0.12, 0.42, 0.50])
ax2 = fig.add_axes([0.55, 0.12, 0.42, 0.50], sharey=ax1)
plot_trend(ax1, trend_series(failures), "All events", daily_hits["event_date"].unique())
plot_trend(ax2, trend_series(df[(df["is_failure"] == 1) & ~df["is_anomalous_scenario"]]),
           "Normal baseline")
fig.savefig(charts_dir / "dashboard_overview.png", dpi=DPI, facecolor=fig.get_facecolor())
plt.close(fig)

# ---------------------------------------------------------------- 2. failure sources
base_failures = failures[~failures["is_anomalous_scenario"]]
fig, axes = plt.subplots(1, 3, figsize=(16, 4.8), facecolor="#F8FAFC")
by_user = failures["username"].value_counts()
gradient_bar(axes[0], by_user.index, by_user.values, "Failed logins by username",
             "Username", rotation=60)
by_hour = failures["event_hour_utc"].value_counts().reindex(range(24), fill_value=0)
gradient_bar(axes[1], by_hour.index, by_hour.values, "Failed logins by hour (UTC)",
             "Hour (UTC)")
by_country = failures["source_country"].value_counts()
gradient_bar(axes[2], by_country.index, by_country.values, "Failed logins by country",
             "Source country", rotation=15)
fig.suptitle("Where the failures come from (all events)", x=0.01, ha="left",
             fontsize=15, fontweight="bold", color="#1E293B")
fig.tight_layout(rect=[0, 0, 1, 0.94])
fig.savefig(charts_dir / "dashboard_failure_sources.png", dpi=DPI,
            facecolor=fig.get_facecolor())
plt.close(fig)

# ---------------------------------------------------------------- 3. reasons, MFA, device, IP
fig, axes = plt.subplots(2, 2, figsize=(14, 9), facecolor="#F8FAFC")
reasons = failures["failure_reason"].value_counts()
axes[0, 0].bar(reasons.index, reasons.values, color=PALETTE[: len(reasons)])
style_axes(axes[0, 0], "Failure reasons", "Failure reason", "Failed logins")

mfa = df.groupby(["mfa_result", "auth_result"]).size().unstack(fill_value=0)
x = np.arange(len(mfa))
axes[0, 1].bar(x - 0.2, mfa.get("SUCCESS", 0), width=0.4, color=GREEN, label="SUCCESS")
axes[0, 1].bar(x + 0.2, mfa.get("FAILURE", 0), width=0.4, color=RED, label="FAILURE")
axes[0, 1].set_xticks(x, mfa.index, rotation=15)
axes[0, 1].legend(frameon=False)
style_axes(axes[0, 1], "MFA outcomes", "MFA result", "Events")

devices = failures["device"].value_counts()
gradient_bar(axes[1, 0], devices.index, devices.values, "Failed logins by device",
             "Device", rotation=20)
ips = failures["source_ip"].value_counts()
gradient_bar(axes[1, 1], ips.index, ips.values, "Failed logins by source IP",
             "Source IP", rotation=20)
fig.suptitle("Failure reasons, MFA, devices and source IPs (all events)", x=0.01,
             ha="left", fontsize=15, fontweight="bold", color="#1E293B")
fig.tight_layout(rect=[0, 0, 1, 0.95])
fig.savefig(charts_dir / "dashboard_reasons_devices.png", dpi=DPI,
            facecolor=fig.get_facecolor())
plt.close(fig)

# ---------------------------------------------------------------- 4. anomaly tables
daily_tbl = daily_hits.assign(event_date=daily_hits["event_date"].dt.strftime("%Y-%m-%d"))[
    ["username", "event_date", "failed_logins", "mean_failures", "std_failures", "z_score",
     "median_failures", "mad_failures", "robust_z_score", "flag_standard", "flag_robust"]
].round(2)
hourly_tbl = hourly_hits.assign(event_hour=hourly_hits["event_hour"].dt.strftime("%Y-%m-%d %H:%M"))[
    ["username", "event_hour", "failed_logins", "hourly_mean", "hourly_std", "hourly_z",
     "flag_hourly"]
].round(2)

roll_cols = ["username", "timestamp_utc", "rolling_count", "roll_mean", "roll_std", "rolling_z"]
roll_show = pd.concat([rolling_hits.head(3), rolling_hits.tail(2)])[roll_cols].copy()
roll_show["timestamp_utc"] = roll_show["timestamp_utc"].dt.strftime("%Y-%m-%d %H:%M:%S")
roll_show = roll_show.round(2)
ellipsis = pd.DataFrame([["..."] * len(roll_cols)], columns=roll_cols)
roll_tbl = pd.concat([roll_show.head(3), ellipsis, roll_show.tail(2)], ignore_index=True)

inv_tbl = date_tbl = summary.assign(
    first_flagged=summary["first_flagged"].dt.strftime("%Y-%m-%d %H:%M:%S"),
    last_flagged=summary["last_flagged"].dt.strftime("%Y-%m-%d %H:%M:%S"),
)[["username", "flagged_failures", "first_flagged", "last_flagged", "distinct_ips",
   "distinct_devices", "top_failure_reason", "source_ips", "successes_within_24h"]]

fig, axes = plt.subplots(4, 1, figsize=(16, 8.5), facecolor="#F8FAFC",
                         gridspec_kw={"height_ratios": [1, 1, 3.4, 1]})
draw_table(axes[0], daily_tbl, "Daily anomalies (standard and robust)", flag_style)
draw_table(axes[1], hourly_tbl, "Hourly anomalies", flag_style)
draw_table(axes[2], roll_tbl,
           f"Rolling 60-minute window ({len(rolling_hits)} flagged window ends; first 3 and last 2 shown)")
draw_table(axes[3], inv_tbl, "Investigation: flagged users (flags only, no labels)")
fig.suptitle(f"Anomaly detection results (z >= {Z_THRESHOLD}, at least {MIN_COUNT} failures)",
             x=0.01, ha="left", fontsize=15, fontweight="bold", color="#1E293B")
fig.tight_layout(rect=[0, 0, 1, 0.95])
fig.savefig(charts_dir / "dashboard_anomalies.png", dpi=DPI, facecolor=fig.get_facecolor())
plt.close(fig)

# ---------------------------------------------------------------- 5. performance
perf_tbl = performance.round(2)


def perf_style(r, c, frame):
    if frame.columns[c] in ("recall_%", "precision_%"):
        return ("#D1FAE5", "#047857") if float(frame.iloc[r, c]) >= 100 else ("#FEF3C7", "#B45309")
    return None


fig, ax = plt.subplots(figsize=(13, 3.6), facecolor="#F8FAFC")
draw_table(ax, perf_tbl, "Detection performance (failed events only; one simulated attack)",
           perf_style)
fig.suptitle("Detection performance", x=0.01, ha="left", fontsize=15,
             fontweight="bold", color="#1E293B")
fig.tight_layout(rect=[0, 0, 1, 0.93])
fig.savefig(charts_dir / "dashboard_performance.png", dpi=DPI, facecolor=fig.get_facecolor())
plt.close(fig)

print("Saved:", sorted(p.name for p in charts_dir.glob("dashboard_*.png")))
