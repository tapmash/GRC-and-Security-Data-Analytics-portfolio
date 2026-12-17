@'
# Ruifx SOC Security Analytics Pipeline (Fictitious company)

An end-to-end security analytics and threat intelligence pipeline designed to ingest Nmap network scan logs into a local MySQL database, normalize vulnerability metrics, and power an executive Power BI dashboard.

<p align="center">
  <img src="ruifx_dashboard.png" width="100%" alt="Ruifx SOC Power BI Executive Dashboard">
</p>

---

## 📊 Executive Threat Intelligence & Analytics

### 1. Threat Severity Distribution
<p align="center">
  <img src="threat_severity_distribution.png" width="85%" alt="Threat Severity Distribution">
</p>

* **Analytical Overview:** Categorizes identified network vulnerabilities and host states into standardized severity tiers (Critical, High, Medium, Low). 
* **Key Security Insight:** Provides leadership with immediate visibility into high-risk attack vectors, allowing SOC analysts to prioritize remediation based on exploit likelihood.

### 2. Port Exposure & Attack Surface Analysis
<p align="center">
  <img src="port_exposure_analysis.png" width="85%" alt="Port Exposure Analysis">
</p>

* **Analytical Overview:** Maps active listening ports and exposed network services across scanned enterprise infrastructure (e.g., SSH, HTTP/HTTPS, MySQL).
* **Key Security Insight:** Highlights unauthorized or unmasked service exposures that expand the organization's external attack surface.

---

## 🛠️ Tech Stack & Pipeline Architecture
- **Data Ingestion & Parsing:** Python scripts leveraging regex and file I/O to parse raw Nmap scan logs.
- **Data Storage:** MySQL relational database for structured threat querying and historical tracking.
- **Data Visualization:** Power BI featuring a custom dark-blue high-contrast enterprise theme (`#0B132B` / `#1C2541`).
- **Version Control & Structure:** Git-managed repository with raw logs securely isolated in the `/data` directory.

## 🚀 Quick Start
1. Clone the repository:
   ```bash
   git clone [https://github.com/tmashandudze/ruifx.git](https://github.com/tmashandudze/ruifx.git)
   cd ruifx
