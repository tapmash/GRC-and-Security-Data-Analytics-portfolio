from pathlib import Path

import pandas as pd
import plotly.express as px
import streamlit as st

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

st.set_page_config(page_title="Login Anomaly Detection", page_icon="🔐", layout="wide")

DATA_PATH = Path(__file__).resolve().parent / "data" / "logins_dataset.csv"
Z_OPTIONS = [2.5, 3, 4]
COUNT_OPTIONS = [3, 5, 10]

INDIGO, RED, GREEN, AMBER, SKY = "#4F46E5", "#EF4444", "#10B981", "#F59E0B", "#0EA5E9"
SCALE = ["#93C5FD", "#6366F1", RED]  # light blue -> indigo -> red (largest stands out)
PALETTE = [INDIGO, SKY, GREEN, AMBER, RED, "#8B5CF6"]

st.markdown(
    """
    <style>
    h1 {color: #4F46E5;}
    h2 {border-bottom: 3px solid #EEF2FF; padding-bottom: 6px;}
    </style>
    """,
    unsafe_allow_html=True,
)


@st.cache_data
def load_data():
    data = pd.read_csv(DATA_PATH)
    data["timestamp_utc"] = pd.to_datetime(data["timestamp_utc"], utc=True)
    data["event_date"] = pd.to_datetime(data["event_date"])
    data["event_hour"] = data["timestamp_utc"].dt.floor("h")
    return data


@st.cache_data
def run_scores(data):
    return (
        compute_daily_scores(data),
        compute_hourly_scores(data),
        compute_rolling_events(data),
    )


@st.cache_data
def run_sensitivity(daily, hourly, events):
    truth = events["is_anomalous_scenario"].astype(bool)
    rows = []
    for z_thr in Z_OPTIONS:
        for min_cnt in COUNT_OPTIONS:
            for method, det in detect_all(daily, hourly, events, z_thr, min_cnt).items():
                rows.append(
                    {"method": method, "z_threshold": z_thr, "min_count": min_cnt,
                     **score(det, truth)}
                )
    return pd.DataFrame(rows).sort_values(["method", "z_threshold", "min_count"])


def bar(data, x, y, title, color=None, color_map=None, gradient=True):
    if color:
        fig = px.bar(data, x=x, y=y, color=color, color_discrete_map=color_map,
                     color_discrete_sequence=PALETTE, barmode="group", title=title)
    elif gradient:
        fig = px.bar(data, x=x, y=y, color=y, color_continuous_scale=SCALE, title=title)
        fig.update_coloraxes(showscale=False)
    else:
        fig = px.bar(data, x=x, y=y, color=x, color_discrete_sequence=PALETTE, title=title)
        fig.update_layout(showlegend=False)
    fig.update_layout(template="plotly_white", margin=dict(t=50, b=10), title_font_size=16)
    return fig


def kpi(col, label, value, color):
    col.markdown(
        f"""
        <div style="background:{color}15; border-left:6px solid {color};
                    border-radius:10px; padding:14px 18px;">
          <div style="font-size:0.85rem; color:#64748B;">{label}</div>
          <div style="font-size:1.9rem; font-weight:700; color:{color};">{value}</div>
        </div>
        """,
        unsafe_allow_html=True,
    )


def date_text(frame, cols):
    frame = frame.copy()
    for col in cols:
        frame[col] = frame[col].dt.strftime("%Y-%m-%d %H:%M:%S")
    return frame


def flag_style(frame, cols):
    """Highlight True flags in red."""
    return frame.style.map(
        lambda v: "background-color:#FEE2E2; color:#B91C1C; font-weight:600" if v else "",
        subset=cols,
    )


def recall_style(frame):
    def colour(v):
        if pd.isna(v):
            return ""
        return "color:#047857; font-weight:600" if v >= 100 else "color:#B45309; font-weight:600"

    return frame.style.map(colour, subset=["recall_%", "precision_%"])


df = load_data()
daily_scores, hourly_scores, events = run_scores(df)

# ---------------------------------------------------------------- sidebar
st.sidebar.header("🎛️ Controls")
view = st.sidebar.radio("Chart view", ["All events", "Normal baseline"])
z_thr = st.sidebar.selectbox(
    "Z-score threshold", Z_OPTIONS, index=Z_OPTIONS.index(Z_THRESHOLD)
)
min_cnt = st.sidebar.selectbox(
    "Minimum failed logins", COUNT_OPTIONS, index=COUNT_OPTIONS.index(MIN_COUNT)
)
st.sidebar.caption(
    f"Pre-declared default: z >= {Z_THRESHOLD} and at least {MIN_COUNT} failures."
)

view_df = df if view == "All events" else df[~df["is_anomalous_scenario"]]
view_failures = view_df[view_df["is_failure"] == 1]

daily_flags = daily_scores.copy()
daily_flags["flag_standard"] = flag_mask(
    daily_flags["failed_logins"], daily_flags["z_score"], z_thr, min_cnt
)
daily_flags["flag_robust"] = flag_mask(
    daily_flags["failed_logins"], daily_flags["robust_z_score"], z_thr, min_cnt
)
daily_hits = daily_flags[daily_flags["flag_standard"] | daily_flags["flag_robust"]].copy()
anomaly_dates = daily_hits["event_date"].unique()

# ---------------------------------------------------------------- title and KPIs
st.title("🔐 Statistical Login Anomaly Detection")
st.caption(
    f"Rows: {len(df):,} | Date range: {df['event_date'].min():%Y-%m-%d} "
    f"to {df['event_date'].max():%Y-%m-%d} | Synthetic data with one simulated attack scenario"
)

total = len(df)
successful = int((df["auth_result"] == "SUCCESS").sum())
failed = int((df["auth_result"] == "FAILURE").sum())
c1, c2, c3, c4 = st.columns(4)
kpi(c1, "Total logins", f"{total:,}", INDIGO)
kpi(c2, "Successful logins", f"{successful:,}", GREEN)
kpi(c3, "Failed logins", f"{failed:,}", RED)
kpi(c4, "Failure rate", f"{failed / total * 100:.2f}%", AMBER)

# ---------------------------------------------------------------- daily trend
st.header("📈 Daily failed-login trend")
st.caption(f"View: {view}. Red diamonds mark days with flagged anomalies.")
all_days = pd.date_range(df["event_date"].min(), df["event_date"].max(), freq="D")
daily_trend = (
    view_failures.groupby("event_date")
    .size()
    .reindex(all_days, fill_value=0)
    .rename_axis("event_date")
    .reset_index(name="failed_logins")
)
fig = px.line(daily_trend, x="event_date", y="failed_logins", markers=True)
fig.update_traces(
    line_color=INDIGO, fill="tozeroy", fillcolor="rgba(79,70,229,0.15)", name="Failed logins"
)
flagged_days = daily_trend[daily_trend["event_date"].isin(anomaly_dates)]
if view == "All events" and not flagged_days.empty:
    fig.add_scatter(
        x=flagged_days["event_date"],
        y=flagged_days["failed_logins"],
        mode="markers",
        marker=dict(color=RED, size=14, symbol="diamond"),
        name="Flagged day",
    )
fig.update_layout(template="plotly_white", margin=dict(t=20, b=10))
st.plotly_chart(fig)

# ---------------------------------------------------------------- by user / hour / country
st.header("🌍 Where the failures come from")
col_a, col_b, col_c = st.columns(3)

by_user = (
    view_failures.groupby("username").size()
    .sort_values(ascending=False)
    .reset_index(name="failed_logins")
)
col_a.plotly_chart(bar(by_user, "username", "failed_logins", "Failed logins by username"))

by_hour = (
    view_failures["event_hour_utc"].value_counts()
    .reindex(range(24), fill_value=0)
    .rename_axis("hour_utc")
    .reset_index(name="failed_logins")
)
col_b.plotly_chart(bar(by_hour, "hour_utc", "failed_logins", "Failed logins by hour (UTC)"))

by_country = (
    view_failures["source_country"].value_counts()
    .rename_axis("source_country")
    .reset_index(name="failed_logins")
)
col_c.plotly_chart(
    bar(by_country, "source_country", "failed_logins", "Failed logins by country")
)

# ---------------------------------------------------------------- reasons / MFA / device / IP
st.header("🧩 Failure reasons, MFA, devices and source IPs")
col_d, col_e = st.columns(2)

reasons = (
    view_failures["failure_reason"].value_counts()
    .rename_axis("failure_reason")
    .reset_index(name="failed_logins")
)
col_d.plotly_chart(
    bar(reasons, "failure_reason", "failed_logins", "Failure reasons", gradient=False)
)

mfa = view_df.groupby(["mfa_result", "auth_result"]).size().reset_index(name="events")
col_e.plotly_chart(
    bar(mfa, "mfa_result", "events", "MFA outcomes", color="auth_result",
        color_map={"SUCCESS": GREEN, "FAILURE": RED})
)

col_f, col_g = st.columns(2)
devices = (
    view_failures["device"].value_counts()
    .rename_axis("device")
    .reset_index(name="failed_logins")
)
col_f.plotly_chart(bar(devices, "device", "failed_logins", "Failed logins by device"))

ips = (
    view_failures["source_ip"].value_counts()
    .rename_axis("source_ip")
    .reset_index(name="failed_logins")
)
col_g.plotly_chart(bar(ips, "source_ip", "failed_logins", "Failed logins by source IP"))

# ---------------------------------------------------------------- anomaly tables
st.header("🚨 Anomaly detection results")
st.caption(
    f"Flags use z >= {z_thr} and at least {min_cnt} failures. "
    "Detection runs on the full dataset, regardless of the chart view."
)

st.subheader("Daily (standard and robust)")
if daily_hits.empty:
    st.info("No user-days flagged at these thresholds.")
else:
    shown = daily_hits.copy()
    shown["event_date"] = shown["event_date"].dt.strftime("%Y-%m-%d")
    shown = shown[["username", "event_date", "failed_logins", "mean_failures",
                   "std_failures", "z_score", "median_failures", "mad_failures",
                   "robust_z_score", "flag_standard", "flag_robust"]].round(2)
    st.dataframe(flag_style(shown, ["flag_standard", "flag_robust"]), hide_index=True)

st.subheader("Hourly")
hourly_flags = hourly_scores.copy()
hourly_flags["flag_hourly"] = flag_mask(
    hourly_flags["failed_logins"], hourly_flags["hourly_z"], z_thr, min_cnt
)
hourly_hits = hourly_flags[hourly_flags["flag_hourly"]]
if hourly_hits.empty:
    st.info("No user-hours flagged at these thresholds.")
else:
    shown = date_text(hourly_hits, ["event_hour"])[
        ["username", "event_hour", "failed_logins", "hourly_mean",
         "hourly_std", "hourly_z", "flag_hourly"]
    ].round(2)
    st.dataframe(flag_style(shown, ["flag_hourly"]), hide_index=True)

st.subheader("Rolling 60-minute window")
rolling_hits = events[
    flag_mask(events["rolling_count"], events["rolling_z"], z_thr, min_cnt)
]
if rolling_hits.empty:
    st.info("No rolling windows flagged at these thresholds.")
else:
    st.caption(f"{len(rolling_hits)} flagged window ends.")
    st.dataframe(
        date_text(rolling_hits, ["timestamp_utc"])[
            ["username", "timestamp_utc", "rolling_count", "roll_mean",
             "roll_std", "rolling_z"]
        ].round(2),
        hide_index=True,
    )

# ---------------------------------------------------------------- investigation
st.header("🕵️ Investigation of flagged activity")
detected = detect_all(daily_scores, hourly_scores, events, z_thr, min_cnt)
summary, successes, flagged_events = investigate(df, events, detected["Combined (any)"])

if summary.empty:
    st.info("No activity flagged by any method at these thresholds.")
else:
    st.subheader("Flagged users")
    st.dataframe(date_text(summary, ["first_flagged", "last_flagged"]), hide_index=True)

    st.subheader("Flagged failed logins")
    st.dataframe(
        date_text(flagged_events, ["timestamp_utc"])[
            ["timestamp_utc", "username", "source_ip", "source_country", "device",
             "auth_result", "failure_reason", "mfa_result"]
        ],
        hide_index=True,
    )

    st.subheader("Successful logins within 24 hours after the last flagged failure")
    if successes.empty:
        st.write("None.")
    else:
        st.dataframe(
            flag_style(date_text(successes, ["timestamp_utc"]), ["ip_seen_in_flagged_failures"]),
            hide_index=True,
        )
        st.caption(
            "A success from an IP seen in the flagged failures would suggest a compromise; "
            "check the ip_seen_in_flagged_failures column."
        )

# ---------------------------------------------------------------- performance
st.header("🎯 Detection performance")
st.caption(
    "Evaluation universe: failed events only. Positives are the injected failures. "
    "This dataset has one simulated attack, so these figures do not show performance "
    "against other real-world attacks."
)
truth = events["is_anomalous_scenario"].astype(bool)
performance = pd.DataFrame(
    [{"method": m, **score(detected[m], truth)} for m in METHODS]
)
st.dataframe(recall_style(performance), hide_index=True)

with st.expander("Sensitivity analysis (all 9 threshold combinations)"):
    st.dataframe(run_sensitivity(daily_scores, hourly_scores, events), hide_index=True)