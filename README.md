# GRC and Security Data Analytics Portfolio

 ## **Tapera Mashandudze**  
CompTIA Security+ Certified | Statistics postgraduate | Aspiring Junior GRC Analyst / SOC Analyst  
[tmashand@gmail.com](mailto:tmashand@gmail.com) | [github.com/tapmash](https://github.com/tapmash) | [linkedin.com/in/tapmash](https://www.linkedin.com/in/tapmash)


I combine governance, risk and compliance (GRC) with data analysis. These five projects show how I turn security and business data into risk registers, detection logic, dashboards and clear recommendations.

---

## Skills at a Glance

| Area | Evidence |
|---|---|
| **GRC** | Risk register, policy writing with traceability to POPIA, PCI DSS, CIS Controls and NIST CSF |
| **SOC and detection** | Statistical login anomaly detection, Nmap scan analytics, threat intelligence reporting |
| **Data and analytics** | Python (pandas, scikit-learn), SQL (MySQL), statistics, K-Means clustering |
| **Reporting** | Power BI and Streamlit dashboards, executive-style summaries |
| **Foundation** | CompTIA Security+ |

---

## Projects

| # | Project | What it shows | Tools |
|---|---|---|---|
| 1 | [GRC Program: Bright Bean Coffee Co.](01-grc-program-fictional-company) | Risk assessment, policy writing, control traceability | Markdown, POPIA, PCI DSS, CIS, NIST CSF |
| 2 | [GRC Threat Intelligence Pipeline](02-grc-threat-intelligence-pipeline) | Turning incident data into executive risk reporting | Python, Power BI |
| 3 | [RuiFX SOC Security Analytics](03-ruifx-soc-security-analytics) | Nmap scan to database to dashboard | Python, MySQL, Power BI |
| 4 | [Statistical Login Anomaly Detection](04-statistical-login-anomaly-detection) | Detecting a brute-force burst with statistics | Python, Streamlit |
| 5 | [Blue-Mall Customer Segmentation](05-blue-mall-customer-segmentation) | Clustering and business recommendations | Python, scikit-learn, Streamlit |

### 1. GRC Program: Bright Bean Coffee Co. (fictional)
Builds the access control side of a GRC program for a fictional South African coffee company: company profile, legal and regulatory obligations, systems inventory and tiering, a 15-item access control risk register scored on likelihood and impact, and an Access Control Policy (POL-001). A traceability matrix links every policy statement to a risk and to POPIA, PCI DSS, CIS Controls and NIST CSF references, and flags anything still to be verified.\
**Shows:** risk assessment, policy writing, framework mapping, audit-style documentation.

### 2. GRC Threat Intelligence Pipeline
Python scripts clean an incident dataset, run exploratory and regional analysis, generate charts and an executive briefing, and feed a Power BI dashboard built for CISOs and risk committees.\
**Shows:** data cleaning, EDA, translating security data into governance-level reporting.

### 3. RuiFX SOC Security Analytics
Parses Nmap scan logs with Python, loads them into a MySQL schema, and reports on threat severity distribution and port exposure in Power BI.\
**Shows:** log parsing, SQL data modelling, attack surface analysis, SOC-style dashboards.

### 4. Statistical Login Anomaly Detection
Applies daily, robust (median and MAD), hourly and rolling 60-minute z-score methods to a synthetic 30-day dataset of 4,682 login events. It found a simulated burst of 150 failed logins against one account from a single IP in about an hour, with no false positives on that scenario. The hourly method caught 138 of 150 events because the burst crossed an hour boundary, while the rolling window caught all 150. Results are limited to one simulated scenario, which the project states openly.\
**Shows:** applied statistics for detection, evaluation discipline, security investigation, dashboarding.\
**Live dashboard:** [Open the Streamlit app](https://statistical-app-anomaly-detection-avi9ncw36ntqnhnfrt8rml.streamlit.app/)

### 5. Blue-Mall Customer Segmentation
K-Means segmentation of 200 mall customers into five behavioural groups, with an interactive Streamlit dashboard and leasing and marketing recommendations. The key finding is a high-income, low-spending segment that represents the biggest untapped opportunity.\
**Shows:** machine learning, data storytelling, turning analysis into business actions.

---

## Tools
Python, pandas, scikit-learn, Matplotlib, Plotly, Streamlit, MySQL, Power BI, Nmap output analysis, Git and GitHub, VS Code.

## Certification
- CompTIA Security+

## Repository Layout
Each project has its own numbered folder with its own README. Projects 1, 2, 4 and 5 keep their full commit history.

---

*All data in these projects is fictitious, synthetic or publicly available, and is used for learning purposes.*
