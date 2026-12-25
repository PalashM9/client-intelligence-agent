# Halden Bet – At-Risk Briefing  

## Headline and risk assessment  
- **Risk level: At risk of churn or downgrade** – declining usage on LIVE_DATA (-36.3% YoY, trend declining) and ODDS_LIVE (-40.0% YoY, trend declining) together with a surge in support tickets (200 % increase vs prior window) and multiple P1 incidents suggest growing dissatisfaction[calc:usage_trend][calc:support_summary].  
- **Contract deadline approaching** – notice deadline is 2026-12-02, 31 days away; failure to act could trigger a non-renewal or downgrade[calc:contract_status].  
- **Downgrade signals** – procurement is asking for pricing on a reduced in-play scope; the client is trialling a competitor for two leagues[note:N-003].  

## Usage signals  
- **LIVE_DATA** – average last 3 months 4755.7 (API calls thousands) vs 7464.7 same period last year (-36.3 %); utilisation 59.4 %; trend declining[calc:usage_trend].  
- **ODDS_LIVE** – average last 3 months 1110.3 (markets thousands) vs 1849.7 YoY (-40.0 %); utilisation 57.8 %; trend declining[calc:usage_trend].  
- **ODDS_PRE** – average last 3 months 1092.0 vs 1105.3 YoY (-1.2 %); utilisation 85.3 %; trend stable[calc:usage_trend].  
- **STREAM** – average last 3 months 533.7 hours vs 590.7 YoY (-9.6 %); utilisation 55.6 %; trend stable[calc:usage_trend].  

## Support signals  
- **Ticket volume** – 9 tickets in the last 180 days, up 200 % from the prior window (3 tickets)[calc:support_summary].  
- **Severity** – 4 P1 and 4 P2 tickets; P1 issues include latency spikes and an outage lasting 35 minutes[ticket:T-0249][ticket:T-0255][ticket:T-0269].  
- **CSAT** – average CSAT in window 1.5 (6 responses) versus 3.67 previously, indicating deteriorating satisfaction[calc:support_summary].  
- **Open tickets** – two open tickets (P2 Data accuracy, P1 Latency) aged 20 days and 11 days respectively[ticket:T-0279][ticket:T-0284].  

## Contract and commercial signals  
- **Current contract** – active renewal contract K-0002, ARR EUR 752,000, ends 2027-01-31; auto-renewal unless notice given by 2026-12-02[calc:contract_status].  
- **Notice period** – 60 days; 31 days remain before the notice deadline[calc:contract_status].  
- **Commercial opportunity** – open renewal negotiation (opp O-0001) for EUR 541,500; client has asked for pricing on a reduced in-play scope[opp:O-0001].  

## Relationship context  
- **Recent meetings** – 2025-11-20 quarterly review noted “happy with in-play coverage” but price increase accepted only “for now”[note:N-001].  
- 2026-06-12 service call highlighted “cooler tone” and complaints about latency spikes[note:N-002].  
- 2026-10-07 renewal pre-discussion revealed trial of a competitor’s in-play odds for two leagues and procurement pressure for reduced scope pricing[note:N-003].  

## Recommended actions  
- **Urgent outreach** – schedule a call before 2026-12-02 to discuss renewal options and address the competitor trial[note:N-003][calc:contract_status].  
- **Address support issues** – prioritize resolution of the two open tickets (P2 Data accuracy, P1 Latency) and provide a post-mortem for the recent P1 incidents[ticket:T-0279][ticket:T-0284].  
- **Propose a scoped downgrade** – present a reduced-in-play package aligned with the client’s request, highlighting cost savings while maintaining LIVE_DATA quality[opp:O-0001].  
- **Monitor usage** – set a weekly check on LIVE_DATA and ODDS_LIVE volumes to detect any further decline and intervene early[calc:usage_trend].  

## Data gaps and confidence  
- **Data quality** – no issues reported; confidence is high[calc:data_quality].  
- **Missing qualitative signals** – no direct feedback on streaming satisfaction beyond stable usage; unclear if streaming could be a growth lever[calc:usage_trend][note:N-001].  
- **Potential lag in ticket CSAT** – recent tickets lack CSAT scores, limiting full view of current satisfaction[ticket:T-0279][ticket:T-0284].

---
## Verification
- Status: PASSED.
- Numbers checked against tool outputs: 40; first-draft violations: 1; repaired by model: True.
- Lines removed: 0.