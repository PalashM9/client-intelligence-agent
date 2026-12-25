# Risk Briefing – Pellucid Odds (at_risk)

## Headline and risk assessment
- **Risk level:** Low – all usage metrics are growing, support volume is down, and the contract is active with ample notice period. No clear downgrade or churn signals appear in the data. [calc:usage_trend][calc:support_summary][calc:contract_status][note:N-011]

## Usage signals
- **Integrity Monitoring:** avg last 3 months = 373.0 (up 14.0 % YoY, up 19.9 % vs prior 3 months); trend = growing. Utilisation = 103.6 % of included units. [calc:usage_trend]  
- **Live Match Data Feed:** avg last 3 months = 5628.7 (up 12.5 % YoY, up 26.6 % vs prior 3 months); trend = growing. Utilisation = 93.8 % of included units. [calc:usage_trend]  
- **In-play Odds Feed:** avg last 3 months = 1657.0 (up 22.5 % YoY, up 28.5 % vs prior 3 months); trend = growing. Utilisation = 115.1 % of included units. [calc:usage_trend]  
- **Pre-match Odds Feed:** avg last 3 months = 927.0 (up 20.9 % YoY, up 31.8 % vs prior 3 months); trend = growing. Utilisation = 96.6 % of included units. [calc:usage_trend]  
- **Match Visualisation Widgets:** avg last 3 months = 52.7 (up 12.4 % YoY, up 22.8 % vs prior 3 months); trend = growing. Utilisation = 109.8 % of included units. [calc:usage_trend]  

All products show a “growing” trend per the usage_trend tool. [calc:usage_trend]

## Support signals
- Tickets in the last 180 days: 2 (down 50 % vs previous 180-day window). [calc:support_summary]  
- No P1 tickets in the window; average CSAT = 4.0 (down slightly from 4.5 previously). [calc:support_summary]  
- Open tickets: 0. [calc:support_summary]  

Support volume has fallen, severity is low, and satisfaction remains moderate. [calc:support_summary]

## Contract and commercial signals
- No pending contracts or renewal negotiations noted. [calc:contract_status]  

No downgrade or termination notices are present in the available data. [calc:contract_status]

## Relationship context
- Account owner: Grace Okafor; client since 2022-01-01; tier = Strategic. [calc:client_profile]  
- Meeting on 2026-10-01 notes a desire to **add live streaming for in-play customers next year** and an expansion discussion, not a reduction. [note:N-011]  

No competitor trial or scope-reduction signals appear in the notes. [note:N-011]

## Recommended actions
- **Confirm streaming interest:** Ask Grace to clarify the planned streaming scope, timeline, and any budget implications. (Based on meeting note indicating expansion.) [note:N-011]  
- **Review utilisation caps:** Several products are over-utilising included units (e.g., In-play Odds Feed 115.1 %, Widgets 109.8 %). Discuss potential overage fees or contract amendment. [calc:usage_trend]  
- **Maintain support engagement:** With low ticket volume, schedule a proactive health check to ensure any emerging issues are caught early. (Based on declining support volume.) [calc:support_summary]  
- **Monitor cross-sell opportunity:** Follow up on the STREAM opportunity to keep the pipeline active before the contract renewal window. [opp:O-0007]  

## Data gaps and confidence
- **Data quality:** No issues reported; confidence = high. [calc:data_quality]  
- ⚠️ [unverified] **Missing qualitative signals:** No explicit churn or downgrade indicators from CRM or recent meetings.  
- ⚠️ [unverified] **Support CSAT:** Only one CSAT response in the window, limiting reliability of the satisfaction trend.  
- ⚠️ [unverified] **Future usage forecasts:** No predictive data provided; trends are based on past 12-month history only.

---
## Verification
- Status: FAILED 5 check(s); unsupported lines removed, uncited lines flagged.
- Numbers checked against tool outputs: 44; first-draft violations: 11; repaired by model: True.
- Lines removed: 2.
  - removed: - Current contract (ID K-0015) runs 2025-01-01 to 2027-12-31, auto-renews unless notice is given by 2027-10-02 (notice deadline = 335 days a
  - removed: - Recent upsell (LIVE_DATA) was closed won in 2025; a cross-sell opportunity (STREAM) is open, expected close 2027-03-31. [opp:O-0008][opp:O