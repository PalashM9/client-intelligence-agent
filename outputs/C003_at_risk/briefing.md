# Brenmoor Football League – At-Risk Briefing  

## Headline and risk assessment  
- Contract renewal is approaching with **notice deadline passed** (2026-10-02) and only **30 days** left to give notice, creating immediate churn risk[contracts:K-0005][calc:contract_status].  
- **Live Streaming usage is declining** (-22.6% YoY, trend “declining”) while other products remain stable, indicating a potential downgrade signal[calc:usage_trend].  
- Support tickets show **two recent P2 outages** (T-0222, T-0243) with a low CSAT score of **3.0** on one incident, suggesting dissatisfaction that could drive churn[ticket:T-0222][ticket:T-0243][calc:support_summary].  
- No open tickets currently, but the recent outage history and low CSAT raise concern[calc:support_summary].  
- Opportunity O-0003 for renewal is in “Proposal” stage, awaiting board approval, but the board decision is still pending[opp:O-0003][calc:opportunities].  

## Usage signals  
- **STREAM (Live Streaming)** – avg last 3 m = 430.7 hours, **-22.6 % YoY**, trend **declining**[calc:usage_trend].  
- **FAN_INSIGHTS** – avg last 3 m = 18 users, **+7.8 % YoY**, trend **stable**[calc:usage_trend].  
- **INTEGRITY** – avg last 3 m = 261.7 matches, **+3.0 % YoY**, trend **stable**[calc:usage_trend].  
- **STATS_ARCHIVE** – avg last 3 m = 158.7 k queries, **+6.3 % YoY**, trend **stable**[calc:usage_trend].  

## Support signals  
- 5 tickets in the last 180 days, same volume as previous window (change 0 %)[calc:support_summary].  
- Priority breakdown: P2 = 2, P3 = 2, P4 = 1; no P1 tickets[calc:support_summary].  
- Notable incidents:[calc:support_summary]  
  - T-0222 (P2, Outage) – “Stream buffering on mobile app” – CSAT 3.0[ticket:T-0222].  
  - T-0243 (P2, Outage) – “Feed unavailable for 20 minutes” – no CSAT recorded[ticket:T-0243].  
- Average CSAT in window = 3.75 (down from 4.67 previously)[calc:support_summary].  

## Contract and commercial signals  
- Active renewal contract K-0005 runs to **2026-12-31**; **notice period 90 days** with deadline **2026-10-02** already passed[contracts:K-0005][calc:contract_status].  
- ARR = EUR 235,000 across four product lines (STREAM 110,000; STATS_ARCHIVE 40,000; INTEGRITY 50,000; FAN_INSIGHTS 35,000)[contracts:K-0005].  
- Renewal opportunity O-0003 (amount EUR 258,500) is in “Proposal” stage, awaiting board sign-off[opp:O-0003][calc:opportunities].  

## Relationship context  
- Meeting note N-006 (2026-09-18) reports the commercial director saying streaming usage is “up massively” and renewal “basically agreed” at +10 %[note:N-006].  
- Earlier note N-007 (2026-04-02) shows a positive view of Integrity alerts with no action items[note:N-007].  
- The streaming usage trend from the data contradicts the “up massively” comment; this discrepancy should be clarified with the client[calc:usage_trend][note:N-006].  

## Recommended actions  
- **Urgent:** Contact the commercial director to confirm actual streaming usage and reconcile the “up massively” claim with the declining usage trend[calc:usage_trend][note:N-006].  
- **Escalate** the two recent P2 outage tickets, gather root-cause details, and propose remediation to improve CSAT[ticket:T-0222][ticket:T-0243][calc:support_summary].  
- **Confirm** board approval status for renewal O-0003; set a firm follow-up date before the contract end[opp:O-0003].  
- **Discuss** potential contract adjustments (e.g., reduced STREAM volume) to pre-empt a downgrade request given the usage decline[calc:usage_trend].  

## Data gaps and confidence  
- No data quality issues reported; overall confidence is **high**[calc:data_quality].  
- No conflicting meeting-note items flagged as “conflict” or “unconfirmed”[calc:data_quality].  
- Missing qualitative insight on why streaming usage is declining despite the client’s positive comment[calc:data_quality].

---
## Verification
- Status: PASSED.
- Numbers checked against tool outputs: 33; first-draft violations: 6; repaired by model: True.
- Lines removed: 0.