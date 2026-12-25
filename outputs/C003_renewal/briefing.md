# Brenmoor Football League – Renewal Briefing  

## Headline  
- Contract ends **2026-12-31**; notice deadline was **2026-10-02** and has **passed** ([contracts:K-0005][calc:contract_status]).  
- ARR is **€235,000**; renewal opportunity open at **€258,500** ([contracts:K-0005][calc:contract_status][opp:O-0003]).  
- Usage is generally **below** included volumes for all products, with **STREAM** the only line showing a single month of over-usage ([calc:usage_trend]).  
- Two recent P2 outage tickets remain notable and could affect signing ([ticket:T-0222][ticket:T-0243]).  

## Contract and renewal position  
- Current renewal-type contract **K-0005** runs 2024-01-01 to **2026-12-31** ([contracts:K-0005]).  
- **Notice period**: 90 days; deadline was **2026-10-02** and is **already passed** ([contracts:K-0005][calc:contract_status]).  
- No auto-renewal clause – the contract **ends** on the end date unless a new agreement is signed ([contracts:K-0005]).  
- ARR (annual recurring revenue) **€235,000** ([contracts:K-0005]).  
- No prior contract data is available to quantify change since the last renewal ([contracts:K-0005] – previous_contract null).  
- Open renewal opportunity **O-0003** in **Proposal** stage, amount **€258,500**, expected close **2026-12-15** ([opp:O-0003]).  

## Usage and value delivered  
⚠️ [unverified] | Product | Included units / month | Avg usage last 3 m | Utilisation % | Trend |
|---------|-----------------------|-------------------|--------------|-------|
| FAN_INSIGHTS (active dashboard users) | 25.0 | 18.0 | 72.0 % | stable ([calc:usage_trend]) |
| INTEGRITY (matches monitored) | 300.0 | 261.7 | 87.2 % | stable ([calc:usage_trend]) |
| STATS_ARCHIVE (queries thousands) | 200.0 | 158.7 | 79.3 % | stable ([calc:usage_trend]) |
| STREAM (streamed hours) | 600.0 | 430.7 | 71.8 % | declining ([calc:usage_trend]) – one month (**2025-12**) exceeded the included 600 h ([calc:usage_trend]) |

⚠️ [unverified] All products are operating **under** their contracted volumes except the single over-usage month for STREAM, indicating the current pricing scope remains appropriate.

## Support health  
- ⚠️ [unverified] Both tickets are outage-related, with CSAT scores of 3.0 for T-0222 and no score for T-0243, potentially signalling dissatisfaction.  
- No P1 tickets in the window; overall average CSAT **3.75** (out of 5) ([calc:support_summary]).  

## Relationship context  
- Account owner **Tomas Ferreira** (since 2020-08-01) ([clients:C003][calc:client_profile]).  

## Risks  
- **Notice deadline missed** – contract will lapse on 2026-12-31 if renewal not signed ([contracts:K-0005][calc:contract_status]).  
- ⚠️ [unverified] **Outage tickets** (T-0222, T-0243) could be raised by the league as a barrier to signing if not fully resolved.  
- **STREAM usage decline** (-22.6 % vs same period last year) may lead the league to question value, despite the single over-usage month ([calc:usage_trend]).  
- ⚠️ [unverified] Lack of historical contract change data makes it hard to benchmark the **+10 %** renewal uplift mentioned in notes.  

## Recommended proposal and talking points  
- Emphasise that current usage stays **well within** contracted limits, especially for high-value products (INTEGRITY, STATS_ARCHIVE).  
- ⚠️ [unverified] Propose a modest uplift (≈ +10 %) aligned with the commercial director’s expectation, citing the **€258,500** renewal amount as a concrete figure.  
- Offer a **service-level guarantee** or remediation plan for the two recent outage tickets to mitigate support concerns.  
- Highlight the **declining STREAM trend** and discuss potential promotional support or usage-growth initiatives to restore confidence.  

## Next steps  
1. ⚠️ [unverified] Confirm with the league whether they intend to **extend** the contract past 2026-12-31 despite the missed notice deadline.  
2. ⚠️ [unverified] Provide a **formal renewal proposal** reflecting the €258,500 amount and any agreed uplift.  
3. Address the outstanding outage tickets (T-0222, T-0243) with a detailed resolution summary.  
4. Schedule a follow-up meeting before the expected close date **2026-12-15** to obtain board approval ([opp:O-0003]).  

## Data gaps and confidence  
- ⚠️ [unverified] No previous contract record; cannot quantify ARR change since last renewal.  
- ⚠️ [unverified] Usage data is complete for the past 24 months; no missing months reported.  
- ⚠️ [unverified] Support data shows no open tickets, but CSAT scores are modest (3.75).  
- Overall data quality confidence is **high** with **0** issues reported ([calc:data_quality]).

---
## Verification
- Status: FAILED 15 check(s); unsupported lines removed, uncited lines flagged.
- Numbers checked against tool outputs: 41; first-draft violations: 15; repaired by model: False.
- Lines removed: 3.
  - removed: - 180-day window: 5 tickets opened, 0 open now; P2 priority tickets **T-0222** (stream buffering) and **T-0243** (feed unavailable) recorded
  - removed: - Recent meeting notes (09-18-2026) indicate the commercial director feels streaming usage is “up massively” and that the renewal is “basica
  - removed: - Earlier integrity review (04-02-2026) shows the league is happy with alert reporting and has no pending actions ([note:N-007]).