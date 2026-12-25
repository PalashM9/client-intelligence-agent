# Brenmoor Football League – Renewal Briefing  

## Headline  
- Contract ends 2026-12-31; notice deadline 2026-10-02 already passed, so renewal must be signed immediately to avoid lapse [contracts:K-0005][calc:contract_status]  
- ARR EUR 235,000 with a proposed renewal opportunity of EUR 258,500 in Proposal stage [contracts:K-0005][opp:O-0003]  
- Usage is below included volumes for all products; no over-age charges observed [calc:usage_trend]  
- Two recent P2 outage tickets (T-0222, T-0243) with mixed CSAT scores; no open tickets [ticket:T-0222][ticket:T-0243][calc:support_summary]  

## Contract and renewal position  
- Current renewal contract (K-0005) runs 2024-01-01 to 2026-12-31, auto-renew N, notice period 90 days [contracts:K-0005][calc:contract_status]  
- If no renewal is signed, service will terminate on 2026-12-31 [contracts:K-0005][calc:contract_status]  
- Open renewal opportunity O-0003 valued at EUR 258,500, stage Proposal, expected close 2026-12-15 [opp:O-0003][calc:opportunities]  

## Usage and value delivered  
- **STREAM**: avg 430.7 h/month (71.8 % of 600 included); trend declining [calc:usage_trend]  
- **STATS_ARCHIVE**: avg 158.7 k queries/month (79.3 % of 200 included); trend stable [calc:usage_trend]  
- **INTEGRITY**: avg 261.7 matches/month (87.2 % of 300 included); trend stable [calc:usage_trend]  
- **FAN_INSIGHTS**: avg 18.0 users/month (72.0 % of 25 included); trend stable [calc:usage_trend]  
- No month in the last 12 exceeded included units for any product [calc:usage_trend]  

## Support health  
- 5 tickets in last 180 days, all P2 or lower; no P1 tickets [calc:support_summary]  
- Notable P2 outages: T-0222 (stream buffering, CSAT 3.0) and T-0243 (feed unavailable 20 min, no CSAT) [ticket:T-0222][ticket:T-0243]  
- Avg CSAT this window 3.75 vs 4.67 previous window – slight decline [calc:support_summary]  
- No open tickets [calc:support_summary]  

## Relationship context  
- Account owner Tomas Ferreira since 2020-08-01 [clients:C003][calc:client_profile]  
- Tier Core, segment League/Federation, country NL [clients:C003][calc:client_profile]  
- Meeting notes: 2026-09-18 lunch – commercial director said streaming usage “up massively” and renewal “basically agreed” at +10 % pending board approval [note:N-006]  
- 2026-04-02 integrity review – league happy with reporting format, no actions [note:N-007]  

## Risks  
- Notice deadline missed – risk of service interruption on 2026-12-31 if renewal not executed [contracts:K-0005][calc:contract_status]  
- Recent outage tickets (P2) could be raised by the client as a reason to delay signing [ticket:T-0222][ticket:T-0243]  
- Slight CSAT decline may indicate growing dissatisfaction [calc:support_summary]  
- Meeting note N-006 suggests board approval still pending; if board delays, renewal may slip past expected close [note:N-006]  

## Recommended proposal and talking points  
- Emphasize that current usage is comfortably within contracted volumes, reinforcing value-for-money [calc:usage_trend]  
- Propose a modest ARR increase to EUR 258,500 (~+10 %) as referenced in the lunch discussion [note:N-006]  
- Offer a short-term service credit or SLA guarantee to address the two recent outage incidents [ticket:T-0222][ticket:T-0243]  
- Highlight the stable/increasing trends for Integrity, Stats Archive, and Fan Insights as continued value [calc:usage_trend]  
- Stress the urgency: renewal must be signed before 2026-12-31 to avoid lapse [contracts:K-0005][calc:contract_status]  

## Next steps  
1. Contact the commercial director today to confirm board approval status and any remaining concerns [note:N-006]  
2. Send the renewal paperwork (including the proposed ARR EUR 258,500) immediately [opp:O-0003]  
3. Offer a brief call to review the recent outage tickets and discuss any mitigation measures [ticket:T-0222][ticket:T-0243]  
4. Follow-up promptly to ensure a signed contract before the service end date [contracts:K-0005]  

## Data gaps and confidence  
- No data quality issues reported; confidence is **high** [calc:data_quality]  
- No historical over-usage months recorded, but one month of over-included usage (2025-12) for STREAM; no detail on impact [calc:usage_trend]  
- Meeting notes are subjective; the “up massively” claim for streaming usage conflicts with the declining usage trend shown in the data [calc:usage_trend][note:N-006]  
- No open support tickets, but CSAT scores are limited to 4 responses; broader sentiment unknown [calc:support_summary]

---
## Verification
- Status: FAILED 1 check(s); unsupported lines removed, uncited lines flagged.
- Numbers checked against tool outputs: 28; first-draft violations: 2; repaired by model: True.
- Lines removed: 1.
  - removed: - Notice deadline was 2026-10-02; today is 2026-12-25, so the deadline has passed [contracts:K-0005][calc:contract_status]