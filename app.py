"""Blue-Mall Customer Segmentation - Streamlit dashboard (South African Rand version).

Run with:  python -m streamlit run app.py
Expects data/Customers.csv, or upload it in the sidebar.
"""

from pathlib import Path

import pandas as pd
import plotly.express as px
import streamlit as st
from sklearn.cluster import KMeans
from sklearn.preprocessing import StandardScaler

INCOME = "Annual Income (R)"
SCORE = "Spending Score (1-100)"
INCOME_LABEL = "Annual Income (R thousands)"
DATA_PATH = Path("data/Customers.csv")

st.set_page_config(page_title="Blue-Mall Segmentation", page_icon="🛍️", layout="wide")
st.title("🛍️ Blue-Mall Customer Segmentation")
st.caption("K-Means clustering on Annual Income (R thousands) and Spending Score")


@st.cache_data
def load_data(uploaded):
    if uploaded is not None:
        df = pd.read_csv(uploaded)
    elif DATA_PATH.exists():
        df = pd.read_csv(DATA_PATH)
    else:
        return None
    # Accept any income/spending header (e.g. "(k$)" or "(R)") and standardise it
    return df.rename(
        columns=lambda c: INCOME if "income" in c.lower()
        else SCORE if "spending" in c.lower() else c
    )


@st.cache_data
def run_kmeans(df, k):
    X = StandardScaler().fit_transform(df[[INCOME, SCORE]])
    return KMeans(n_clusters=k, n_init=10, random_state=42).fit(X).labels_


@st.cache_data
def elbow(df, max_k=10):
    X = StandardScaler().fit_transform(df[[INCOME, SCORE]])
    return pd.DataFrame(
        {
            "k": range(1, max_k + 1),
            "Inertia": [
                KMeans(n_clusters=k, n_init=10, random_state=42).fit(X).inertia_
                for k in range(1, max_k + 1)
            ],
        }
    )


def describe(income, score):
    """Name a cluster from its mean income and spending score."""
    inc = "High Income" if income >= 70 else "Low Income" if income <= 40 else "Moderate Income"
    spd = "High Spending" if score >= 60 else "Low Spending" if score <= 40 else "Moderate Spending"
    return f"{inc}, {spd}"


# ---------- Sidebar ----------
st.sidebar.header("Settings")
uploaded = st.sidebar.file_uploader("Upload Customers.csv", type="csv")
k = st.sidebar.slider("Number of clusters (k)", 2, 10, 5)

df = load_data(uploaded)
if df is None:
    st.info("Place the dataset at `data/Customers.csv` or upload it in the sidebar.")
    st.stop()

missing = {INCOME, SCORE} - set(df.columns)
if missing:
    st.error(f"Missing columns: {', '.join(missing)}. Found: {', '.join(df.columns)}")
    st.stop()

# ---------- Clustering ----------
df = df.copy()
df["Cluster"] = run_kmeans(df, k)

means = df.groupby("Cluster")[[INCOME, SCORE]].mean()
names = {c: f"Cluster {c}: {describe(r[INCOME], r[SCORE])}" for c, r in means.iterrows()}
df["Segment"] = df["Cluster"].map(names)

order = [names[c] for c in sorted(names)]
colours = px.colors.qualitative.Set2
colour_map = {seg: colours[i % len(colours)] for i, seg in enumerate(order)}

# ---------- Top metrics ----------
c1, c2, c3, c4 = st.columns(4)
c1.metric("Customers", len(df))
c2.metric("Clusters", k)
c3.metric("Avg annual income", f"R{df[INCOME].mean():.1f}k")
c4.metric("Avg spending score", f"{df[SCORE].mean():.1f}")

# ---------- Chart 1: segments scatter ----------
st.subheader("1. Customer segments")
fig1 = px.scatter(
    df,
    x=INCOME,
    y=SCORE,
    color="Segment",
    category_orders={"Segment": order},
    color_discrete_map=colour_map,
    labels={INCOME: INCOME_LABEL},
    hover_data=["Age", "Gender"] if {"Age", "Gender"} <= set(df.columns) else None,
)
centroids = df.groupby("Segment")[[INCOME, SCORE]].mean().reset_index()
fig1.add_scatter(
    x=centroids[INCOME],
    y=centroids[SCORE],
    mode="markers",
    marker=dict(symbol="x", size=14, color="black"),
    name="Centroids",
)
st.plotly_chart(fig1, use_container_width=True)

left, right = st.columns(2)

# ---------- Chart 2: elbow ----------
with left:
    st.subheader("2. Elbow plot")
    fig2 = px.line(elbow(df), x="k", y="Inertia", markers=True)
    fig2.add_vline(x=k, line_dash="dash", line_color="red", annotation_text=f"k = {k}")
    st.plotly_chart(fig2, use_container_width=True)

# ---------- Chart 3: cluster sizes ----------
with right:
    st.subheader("3. Cluster sizes")
    sizes = df["Segment"].value_counts().reindex(order).reset_index()
    sizes.columns = ["Segment", "Customers"]
    sizes["Share"] = (sizes["Customers"] / len(df) * 100).round(1)
    fig3 = px.bar(
        sizes,
        x="Segment",
        y="Customers",
        color="Segment",
        color_discrete_map=colour_map,
        text=sizes["Share"].astype(str) + "%",
    )
    fig3.update_layout(showlegend=False, xaxis_title=None)
    st.plotly_chart(fig3, use_container_width=True)

# ---------- Chart 4: average profile ----------
st.subheader("4. Average profile per cluster")
profile_cols = [c for c in ["Age", INCOME, SCORE] if c in df.columns]
profile = df.groupby("Segment")[profile_cols].mean().reindex(order).reset_index()
profile = profile.melt(id_vars="Segment", var_name="Metric", value_name="Mean")
profile["Metric"] = profile["Metric"].replace({INCOME: INCOME_LABEL})
fig4 = px.bar(profile, x="Segment", y="Mean", color="Metric", barmode="group")
fig4.update_layout(xaxis_title=None)
st.plotly_chart(fig4, use_container_width=True)

with st.expander("View clustered data"):
    st.dataframe(df, use_container_width=True)
