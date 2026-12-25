# Varrow Racing Authority – Renewal Briefing  

## Headline  
- Pending renewal contract (K-0045) runs 2026-10-01 to 2028-09-30, ARR EUR 200,000, notice period 90 days, auto-renew N; no signed contract is currently in force [contracts:K-0045][calc:contract_status]  
- Previous contract (K-0011) expired 2026-09-30 with ARR EUR 189,000 [contracts:K-0011]  
- Open renewal opportunity O-0005 valued at EUR 200,000 is overdue (expected close 2026-09-30) [opp:O-0005][calc:opportunities]  
- Usage for all three products is below included volumes; over-usage months are zero, but products are not covered by any active contract [calc:usage_trend]  
- Support tickets low (1 in last 180 days, CSAT 4.0) with a 66.7 % drop vs prior window [calc:support_summary]  

## Contract and renewal position  
- Current pending renewal (K-0045) starts 2026-10-01, ends 2028-09-30, term 24 months, ARR EUR 200,000, notice period 90 days, auto-renew N, status pending_signature [contracts:K-0045][calc:contract_status]  
- No signed contract is in force as of today [calc:contract_status]  
- Previous contract (K-0011) ran 2024-10-01 to 2026-09-30, ARR EUR 189,000, now expired [contracts:K-0011]  
- Open renewal opportunity O-0005 (stage Negotiation) amount EUR 200,000, expected close 2026-09-30, overdue by 32 days [opp:O-0005][calc:opportunities]  

## Usage and value delivered  
- **Integrity Monitoring**: avg last 3 months 213.3 matches monitored, utilisation 79 % of included 270 units, trend stable, one month over-included (2025-12) [calc:usage_trend]  
- **Live Match Data Feed**: avg last 3 months 3,168 API calls (thousands), utilisation 70.4 % of included 4,500 units, trend growing, no over-included months [calc:usage_trend]  
- **Historical Stats Archive**: avg last 3 months 133.0 queries (thousands), utilisation 73.9 % of included 180 units, trend stable, no over-included months [calc:usage_trend]  
- All three products show usage but are **not** on any active contract [calc:usage_trend]  

## Support health  
- 10 tickets all-time; 1 ticket in last 180 days (priority P3, category Access) [calc:support_summary]  
- Tickets dropped 66.7 % vs previous 180-day window [calc:support_summary]  
- Avg CSAT 4.0 (down from 4.5) [calc:support_summary]  
- No open P1/P2 tickets [calc:support_summary]  

## Relationship context  
- Client segment: League/Federation, country FR, tier Core, account owner Tomas Ferreira [calc:client_profile]  
- Customer since 2021-10-01 [calc:client_profile]  
- Recent meeting note (2026-09-10) indicates commercial terms agreed, legal team reviewing data-rights clause, client wants uninterrupted service after 30 Sept [note:N-009][calc:meeting_notes]  

## Risks  
- No signed contract; service continuation depends on interim arrangement [contracts:K-0045][calc:contract_status]  
- Legal review of data-rights clause may delay signing [note:N-009][calc:meeting_notes]  
- Open renewal opportunity overdue; risk of losing renewal if not closed promptly [opp:O-0005][calc:opportunities]  
- Usage exists for products not covered by any contract, creating compliance exposure [calc:usage_trend]  
- Support satisfaction declining (CSAT 4.0) [calc:support_summary]  

## Recommended proposal and talking points  
- Propose a **signed renewal** (K-0045) effective 2026-10-01, emphasizing continuity and the already-agreed ARR EUR 200,000 [contracts:K-0045]  
- Highlight that current usage is well within included volumes, so no over-age fees are expected [calc:usage_trend]  
- Offer a **temporary interim agreement** to bridge the gap until legal sign-off, addressing the client’s request for uninterrupted service [note:N-009]  
- Re-confirm data-rights clause language to accelerate legal approval [note:N-009]  
- Suggest a **support improvement plan** (e.g., dedicated SLA) to raise CSAT back above 4.5 [calc:support_summary]  

## Next steps  
1. Tomas Ferreira to **confirm interim arrangement** with internal team [note:N-009]  
2. Schedule a **legal alignment call** with Varrow’s counsel to resolve data-rights clause [note:N-009]  
3. Send **formal renewal contract** (K-0045) for signature before the 90-day notice deadline (calculate from 2026-09-30) [contracts:K-0045]  
4. Update opportunity O-0005 status and **reset expected close date** to reflect new timeline [opp:O-0005]  
5. Review support ticket trends and propose **service level enhancements** in the renewal discussion [calc:support_summary]  

## Data gaps and confidence  
- **Pending contract issue**: Drafted contract K-0045 not signed, not in force [issue:4] (medium severity)  
- **Blank included units**: 3 usage rows lack included volume because no signed contract covered the month [issue:4] (low severity)  
- **High-severity issue**: No signed contract in force on the as-of date [issue:4] (high severity)  
- **Usage-contract mismatch**: All three products have usage but are not on any active contract [issue:4] (low severity)  
- **Opportunity overdue**: O-0005 expected close date passed [issue:4] (low severity)  
- Overall data confidence: **medium** (1 high issue, 3+ medium issues) [calc:data_quality]

---
## Verification
- Status: PASSED.
- Numbers checked against tool outputs: 41; first-draft violations: 2; repaired by model: True.
- Lines removed: 0.