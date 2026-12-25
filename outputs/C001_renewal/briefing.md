# Halden Bet – Renewal Briefing  

## Headline  
- Contract auto-renews on 2027-01-31 unless notice is given by 2026-12-02; notice deadline is 31 days away [calc:contract_status]  
- ARR is EUR 752,000, an 8.7 % increase versus the last renewal [calc:contract_status]  
- Open renewal opportunity in Negotiation stage for EUR 541,500 [opp:O-0001]  
- Usage for LIVE_DATA and ODDS_LIVE is well below included volumes (59.4 % and 57.8 % utilisation) indicating headroom for pricing discussion [calc:usage_trend]  
- Support tickets show rising latency issues, including several P1 incidents in the last 180 days that could delay signing [ticket:T-0249][ticket:T-0255][ticket:T-0269]  

## Contract and renewal position  
- Current contract K-0002 runs 2025-02-01 to 2027-01-31, auto-renews for 24 months unless notice is given by 2026-12-02 [contracts:K-0002][calc:contract_status]  
- Notice period is 60 days; days to notice deadline = 31 days [contracts:K-0002]  
- ARR = EUR 752,000; last renewal ARR was EUR 692,000, representing an 8.7 % increase [contracts:K-0001][contracts:K-0002][calc:contract_status]  
- Open renewal opportunity O-0001 (Negotiation) valued at EUR 541,500, expected close 2027-01-15 [opp:O-0001]  

## Usage and value delivered  
- **LIVE_DATA**: avg last 3 months 4,755.7 (units API calls thousands), utilisation 59.4 %; trend declining [calc:usage_trend]  
- **ODDS_LIVE**: avg last 3 months 1,110.3 (units markets priced thousands), utilisation 57.8 %; trend declining [calc:usage_trend]  
- **ODDS_PRE**: avg last 3 months 1,092.0, utilisation 85.3 %; trend stable [calc:usage_trend]  
- **STREAM**: avg last 3 months 533.7 streamed hours, utilisation 55.6 %; trend stable [calc:usage_trend]  
- All four products are under their included monthly volumes, providing capacity to negotiate reduced scope without overage risk [calc:usage_trend]  

## Support health  
- 9 tickets in the last 180 days, up from 3 in the prior window (+200 %) [calc:support_summary]  
- High-priority tickets: 4 P1, 4 P2; main categories latency (5) and data accuracy (2) [calc:support_summary]  
- Recent open tickets: T-0279 (P2, Data accuracy) and T-0284 (P1, Latency) opened 20 and 11 days ago [ticket:T-0279][ticket:T-0284]  
- Notable P1 incidents: latency spikes (T-0249, T-0255, T-0269) and outage (T-0255) with low CSAT scores (1–2) [ticket:T-0249][ticket:T-0255][ticket:T-0269]  
- Support sentiment appears deteriorating; could become a blocker if unresolved before signing [note:N-002]  

## Relationship context  
- Account owner: Maya Lindgren; client tier: Strategic; segment: Sportsbook; country: GB [calc:client_profile]  
- Quarterly review (2025-11-20) noted “good quarter” and acceptance of prior price increase “for now” [note:N-001]  
- Service call (2026-06-12) highlighted cooler tone and complaints about in-play latency [note:N-002]  
- Renewal pre-discussion (2026-10-07) revealed trial of a competing in-play odds supplier and procurement request for reduced in-play scope due to budget pressure [note:N-003]  

## Risks  
- **Notice deadline**: approaching; failure to act will lock in the current 24-month auto-renewal [calc:contract_status]  
- **Pricing pressure**: procurement seeking reduced in-play scope; ARR increase may be contested [note:N-003]  
- **Support issues**: multiple recent P1 latency incidents and low CSAT could cause client hesitation [ticket:T-0249][ticket:T-0255][ticket:T-0269]  
- **Competitive threat**: trial of another in-play odds supplier may lead to scope reduction or churn [note:N-003]  

## Recommended proposal and talking points  
- Emphasise the headroom in LIVE_DATA and ODDS_LIVE usage (≈59 % and 58 % utilisation) to justify current pricing or propose a modest reduction in scope [calc:usage_trend]  
- Offer a targeted latency SLA improvement plan and possible service credit for recent P1 incidents [ticket:T-0249][ticket:T-0255][ticket:T-0269]  
- Present a tiered renewal option:  
  1. **Full scope** – maintain current ARR EUR 752,000 [contracts:K-0002]  
  2. **Reduced in-play scope** – align with procurement request, price aligned to opportunity amount EUR 541,500 [opp:O-0001]  
- Ask for confirmation on the competitor trial details and any specific performance criteria they need [note:N-003]  

## Next steps  
1. Prepare renewal options (full vs reduced in-play) and send pricing before the notice deadline [note:N-003]  
2. Schedule a technical deep-dive on latency improvements before the notice deadline [ticket:T-0249][ticket:T-0255]  
3. Obtain client’s decision on notice by 2026-12-02 to avoid automatic renewal [calc:contract_status]  
4. Follow up on open tickets T-0279 and T-0284 to close them before signing [ticket:T-0279][ticket:T-0284]  

## Data gaps and confidence  
- No data quality issues reported; confidence is **high** [calc:data_quality]  
- No missing months in usage data; however, usage trends are based on limited recent windows (3 months) [calc:usage_trend]  
- Meeting notes are subjective; the client’s actual stance on pricing may differ from notes [note:N-003]

---
## Verification
- Status: PASSED.
- Numbers checked against tool outputs: 44; first-draft violations: 1; repaired by model: True.
- Lines removed: 0.