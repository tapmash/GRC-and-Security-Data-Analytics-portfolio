# GRC and Security Data Analytics Portfolio

A curated portfolio showcasing hands-on work across **Governance, Risk, and Compliance (GRC)**, **threat intelligence & predictive modeling**, **security operations & network audit analytics**, **statistical anomaly detection**, and **data-driven segmentation**.

> **Credential Highlight:** CompTIA Security+ (`SY0-701`) certified, with practical implementations spanning policy authoring, framework control mapping, Python analytics, SQL databases, interactive dashboards, and anomaly detection workflows.

---

## Portfolio Overview

| # | Project Folder | Domain Focus | Core Tools & Standards | Key Deliverable |
|---|---|---|---|---|
| 1 | `grc-program-fictional-company` | Enterprise GRC & Compliance | NIST CSF 2.0, NIST SP 800-53, CIS Controls, PCI DSS, POPIA | Policies, 15-item risk register, gap assessment & control mappings |
| 2 | `grc-threat-intelligence-pipeline-PowerBI-python` | Threat Intelligence & ML | Python, Power BI | Threat intelligence workflow & Random Forest harm model (**91.77%** test accuracy) |
| 3 | `ruifx-soc-security-analytics-mysql-powerbi` | Security Audit & SOC Analytics | Kali Linux (Nmap), Python, MySQL, Power BI | Simulated network scan ingestion, relational security DB & executive dashboards |
| 4 | `statistical-login-anomaly-detection` | Identity & Access Analytics | Python, Streamlit, Pandas | Interactive login anomaly detection web application (`app.py`) |
| 5 | `blue-mall-customer-segmentation-python-sql-vs_code` | Data Analytics & Segmentation | Python (`pandas`, `seaborn`), MySQL, VS Code | K-Means customer segmentation & commercial leasing insights |

---

## Featured Projects

### 1. GRC Program for a Fictional Organization (`grc-program-fictional-company`)
Developed a foundational GRC program for **Bright Bean Coffee Co.** (a fictional organization), translating business and security requirements into actionable governance artifacts:
* **Core Policies:** Access Control, Password, Acceptable Use Policy (AUP), and Incident Response.
* **Risk & Gap Analysis:** Authored a 15-item risk register and gap assessment to prioritize remediation effort.
* **Framework Traceability:** Mapped controls to **NIST CSF 2.0**, **NIST SP 800-53**, **CIS Controls**, **PCI DSS**, and **POPIA**.

### 2. GRC Threat Intelligence Pipeline (`grc-threat-intelligence-pipeline-PowerBI-python`)
Built a threat intelligence analytics and harm-prediction pipeline using **Python** and **Power BI**:
* **Predictive Modeling:** Trained and evaluated a Random Forest classifier to predict harm outcomes, achieving **91.77% test accuracy**.
* **Visual Reporting:** Produced Python charts and Power BI views to communicate risk patterns and threat indicators clearly for decision-makers.

### 3. Simulated Enterprise Security Audit & SOC Analytics (`ruifx-soc-security-analytics-mysql-powerbi`)
Designed a simulated security audit and analytics workflow for **Ruifx** (a fictional organization):
* **Reconnaissance & Ingestion:** Processed simulated Nmap scan output (`ruifx_network_scan.txt`) into a **MySQL** database (`ruifx_sec_db`) using a Python ingestion script (`ingest.py`).
* **Executive Visibility:** Built **Power BI** dashboards to summarize exposure findings and support security prioritization.

### 4. Statistical Login Anomaly Detection (`statistical-login-anomaly-detection`)
Created an interactive web application in **Python** using **Streamlit** and **Pandas** (`app.py`) to inspect authentication records (`logins_dataset.csv`) and flag statistical outliers in login behavior for rapid analyst triage.

### 5. Customer Segmentation Analytics (`blue-mall-customer-segmentation-python-sql-vs_code`)
Applied **K-Means clustering** in **Python** (`pandas`, `seaborn`) alongside **MySQL** and **VS Code** on customer demographic and spending data (`Customers.csv`) to group customer segments and support commercial leasing recommendations.

---

## Repository Navigation

* [GRC Program — Fictional Company](./grc-program-fictional-company)
* [GRC Threat Intelligence Pipeline (Power BI + Python)](./grc-threat-intelligence-pipeline-PowerBI-python)
* [Ruifx SOC & Security Analytics (MySQL + Power BI)](./ruifx-soc-security-analytics-mysql-powerbi)
* [Statistical Login Anomaly Detection](./statistical-login-anomaly-detection)
* [Blue Mall Customer Segmentation (Python + SQL + VS Code)](./blue-mall-customer-segmentation-python-sql-vs_code)