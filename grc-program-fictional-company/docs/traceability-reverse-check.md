## Reverse Check: Risks R01 to R15 against POL-001

Source: risk-register.md v1.0 and the approved rows of traceability.md.
"Partial" means a statement touches the risk but does not address all of its text.

| Risk | Short title | Statements covering it | Status |
|---|---|---|---|
| R01 | Leaver keeps access (incl. CartSmartz Seller Portal) | 4.3.1, 4.3.2, 4.3.3, 4.3.4, 4.3.7, 4.7.8, 5.6 | Covered |
| R02 | Muza privileged access, no review | 4.5.1, 4.5.2, 4.5.5, 4.5.6, 4.6.2, 4.7.3, 4.7.4, 4.7.5, 4.7.6, 4.7.7 | Covered |
| R03 | Stolen or phished admin password | 4.4.1, 4.4.2, 4.4.6, 4.5.3, 5.6 | Covered |
| R04 | Vendor default password | 4.4.5 | Covered |
| R05 | Dormant standard account | 4.6.3, 4.6.4, 5.8 (partial) | Covered |
| R06 | Shared corporate banking credential | 4.4.4 | Covered (no statement names banking; to verify the bank mandate, R06 validation item) |
| R07 | Hijacked remote session on unmanaged device | 4.4.1, 4.4.2 (partial) | **Partial: gap.** MFA for remote access is required, but no statement says whether personal or unmanaged devices are allowed. |
| R08 | Role change, old access not removed | 4.2.1, 4.2.2, 4.2.3, 4.2.4, 4.6.1, 4.6.6 | Covered |
| R09 | Leaver's POS PIN stays active | 4.3.1, 4.3.2, 4.3.3, 4.3.4, 4.3.6, 4.8.1, 4.8.2, 5.6, 4.4.3 (partial) | Covered |
| R10 | Departed Muza engineer's account stays active | 4.5.5, 4.7.1, 4.7.2, 4.7.3, 4.7.5, 4.7.6, 4.7.7 | Covered |
| R11 | Joiner permissions copied from a colleague | 4.1.3, 4.1.4, 4.2.3, 4.6.1 | Covered (the role-to-access matrix is not in the repo, to verify) |
| R12 | One Systems Administrator on 21 of 24 systems | 4.5.1, 4.5.2, 4.5.3, 4.5.4, 4.5.6, 4.5.7 | Covered |
| R13 | Informal, unrecorded approvals | 4.1.1, 4.1.2, 4.1.4, 4.1.5, 4.1.6, 4.2.1, 4.6.4, 4.6.5, 4.6.6, 5.2, 5.5, 5.6 | Covered |
| R14 | Leaver keeps physical keys and cards | 4.3.5, 4.8.1, 4.8.2, 4.8.4, 4.8.3 (partial), 4.8.5 (partial) | Covered |
| R15 | Terminals administered only by the bank, tampering undetected | 4.8.6 | **Partial.** 4.8.6 covers physical inspection. R15 also says Bright Bean cannot tell who changed terminal settings, and no statement addresses that. |

## Statements with no direct risk

| Statement | Treatment |
|---|---|
| 4.4.3 (unique POS authentication) | No risk covers it directly; R09 is a partial link. |
| 4.4.7 (service accounts) | Gap, per the risk-register Coverage Gaps Note (PCI 8.6.1). |
| 4.8.3 (visitor escort) | No risk covers it directly; R14 is a partial link. |
| 4.8.5 (least privilege, physical) | No risk covers it directly; R14 is a partial link. |
| 5.1, 5.3, 5.4, 5.7 (exception governance) | No risk covers them directly (governance). |

## Findings for Task 3 (corrections)

1. **R07 gap.** Either add a statement on device requirements for remote access, or record R07 as a documented gap. Read R07's validation item first: whether personal or unmanaged devices are permitted is not yet known.
2. **R15 gap.** The policy does not address who can change terminal settings. The terminals are administered by the Acquiring Merchant Bank (systems-inventory.md).
3. **4.5.7 and Tier 1.** Card Payment Terminals are Tier 1 but administered by the bank, so the IT Manager may not be able to name a backup administrator there.
4. **Access Control Standard.** Many statements say "per the Access Control Standard". That file is not in the repo. Decide whether to write it or put the values in the policy.
5. **Obligations without a register row.** PCI 8.4.3 (4.4.2), the PCI Req 9 visitor sub-requirement (4.8.3), and the Section 5 governance rows are marked "to verify". Decide whether to add them to obligations.md.
6. **Open validation items** (V1 to V4, R02, R04, R06, R07, R09, R10, R14, R15) carry over into the policy and need an owner.
