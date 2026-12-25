# Brenmoor Football League – At-Risk Briefing  

## Headline and risk assessment  
- **High churn risk**: streaming usage is declining, the contract notice deadline has already passed, and CSAT has fallen from 4.67 to 3.75, while the renewal is still only at proposal stage [calc:usage_trend][calc:contract_status][calc:support_summary][opp:O-0003]  
- **Mitigating signals**: recent meeting notes report “streaming usage is up massively” and a “renewal basically agreed” [note:N-006]  

## Usage signals  
- **Live Streaming (STREAM)** – average of last 3 months 430.7 streamed hours, **trend declining** [calc:usage_trend]  
- **Integrity Monitoring (INTEGRITY)** – average of last 3 months 261.7 matches monitored, **trend stable**, utilisation 87.2 % [calc:usage_trend]  
- **Historical Stats Archive (STATS_ARCHIVE)** – average of last 3 months 158.7 k queries, **trend stable**, utilisation 79.3 % [calc:usage_trend]  
- **Fan Engagement Analytics (FAN_INSIGHTS)** – average of last 3 months 18.0 active dashboard users, **trend stable**, utilisation 72.0 % [calc:usage_trend]  

## Support signals  
- **Ticket volume**: 5 tickets in the last 180 days, same as the previous window (0 % change) [calc:support_summary]  
- **Priority mix**: 2 P2, 2 P3, 1 P4; no P1 tickets [calc:support_summary]  
- ⚠️ [unverified] **Notable outages**:  
  - T-0222 (P2, “Stream buffering on mobile app for second-division matches”, CSAT 3.0) [ticket:T-0222]  
  - T-0243 (P2, “Feed unavailable for 20 minutes”, no CSAT) [ticket:T-0243]  
- **Customer satisfaction**: average CSAT 3.75 (4 responses) vs 4.67 in the prior window – a decline [calc:support_summary]  
- **Open tickets**: none [calc:support_summary]  

## Contract and commercial signals  
- **Current contract**: K-0005, active, ends 2026-12-31, **notice deadline 2026-10-02 has passed** [contracts:K-0005][calc:contract_status]  
- **Days to contract end**: 60 days [contracts:K-0005]  
- **Renewal mechanics**: does not auto-renew; requires signed renewal before end date [contracts:K-0005]  
- **Renewal opportunity**: O-0003, stage Proposal, amount EUR 258,500, expected close 2026-12-15, “awaiting client board approval” [opp:O-0003]  

## Relationship context  
- **Positive note (2026-09-18)**: commercial director says streaming usage is “up massively” and renewal “basically agreed” at +10 % [note:N-006]  
- **Contrasting usage data**: streaming usage trend is **declining** per system metrics [calc:usage_trend] – does the director’s perception reflect a different segment or recent surge not captured in the 3-month average?  
- **Integrity review (2026-04-02)**: league happy with alert reporting, no action items [note:N-007]  

## Recommended actions  
- **Clarify streaming usage perception**: ask the commercial director to detail the “up massively” comment and compare with the latest usage numbers [calc:usage_trend][note:N-006]  
- **Address recent outage tickets**: follow up on T-0222 and T-0243 to ensure root causes are resolved and CSAT improves [ticket:T-0222][ticket:T-0243]  
- **Confirm renewal timeline**: given the missed notice deadline, push for a signed renewal before the contract end date [contracts:K-0005][opp:O-0003]  
- **Monitor CSAT trend**: propose a short-term satisfaction survey to identify drivers of the drop from 4.67 to 3.75 [calc:support_summary]  
- **Explore upsell or scope adjustment**: discuss whether the league would benefit from additional streaming capacity or a revised package, especially if usage rebounds [calc:usage_trend]  

## Data gaps and confidence  
- **Data quality**: no reported issues; confidence high [calc:data_quality]  
- ⚠️ [unverified] **Missing information**: no explicit competitor trial data, no formal downgrade request, and the meeting note’s usage claim is not quantified.  

---

---
## Verification
- Status: FAILED 2 check(s); unsupported lines removed, uncited lines flagged.
- Numbers checked against tool outputs: 30; first-draft violations: 2; repaired by model: False.
- Lines removed: 0.