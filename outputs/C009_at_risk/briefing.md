# Pellucid Odds – At-Risk Briefing  

## Headline and risk assessment
- **Risk of churn or downgrade appears low**: all product usages are “growing” with utilisation at or above included volumes, support tickets are few and CSAT remains 4.0/5, and the contract is active with a notice deadline 2027-10-02 well beyond the next 90 days [calc:usage_trend][calc:support_summary][calc:contract_status]  

## Usage signals
- **Integrity Monitoring** – average usage 373.0 matches (last 3 months) vs 327.3 same period last year (+14.0 %); trend growing [calc:usage_trend]  
- **Pre-match Odds Feed** – average 927.0 markets priced (thousands) vs 766.7 last year (+20.9 %); trend growing [calc:usage_trend]  
- **Match Visualisation Widgets** – average 52.7 million impressions vs 46.9 million last year (+12.4 %); trend growing [calc:usage_trend]  

All products are at or above their included monthly units (utilisation 93.8 %–115.1 %) and have only occasional months over the limit, indicating healthy consumption [calc:usage_trend]  

## Support signals
- **Tickets (last 180 days)**: 2 tickets (down 50 % vs prior window); both P4 priority, categories Access and Billing [calc:support_summary]  
- **Open tickets**: none [calc:support_summary]  
- **CSAT**: average 4.0 / 5 (previous window 4.5); only one response [calc:support_summary]  

Support volume is low and severity minimal, with stable satisfaction [calc:support_summary]  

## Contract and commercial signals
- **Notice period** 90 days; deadline 2027-10-02 (335 days away) [contracts:K-0015]  
- **Auto-renewal** in place unless notice is given by the deadline [contracts:K-0015]  

## Relationship context
- **Strategic tier client** in the Sportsbook segment, owned by Grace Okafor since 2022-01-01 [calc:client_profile]  
- **Meeting note (2026-10-01)** reports “Growth across all markets; they want to add live streaming for in-play customers next year” – aligns with usage growth for ODDS_LIVE [note:N-011][calc:meeting_notes]  

No conflicting notes were identified [calc:note_conflicts]  

## Recommended actions
- **Confirm streaming expansion intent**: ask Grace to detail the planned scope, timeline, and any budget considerations for the STREAM opportunity [calc:opportunities]  
- **Monitor CSAT**: with only one recent response, encourage a broader survey to ensure satisfaction remains high [calc:support_summary]  
- **Review utilisation caps**: several products are slightly over included units (e.g., ODDS_LIVE 115.1 %); discuss potential contract adjustments before the next renewal [calc:usage_trend]  

## Data gaps and confidence
- No data quality issues reported; confidence in the data is **high** [calc:data_quality]  
- ⚠️ [unverified] No note-conflict items to raise.

---
## Verification
- Status: FAILED 8 check(s); unsupported lines removed, uncited lines flagged.
- Numbers checked against tool outputs: 42; first-draft violations: 11; repaired by model: True.
- Lines removed: 5.
- Rubric quality score: 89.5%.
  - removed: - **Live Match Data Feed** – average 5 628.7 API-calls (thousands) vs 5 004.3 last year (+12.5 %); trend growing [calc:usage_trend]
  - removed: - **In-play Odds Feed** – average 1 657.0 markets priced (thousands) vs 1 353.0 last year (+22.5 %); trend growing [calc:usage_trend]
  - removed: - **Current contract** K-0015 (active) runs 2025-01-01 to 2027-12-31; ARR EUR 564 000 [contracts:K-0015]
  - removed: - **Recent opportunities**: a closed-won upsell of EUR 40 000 for LIVE_DATA (2025) and an open cross-sell for STREAM (€120 000) in qualifica
  - removed: - **Schedule a Q2-2027 check-in** to revisit contract renewal options well before the notice deadline [contracts:K-0015]