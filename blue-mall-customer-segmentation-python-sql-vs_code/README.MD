# **Blue-Mall Customer Segmentation with K-means clustering**

**Data note**: All data used in this project is fictitious. The content is strictly for learning purposes only!

A complete machine learning project that segments Blue-Mall customers into distinct behavioural groups using K-Means clustering based on their annual income and spending scores to facilitate the generation of actionable recommendations.

## 🚀 Live Dashboard

[![Open in Streamlit](https://static.streamlit.io/badges/streamlit_badge_black_white.svg)](https://YOUR-APP-NAME.streamlit.app)

**Try it live:** [https://my9kzzl7ahrm3z5rr3btva.streamlit.app/](https://YOUR-APP-NAME.streamlit.app)

> The raw dataset is not hosted here. Download `Customers.csv` from Kaggle (see Data Source) and upload it using the sidebar of the app.

## 🖼️ Results at a Glance

### Customer Segments
Five distinct behavioural segments based on Annual Income vs. Spending Score. Black crosses mark the cluster centroids.

<p align="center">
  <img src="images/customer_segments.png" alt="Customer Segments" width="900">
</p>

### Average Profile per Cluster
Cluster 3 has the highest average income (R88.2k) but one of the lowest spending scores (17.1).

<p align="center">
  <img src="images/cluster_profiles.png" alt="Average Profile per Cluster" width="900">
</p>

### Cluster Sizes and Choice of k

| Cluster Sizes | Elbow Plot |
|:---:|:---:|
| <img src="images/cluster_sizes.png" alt="Cluster Sizes" width="440"> | <img src="images/elbow_plot.png" alt="Elbow Plot" width="440"> |
| The high-income, low-spending group (Cluster 3) holds 35 customers (17.5%). | The elbow flattens after k = 5, which supports 5 clusters. |

---

## 📌 **Project Charter: Blue-Mall customer segmentation**

**1. Project Metadata**
- **Project Title:** Tenant Portfolio Planning and Behavioural Segmentation Analysis
- **Sponsor:** Blue-Mall executive management (on behalf of all stakeholders)
- **Execution:** TMK Data Analytics Consulting
- **Methodology:** Unsupervised machine learning (K-Means clustering) utilising historical customer demographics and behavioural metrics
- **Project Duration:** 6 weeks

**2. Project Objectives**

Despite reliable visitor numbers, Blue-Mall underperforms in commercial yield and customer spending. We intend to build an empirical customer segmentation framework that aligns physical leasing strategies and marketing campaigns with the actual purchasing power and spending behaviour of mall visitors.

**Core Objectives**
1. Segment the customers into distinct clusters using Annual Income and Spending Scores via K-Means cluster analysis.
2. Provide asset managers with actionable guidance on which retail, dining, and service categories to recruit or relocate to capture high-value customer clusters.
3. Transition general promotional campaigns toward targeted micro-segmentation strategies designed to activate high-income, low-spending visitors and safeguard loyal mid-tier spenders.

**3. Deliverables**
- Normalisation and validation of customer demographic records
- Determination of the optimal number of clusters using K-Means analysis
- A summarised breakdown of demographic means, income thresholds, and behavioural indexes for each identified segment
- An executive briefing mapping each cluster to specific leasing, zoning, and marketing interventions

## 🎯 **Problem Definition: Monetising Customer Heterogeneity at Blue-Mall**

**1. Background**

As online and on-demand alternatives proliferate, modern commercial real estate management operates in an environment where foot traffic alone no longer guarantees retail profitability. At Blue-Mall, management observes wide variation in how visitors interact with the property: some demographic cohorts browse extensively with high basket sizes, while others, despite high incomes, spend little on-site.

Currently, leasing negotiations and marketing expenditures are driven by broad assumptions rather than granular customer analytics. This misalignment leads to poorly placed anchor tenants, vacant units, and missed opportunities to capture wallet share from affluent patrons.

**2. Business Problem**

Blue-Mall struggles to identify and monetise distinct customer behavioural segments within its visitor base.

**Stakeholder questions:**

- Which visitor groups drive the most spending?
- How do we restructure our tenant leasing mix to capture high-yield spenders?
- How can we convert high-income visitors who currently exhibit low spending scores into active retail participants?

**3. Analytical Formulation**

To resolve this problem, as the analytics firm, we will utilise K-Means cluster analysis on customer annual income and spending behaviour.

## 📊 Dataset Description
The dataset (`Customers.csv`) contains customer demographic and financial attributes:
- **CustomerID**: Unique ID assigned to the customer.
- **Gender**: Gender of the customer.
- **Age**: Age of the customer.
- **Annual Income (R)**: Annual income of the customer in thousands of rand.
- **Spending Score (1-100)**: Score assigned by the mall based on customer behaviour and purchasing nature.

## 🔗 Data Source

Due to licensing restrictions, the raw dataset is not hosted directly in this repository.
You can download the original dataset from Kaggle here:
[Mall Customer Segmentation Data on Kaggle](https://www.kaggle.com/datasets/vjchoudhary7/customer-segmentation-tutorial-in-python)

---

## 📁 Project Structure
- `data/`: Contains raw and processed datasets (`Customers.csv`, `Customers_Clustered.csv`).
- `notebooks/`: Exploratory notebooks.
- `src/`: Core modular Python scripts:
  - `explore.py`: Loads, inspects, and verifies the dataset.
  - `segmentation.py`: Applies optimal K-Means clustering and generates visualisation plots.
  - `cluster_summary.py`: Computes statistical profiles for each customer segment.
- `images/`: Saved visualisations (`customer_segments.png`, `elbow_plot.png`, `cluster_sizes.png`, `cluster_profiles.png`).
- `app.py`: Interactive Streamlit dashboard.
- `requirements.txt`: Python dependencies.

---

## 📈 Cluster Insights
The K-Means model groups customers into 5 behavioural segments (see the charts above):

1. **Cluster 0 (Moderate Income, Moderate Spending):** Average earners who maintain steady, moderate purchasing behaviour. This is the largest group at 40.5% of customers.
2. **Cluster 1 (High Income, High Spending):** Premium customers (target demographic) representing high earners with high spending scores.
3. **Cluster 2 (Low Income, High Spending):** Shoppers who spend heavily despite having lower annual incomes. This is the youngest group.
4. **Cluster 3 (High Income, Low Spending):** Wealthy customers who are cautious and conservative with their spending.
5. **Cluster 4 (Low Income, Low Spending):** Budget-conscious customers with lower income and spending scores.

---
## **Conclusions**

* Cluster 3 (high income, low spending) represents Blue-Mall's single largest uncaptured opportunity: visitors with significant purchasing power (~R88.2k income) who currently spend little (~17.1 score), possibly due to a mismatch with existing tenant offerings.
* Cluster 1 (high income, high spending) is the premium target group and should be retained.
* Spending varies widely among customers with similar incomes, so broad advertising is unlikely to reach the right segments.

## **Recommendations**
1. Recruit luxury flagship brands, fine dining, and premium specialty retailers to convert Cluster 3, while zoning high-end contemporary fashion and beauty for Cluster 1.
2. Direct high-income foot traffic past curated experiential spaces (e.g., VIP lounges, artisanal food halls, bespoke services) to reduce psychological barriers to spending.
3. Replace broad advertising with geofenced digital promotions and loyalty app perks tailored specifically to high-income and high-spending segments.

## **Limitations**
The dataset contains 200 customers in a single snapshot. Spending Score is a mall-assigned index, not actual sales. It has no tenant, zone, or revenue data, so leasing and marketing recommendations are inferred from segment profiles and have not been tested.

## ⚙️ How to Run Locally

1. **Clone the repository:**
   ```bash
   git clone https://github.com/tapmash/blue-mall.git
   cd blue-mall
   ```
2. **Install dependencies:**
   ```bash
   pip install -r requirements.txt
   ```
3. **Add the dataset** to `data/Customers.csv`.
4. **Run the dashboard:**
   ```bash
   python -m streamlit run app.py
   ```
