# Statistical Login Anomaly Detection 

In this project, I will apply statistical methods to a synthetic 30-day login dataset to detect anomalous authentication activity and present the findings through an interactive Streamlit dashboard and a written analytical report.

**Live dashboard here:** [streamlit_dashboard](https://statistical-app-anomaly-detection-avi9ncw36ntqnhnfrt8rml.streamlit.app/)

> **Data note:** the dataset is **synthetic** and contains **one simulated attack scenario**. Evaluation figures describe performance on that single scenario only and do not show how the methods would perform on real traffic or other attack types.

![Dashboard overview](charts/dashboard_overview.png)

## Objectives
The main objectives of this project are:
1. Describe normal authentication behaviour in terms of  basic metrics such as volumes, timing, failure reasons, or sources.
2. Detect anomalous login failures per user using daily, hourly, and rolling 60-minute statistical methods.
3. Investigate flagged activity by IPs, devices, countries, MFA outcomes, and  logins after the failures.
4. Evaluate the detection methods against the injected scenario, after detection is complete.
5. Present the trend and results in an interactive dashboard and an analytical report.

## Dataset summary

Our dataset **`data/logins_dataset.csv`:** consists of 4,682 login events from 1 to 30 October 2026 for a fictitious company comprising 20 users across 5 departments, 7 source IPs, 4 source countries, and 5 device types.

| Column | Description |
|---|---|
| `event_id`, `timestamp_utc` | Event identifier and UTC timestamp |
| `username`, `department` | The account and its department |
| `source_ip`, `source_country`, `device` | Origin and client of the login |
| `auth_result`, `failure_reason`, `mfa_result` | Outcome (SUCCESS/FAILURE), the reason for a failure, and the MFA result |
| `is_anomalous_scenario`, `scenario` | Ground-truth label for the injected scenario (**used only for evaluation**) |
| `event_date`, `event_hour_utc`, `is_failure`, `is_success` | Derived helper columns |

Overall: 3,924 successful logins, 758 failed logins, failure rate 16.19%.

## Tools used

Python, pandas, NumPy, Matplotlib, Seaborn, Plotly and Streamlit.

## Methodology

1. **Preparation:** timestamps converted to UTC datetimes; no missing values other than `failure_reason` on successful logins; no duplicate rows.
2. **Exploration:** failures by day, user, hour, country, reason, MFA result, device and IP, each shown for all events and for a **normal baseline** (injected events removed). Note that the baseline is used for comparison charts only, never for detection.
3. **Detection** runs on the full dataset and does not use the scenario labels.
4. **Investigation:** flagged users, source IPs, devices and countries, and any successful login by the same user within 24 hours after the last flagged failure.
5. **Evaluation:** labels are used only after detection, to score the methods.

## Detection methods

Activity is flagged only when both thresholds are met: a z-score of at least 3 and at least 5 failed logins. These defaults were fixed beforehand rather than tuned on the simulated attacks.

| Method | Baseline |
|---|---|
| **Daily standard** | Each user's mean and standard deviation of daily failures over a zero-filled user × date grid |
| **Daily robust** | Each user's median and Mean Absolute Deviation (MAD): `Z = 0.6745 × (X − median) / MAD` |
| **Hourly** | Each user's mean and standard deviation over a zero-filled user × hour grid |
| **Rolling 60-minute** | Trailing 60-minute failure count at each failed event, compared with the user's 60-minute counts sampled every 5 minutes over the whole period |

**Zero-spread rules**
- If a standard deviation is 0, the z-score is treated as missing and the minimum count decides on its own.
- If MAD is 0, the robust score uses `(X − median) / (1.253314 × MeanAD)`. If MeanAD is also 0, the minimum count decides on its own.
- These rules were not triggered in this dataset.


## Evaluation

**Evaluation uses failed events only.** Of the 758 failed events, the 150 injected failures are positives and the other 608 are negatives. An event counts as detected if it falls in a user-day or user-hour flagged by that method, or within the 60 minutes ending at a flagged rolling-window event.

| Method | TP | FP | FN | TN | Precision | Recall | FPR |
|---|---|---|---|---|---|---|---|
| Daily standard | 150 | 0 | 0 | 608 | 100% | 100% | 0% |
| Daily robust | 150 | 0 | 0 | 608 | 100% | 100% | 0% |
| Hourly | 138 | 0 | 12 | 608 | 100% | 92.0% | 0% |
| Rolling 60-min | 150 | 0 | 0 | 608 | 100% | 100% | 0% |
| Combined (any) | 150 | 0 | 0 | 608 | 100% | 100% | 0% |

A sensitivity analysis over z-thresholds (2.5, 3, 4) and minimum counts (3, 5, 10) gave identical results for every method (`results/sensitivity_analysis.csv`).

## Key findings

- **One major anomaly:** On 24 October 2026, between 01:05 and 02:04 UTC, user07 recorded 150 failed logins—roughly one every 24 seconds—all originating from a single IP address (203.0.113.77) with an unknown country and device. Every login attempt failed due to incorrect credentials, and MFA was never triggered. By comparison, the next-highest daily total was 26 failures.
- **Standard vs robust:** The standard daily z-score reached 5.29, close to its maximum possible value over 30 days, because the burst inflates its own baseline. The robust score reached 100.50.
- **Hourly weakness:** The burst crossed a clock-hour boundary, so the hourly method caught 138 of 150 events (92.0% recall). The rolling window caught all 150.
- **Compromise check:** Six successful logins by user07 within 24 hours came from known IPs and devices, none from the attacking IP. The data shows no sign that the attack succeeded, which does not prove the account is safe.

See `reports/analytical_report.md` for the full analysis, security recommendations and limitations.

## Limitations

This project only tests one fake attack, so it's really just a single example. The attacker is too easy to catch, the testing is fairly basic, and the 30-day baseline already includes the attack. Most of the work is done by a simple minimum-count rule, the tool checks logs in batches instead of live, and it still can't prove for sure that an account is safe. You can read the full list of limits in Section 7 of the report.

## Repository structure

```
├── data/logins_dataset.csv
├── src/detection.py              # shared detection logic
├── login_anomaly_analysis.py     # analysis, charts and results CSVs
├── app.py                        # Streamlit dashboard
├── make_dashboard_images.py      # regenerates the dashboard images
├── charts/                       # charts and dashboard images
├── results/                      # CSV outputs (daily, hourly, rolling, evaluation, sensitivity)
├── reports/analytical_report.md
├── .streamlit/config.toml        # dashboard theme
└── requirements.txt
```

## Reproduce the analysis

```powershell
git clone https://github.com/<your-username>/statistical-login-anomaly-detection.git
cd statistical-login-anomaly-detection
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt

python login_anomaly_analysis.py      # results CSVs and charts
python make_dashboard_images.py       # dashboard images
streamlit run app.py                  # interactive dashboard
```

On macOS or Linux, activate the environment with `source .venv/bin/activate`.
