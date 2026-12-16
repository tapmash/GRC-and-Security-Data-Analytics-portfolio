# Statistical Login Anomaly Detection: Analytical Report

## 1. Purpose and data

This project detects anomalous authentication activity in a 30-day log (1 to 30 October 2026) and presents the trend in an interactive dashboard. The dataset has 4,682 login events from 20 users, 7 source IPs and 4 source countries. It is **synthetic** and contains one simulated attack scenario, which is used only to evaluate the detection methods after detection is complete.

Detection ran on the full dataset without using the scenario labels. A "normal baseline" view, which excludes the injected events, was used only for comparison charts.

## 2. Normal authentication patterns

| Measure | All events | Normal baseline |
|---|---|---|
| Login events | 4,682 | 4,532 |
| Failed logins | 758 | 608 |
| Failure rate | 16.19% | 13.42% |

- **Volume:** in the baseline, failures run at about 20 per day (608 over 30 days), peaking at 26 on 6 and 13 October. This is roughly one failure per user per day.
- **Timing:** normal failures are concentrated in business hours, with the highest counts at 10:00, 09:00 and 11:00 UTC. Normal activity runs from about 06:00 to 19:00 UTC, with no activity between 03:00 and 05:00 UTC.
- **Failure reasons:** the three reasons are evenly spread in the baseline: unknown device 34.38%, MFA timeout 34.21% and incorrect password 31.41%.
- **Sources:** baseline failures come from South Africa (405), the United Kingdom (106) and Zimbabwe (97), using six known IP addresses and four device types.
- **Busiest accounts:** the highest baseline failure counts are user09 (41), user05 (39) and user01 (34), with no account standing out.

## 3. Detected anomaly

All methods identified the same single event cluster:

| Attribute | Finding |
|---|---|
| Account | user07 |
| Date and time | 24 October 2026, 01:05:00 to 02:04:36 UTC |
| Failed logins | 150, about one attempt every 24 seconds |
| Source IP | 203.0.113.77 (not used by any other event) |
| Source country | Unknown |
| Device | Unknown / Automated client |
| Failure reason | Incorrect password (all 150) |
| MFA outcome | Not triggered (all 150) |

24 October had 168 failures in total, against a normal maximum of 26 on any other day. The burst took place at 01:00 to 02:00 UTC, well outside normal activity hours. It also changed the overall picture: incorrect passwords rose from 31.41% to 44.99% of failures, and the "Unknown" country appeared for the first time.

The pattern (a single automated client, one IP, one account, an incorrect password each time) is consistent with an automated password-guessing attack. Because MFA was never triggered, none of the attempts got past the password check.

## 4. Statistical findings

- **Standard daily z-score:** user07 scored 5.29 on 24 October (mean 6.03, standard deviation 27.20). Every other user-day scored below 1.6. A single day's z-score cannot exceed about 5.3 over a 30-day window, because the burst is part of its own baseline and inflates the standard deviation. The score therefore detected the burst but understates its size.
- **Robust daily z-score (median/MAD):** user07 scored 100.50 (median 1, MAD 1), against at most 1.71 for any other user-day. The robust method is not distorted by the burst and separates it far more clearly.
- **Hourly z-score:** the 01:00 hour (138 failures) scored 26.67 and was flagged. The 02:00 hour (12 failures) scored 2.28, below the threshold, so **12 of the 150 events were missed** (92.0% recall). The burst crossed a clock-hour boundary, which splits the count.
- **Minimum-count condition:** 563 user-hours exceeded z = 3, but only one also had at least 5 failures. Hourly counts are mostly zero, so a single failure scores a high z-score, and the minimum count is what keeps the flags meaningful.
- **Rolling 60-minute window:** 137 window ends were flagged, all for user07. The trailing window ending at 02:04:36 contained all 150 failures, so the rolling method caught the entire burst regardless of the clock hour. Its baseline was built from the user's 60-minute counts sampled every 5 minutes, which avoids the burst inflating its own baseline.

| Method | TP | FP | FN | TN | Precision | Recall | FPR |
|---|---|---|---|---|---|---|---|
| Daily standard | 150 | 0 | 0 | 608 | 100% | 100% | 0% |
| Daily robust | 150 | 0 | 0 | 608 | 100% | 100% | 0% |
| Hourly | 138 | 0 | 12 | 608 | 100% | 92.0% | 0% |
| Rolling 60-min | 150 | 0 | 0 | 608 | 100% | 100% | 0% |
| Combined (any) | 150 | 0 | 0 | 608 | 100% | 100% | 0% |

Evaluation is at event level on the 758 failed events (150 positive, 608 negative). **Sensitivity analysis:** all nine combinations of z-threshold (2.5, 3, 4) and minimum count (3, 5, 10) gave identical results for every method. The burst is far larger than any normal variation, so the results do not depend on the thresholds chosen.

## 5. Possible account compromise

After the last flagged failure (02:04:36 UTC), user07 had **six successful logins** within 24 hours, between 06:10 and 13:59 UTC on 24 October. They came from four of the known IPs (196.25.1.24, 196.25.2.18, 196.25.3.7 and 196.25.5.9), five on Android/Chrome and one on macOS/Safari. Four were approved by MFA and two did not require it.

**None came from the attacking IP (203.0.113.77) or the automated device.** The data therefore shows no sign that the attack succeeded. This does not prove that the account is safe: the attacker could have used another IP, and the data holds no information on activity after the 24-hour window. The account should still be verified (see below). Country changes alone were not treated as suspicious, because normal activity in this dataset also shows users appearing from different countries within minutes.

## 6. Recommended security actions

1. **Block or rate-limit 203.0.113.77** and add the "Unknown / Automated client" device signature to monitoring.
2. **Verify user07:** confirm the six post-attack logins with the user, and force a password reset as a precaution.
3. **Lock or throttle accounts after repeated failures.** For example, require a challenge or a temporary lockout after 5 failed logins within 10 minutes for one account.
4. **Alert on a rolling 60-minute window,** not only on hourly counts, to avoid missing bursts that span a clock-hour boundary. Keep a minimum failure count in every rule to limit false alarms.
5. **Use the robust (median/MAD) baseline** alongside standard z-scores for per-user thresholds, because it is not distorted by the spike it is trying to detect.
6. **Extend MFA coverage.** MFA was never triggered for the attack, but 1,326 successful logins (about a third of all successes) did not require MFA. Requiring MFA for every login would limit the damage of a guessed password.
7. **Monitor out-of-hours activity and unknown-origin traffic.** The attack ran at 01:00 to 02:00 UTC from an unresolved country, so both are useful signals when combined with failure counts.
