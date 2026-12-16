import os
import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns
from sklearn.cluster import KMeans

# Get the project root directory (one level up from 'src')
BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

# Define safe absolute paths
data_path = os.path.join(BASE_DIR, "data", "Customers.csv")
output_csv_path = os.path.join(BASE_DIR, "data", "Customers_Clustered.csv")
images_dir = os.path.join(BASE_DIR, "images")
output_img_path = os.path.join(images_dir, "customer_segments.png")
os.makedirs(images_dir, exist_ok=True)

INCOME = "Annual Income (R)"
SCORE = "Spending Score (1-100)"

# 1. Load the dataset and standardise the income/spending column names
df = pd.read_csv(data_path)
df = df.rename(
    columns=lambda c: INCOME if "income" in c.lower()
    else SCORE if "spending" in c.lower() else c
)

# 2. Select features for segmentation (Annual Income and Spending Score)
X = df[[INCOME, SCORE]]

# 3. Apply K-Means Clustering with 5 clusters (standard for this dataset)
kmeans = KMeans(n_clusters=5, init="k-means++", n_init=10, random_state=42)
df["Cluster"] = kmeans.fit_predict(X)

# 4. Save the clustered data
df.to_csv(output_csv_path, index=False)
print("Clustered data saved to data/Customers_Clustered.csv")

# 5. Plot and save the customer segments visualisation
plot_df = df.assign(Cluster=df["Cluster"].astype(str))  # categorical for distinct colours
hue_order = sorted(plot_df["Cluster"].unique())

fig, ax = plt.subplots(figsize=(8, 6))
ax.set_facecolor("#0f172a")
fig.patch.set_facecolor("#1e293b")

sns.scatterplot(
    x=INCOME,
    y=SCORE,
    hue="Cluster",
    hue_order=hue_order,
    style="Cluster",
    style_order=hue_order,
    markers=["o", "s", "^", "D", "X"],
    data=plot_df,
    palette="Set1",
    s=110,
    alpha=0.9,
    ax=ax,
)

ax.set_title("Customer Segments (K-Means)", color="white", fontsize=14, fontweight="bold", pad=12)
ax.set_xlabel(INCOME, color="white", fontsize=11)
ax.set_ylabel(SCORE, color="white", fontsize=11)
ax.tick_params(colors="white", labelsize=10)
ax.grid(True, linestyle="--", alpha=0.3, color="#94a3b8")

for spine in ax.spines.values():
    spine.set_edgecolor("#334155")

legend = ax.legend(title="Cluster", facecolor="#1e293b", edgecolor="#334155", labelcolor="white")
legend.get_title().set_color("white")

fig.savefig(
    output_img_path,
    bbox_inches="tight",
    facecolor=fig.get_facecolor(),
    edgecolor="none",
)
plt.close(fig)
print("Cluster plot saved to images/customer_segments.png")