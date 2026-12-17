# Phase 5 verdict

Written 14 December 2026. Lines applied as written in `05-CRITERIA.md` (commit 996a2c8, not edited). Source of every number: the five results files `05-params.md`, `05-ablation.md`, `05-bootstrap.md`, `05-history.md`, `05-tail-and-open-items.md`. All five modules ran; none is missing. Unless a row says otherwise, numbers are for 3 January 2005 to 11 December 2026 (5,521 sessions).

## Verdict: REDUCE, by one criterion

- The decision rule gives **reduce**: three of C2, C3, C5, C6, C7, C8 are not passes. Three is the lowest count that triggers it.
- No criterion fails outright. The stop conditions are not met. C1, C4, C9 and C10 do not trigger reduce.
- All three "not passes" (C2, C3, C5) come from a choice the criteria file left open. Each is counted as not a pass because it could not be measured as written. If the owner rules any one of them a pass by a dated note, the same rule reads **go**.
- Nothing was changed in the code. The rules still say 200% when no flag is on. The cap is the owner's decision (card Q-27).

## Criteria table

"Spec" is the section 4.8 account. "Realistic" is the Phase 4 account (5 bp, margin at fed funds + 2.5%, 15% withholding, drifting margin).

| # | Measured | Lines (pass / fail) | Standing |
| --- | --- | --- | --- |
| C1 | Share of resamples at or below zero: 3.36% to 4.55% spec, 6.86% to 9.13% realistic, over blocks 10 to 252, 40,000 resamples each | 10% or less / more than 25% | **Pass** at every block on both accounts |
| C2 | Share with drawdown shallower than SPY's: block 10: 85.0% spec, 84.0% realistic; block 21: 88.5%, 87.0%; block 63: 91.5%, 90.1% (on the line); block 126: 92.7%, 91.4%; block 252: 94.1%, 93.0% | 90% or more / under 75% | **Not measured as written** (no block length named). Between the lines at blocks 10 and 21. Not a pass |
| C3 | ±20% moves kept: 60 of 60 on both accounts. Largest lead lost by one move: 16.2% spec, 20.5% realistic. Baseline best point: 12 of 33 parameters by Sharpe with ties; by drawdown 5 of 33 strictly (4 realistic), 18 of 33 with ties | 80% kept and no move over half the lead / under 60%, or baseline best on more than half | Pass line met. Fail clause **not measured as written** (no measure of "best", no rule for ties; one reading is over half). Three whole-number thresholds cannot move 20%. Not a pass |
| C4 | Real rules beat placebos on Sharpe: lowest of 10 families 96.4% (1,000 draws); the same family over every offset 95.07%; pooled 99.1% | 95% or more / under 80% | **Pass**, by 0.07 points in the worst family |
| C5 | Real re-entry beats random dates (any day, as worded): Sharpe 99.6%, return 99.9%, drawdown 44.0% spec and 46.3% realistic | 90% or more / under 60% | **Not measured as written** (no metric named). Pass on Sharpe and return, under the fail line on drawdown. Not a pass |
| C6 | 14 February 1994 to 31 December 2004, rules as frozen: return 3.01 points a year above SPY, drawdown −23.82% against −47.52% | Shallower drawdown and no more than 1 point below / deeper, or more than 3 below | **Pass** (realistic account: +2.50, −24.84% against −47.77%) |
| C7 | RSP, QQQ, EFA with US signals: drawdown cut 60.8%, 40.1%, 38.8%; Sharpe 0.79, 0.82, 0.53 against 0.47, 0.63, 0.28 for buy and hold | 2 of 3 or more / 0 of 3 | **Pass**, 3 of 3 |
| C8 | Realistic account, one session late: 13.98% a year against 10.01% for SPY after withholding, lead +3.97; drawdown −25.45% | Lead 2 or more and shallower than −30% / lead under 1, or deeper than −35% | **Pass** |
| C9 | Realistic account, Sharpe at 100% / 130% / 200%: 0.7595 / 0.7613 / 0.7388. 200% is 0.0225 below the best. Drawdown 1.16 points deeper than at 100% | Within 0.03 and at most 5 points / more than 0.05, or more than 10 points | **Pass**, Sharpe margin 0.0075 |
| C10 | One day: a 20.47% fall leaves equity at 37.1% of the position. Five days on SPY's record (8,261 windows, 1994 to 2026), rules on schedule: worst loss 28.1% realistic, 27.1% spec. Falls that force a sale at 25%: 0 of 7 | Equity above 25% and five-day loss under 50% / a one-day fall forces a sale | **Pass** as worded (SPY's record). See the 1987 note below |

**C10 and October 1987.** SPY starts in 1993. The five sessions to 19 October 1987, replayed on the VFINX fund, cost 57.3% (realistic) and 52.6% (spec) with the price rules on dividend-adjusted NAV, the basis the backtest uses. On NAV as published the loss is 49.3% and 47.1%. If that window counts, the five-day pass line is not met. The fail line is not triggered either way, so the decision rule does not change.

## Decision rule, step by step

| Rule | Check | Result |
| --- | --- | --- |
| Stop if C1 and C4 both fail | Both pass | No |
| Stop if C6 and C7 both fail | Both pass | No |
| Reduce if C9 or C10 fails | Neither fails | No |
| Reduce if C1 or C4 is between the lines | Both pass | No |
| Reduce if three or more of C2, C3, C5, C6, C7, C8 are not passes | C2, C3, C5 are not passes: three | **Yes** |
| Go otherwise | | Not reached |

## Removal candidates

- Line: removal improves return by 0.5 points a year or more and drawdown by 2 points or more.
- **None**, on either account, of 16 pieces removed one at a time.
- Closest: the credit_turn recovery flag (+0.30 points return, +1.20 points drawdown, spec account).
- Removing the vol stress flag adds 1.37 points of return (spec) but leaves the drawdown as it is (+0.01). Not a candidate.
- The re-entry would become a removal candidate under C5's fail clause only if drawdown is the C5 metric. Removing it costs 2.22 points of return a year (spec) for a drawdown 2.18 points shallower, so the ablation line does not list it.

## Spec section 9 items

36 variants were run. None is adopted.

| Item | What was run | Candidate |
| --- | --- | --- |
| 1 Liquidity lag | Liquidity read 1 and 2 weeks later; SPY return by liquidity state at lags of 0 to 63 sessions (no clear lag) | No |
| 2 SPY against RSP | RSP/SPY as a seventh flag, and in place of the rotation flag | No |
| 3 Black-swan response | Intraday cut at 3%, 4%, 5%, 7%, two fill rules: worse on Sharpe in 7 of 8. VIX cap, tail hedge and a 2x ETF were not run | No |
| 4 Review rules | Carried into `05-CRITERIA.md`, "Live run" | Not a test |
| 5 Pivot signal | Fed funds cut as a gate leg: drawdown 22.9 points deeper. FOMC wording, dot plot and implied cuts were not run (no data) | No |
| 6 Whipsaw | 9 filters on the final target, 9 on the flags | **One: "increases wait 5 closes"** |
| 7 No 2x until the correction is over | 200% only near the 252-day high (3 levels), or after 10 quiet closes | No |

The one candidate adds 0.059 Sharpe and 1.12 drawdown points (spec), 0.083 and 2.14 (realistic). It waits 5 closes where the spec says 2 to 3, and those two fail line 1 on the spec account. It filters the final target; the flag-level form fails line 2. Its gain is all in 2018 to 2026; in 2005 to 2017 it is worse (−0.05 Sharpe, spec). With 36 variants, one can meet the lines by chance.

## Five things that most limit confidence

1. **One history, and the lead is mostly 2008 to 2009.** Without calendar 2008 and 2009 the lead over the same-volatility mix falls from 5.64 to 1.85 points a year (spec) and from 4.46 to 0.83 (realistic). Without the five largest SPY drawdown episodes it is negative (−2.70 and −3.16).
2. **The point-in-time period shows little.** Before 25 May 2011 the finance flag reads revised NFCI. From that date to 11 December 2026 the realistic account's mean daily lead over SPY is 0.25 points a year (t = 0.1), and it trails the same-exposure mix by 0.66. C1 on that period would be 23.8% (spec, between) and 36.4% (realistic, past the fail line) at block 63.
3. **The rules were chosen on this history and many variants were tested.** No t-statistic of the lead reaches 2 at the rule-of-thumb lag (largest 1.99, 2005 to 2026). Placebos show the timing of the flags matters; they do not show the thresholds are not fitted.
4. **The verdict sits on thin margins and open wording.** C9 passes by 0.0075 Sharpe, C4's worst family by 0.07 points, C2 is on the line at block 63, and three criteria turn on choices the file did not make.
5. **The out-of-sample and tail tests are weaker than they look.**
   - C6 never tests 200%: exposure could not pass 100% on 84% of the days before 2005. With the step on for the whole span (treatments B and D) the drawdown is deeper than SPY's (−48.90%, −52.09% against −47.52%).
   - In the one window before 2005 where every input exists (28 March 2003 to 31 December 2004, a rising market) the drawdown is deeper than SPY's (−14.13% against −7.53%, spec account), which taken alone meets C6's fail line. The C6 pass rests on the pre-registered whole-span row.
   - C7's three assets share the US signals and the same 2005 to 2026 period.
   - C8's delay raised the whole-period return, but one session late was worse in 2 of 4 sub-periods (2005 to 2009 and 2020 to 2026).
   - No forced sale is simulated, and a broker can raise its requirement in a crisis.

## What this means for the live allocation

- The run is a $100,000 paper account. At the 11 December 2026 close the target is 100% (four flags on, re-entry active). A cap on calm exposure changes nothing today.
- The cap matters on the first day with no flag on. The tracker would then print 200%. The verdict says not to go there: hold at most 130% or 100% on calm days.
- The overlay itself stays. No stop condition is met and no piece is a removal candidate.
- What the cap costs in the backtest (realistic account, 2005 to 2026):

| Calm exposure | Return per year | Sharpe above cash | Worst drawdown |
| --- | --- | --- | --- |
| 200% (the rule now) | 13.66% | 0.74 | −23.33% |
| 130% | 11.86% | 0.76 | −22.26% |
| 100% | 11.00% | 0.76 | −22.17% |

- The cap gives up 1.8 to 2.7 points a year for a drawdown about 1 point shallower in this history. What it buys is in the tail the history lacks: a 20.47% day costs 40.9% of the account at 200% and 26.6% at 130% (plain arithmetic, 1.3 × 20.47). The five-day 1987 replay was not run at 130%.
- The criteria do not say which cap. 130% has the best Sharpe of the three by 0.002.

## What would change the verdict

- **To go:** a dated owner note that fixes any one of: the C2 block length at 63 or more on the spec account (126 or more on the realistic account); the C5 metric as Sharpe or return; a C3 reading in which a drawdown tie is not "best". Such a note would be written after the results were seen, and should say so.
- **Further toward reduce or stop:** a ruling that the 1987 five-day window counts in C10 still does not fail C10. Stop needs C1 and C4 both failing, or C6 and C7 both failing; neither is close on 2005 to 2026.
- **Later evidence:** the live-run lines of `05-CRITERIA.md` (review after 3 re-entries or 12 months; revisit if trailing SPY by more than 5 points over 12 months with no crash; pause past a −30% drawdown).
- **Not available today:** S&P 500 daily data before 1993 with all rule inputs, a second dividend source, and NFCI vintages before 2011.

## Re-run

`python robust_params.py --markdown`, `robust_ablation.py`, `robust_bootstrap.py`, `robust_history.py`, `robust_tail.py` (same flag) each print their results file. Seeds are fixed and printed. Run times are about 135 s, 265 s, 545 s, 4 s and 590 s.

## Owner decision, 14 December 2026 (card Q-27)

This note was added after the verdict. Nothing above it was changed.

- The "reduce" verdict stays on file as written.
- The owner chose not to adopt a blanket cap. 200% stays the rule on days with no flag on (spec D5).
- 130% exists only as the judgment prompt of spec D11. When the top-risk score is 3 or more, the tracker prints the prompt. The owner may then choose 130%. It is not automatic, and the tracker's target stays 200%.
- The numbers above were measured before Amendment 2 of 14 December 2026 (baseline 15.25% a year). They have not been run again on the new default.

## Re-run on the 14 December baseline

**Three criteria change standing: C1, C4 and C9 go from pass to between the lines. None fails. The verdict stays REDUCE, and it no longer rests on one criterion.**

Written 15 December 2026. Nothing above this section was changed.

- Baseline now: the rules after Amendment 2 of 14 December 2026. The fed_easing flag reads WSHOSHO. The price rules read price closes. Sahm counts from its publication day. Spec account: 14.82% a year, worst drawdown −22.16% (`python report.py`). It was 15.25% and −22.87%.
- All five modules were run again with `--markdown`, same methods, seeds and grids. Source of every number below: the five results files as they now stand. The files measured on the old baseline are in git history (commit 04a8b14).
- The five modules were then run a second time on 15 December 2026, on the code as it stands. Each output matched its results file line for line, apart from the line that states the run time in `05-params.md` and `05-history.md`.
- The lines of `05-CRITERIA.md` are applied as written. The readings are the ones the verdict above used.
- The owner's decision on card Q-27 (no blanket cap, 200% stays the rule) is not changed by this section. It was taken on the old numbers.

### Criteria table, old and new

Period 3 January 2005 to 11 December 2026 unless a row says otherwise. "Changed" means the standing changed, not the number.

| # | Old result | New result | Old standing | New standing | Changed |
| --- | --- | --- | --- | --- | --- |
| C1 | 3.36% to 4.55% spec, 6.86% to 9.13% realistic, blocks 10 to 252 | 4.78% to 6.08% spec. Realistic: 9.06% and 9.50% at blocks 10 and 21; 10.49%, 11.21%, 11.46% at blocks 63, 126, 252 | Pass at every block, both accounts | Pass on the spec account. **Between the lines** on the realistic account at blocks 63 and longer (line 10%) | **Yes** |
| C2 | Block 10: 85.0% spec, 84.0% realistic; 21: 88.5%, 87.0%; 63: 91.5%, 90.1%; 126: 92.7%, 91.4%; 252: 94.1%, 93.0% | Block 10: 83.4%, 82.5%; 21: 87.1%, 85.9%; 63: 91.1%, 89.9% (on the line); 126: 92.7%, 91.6%; 252: 94.2%, 93.3% | Not a pass (no block length named) | Not a pass, same reason | No |
| C3 | 60 of 60 moves kept. Largest lead lost 16.2% spec, 20.5% realistic. Baseline best by Sharpe with ties 12 of 33; by drawdown 5 strictly (4 realistic), 18 with ties | 60 of 60 kept. Largest lead lost 19.0%, 24.4%. Best by Sharpe: 13 strictly, 16 of 33 with ties (16 of the 30 that move, 53%). By drawdown: 6 strictly, 24 of 33 with ties (21 realistic) | Not a pass (fail clause not measurable as written) | Not a pass, same reason. More readings are now over half | No |
| C4 | Worst family 96.4% on 1,000 draws; the same family on every offset 95.07%; pooled 99.1% | Worst family 96.2% on 1,000 draws; the same family on every offset 94.60% spec, 94.76% realistic; pooled 98.77% | Pass, by 0.07 points on the every-offset count | Pass on the random draws. **Between the lines** on the every-offset count, by 0.40 points (line 95%) | **Yes** |
| C5 | Any day: Sharpe 99.6%, return 99.9%, drawdown 44.0% spec, 46.3% realistic | Sharpe 99.7% spec, 99.8% realistic; return 100.0%; drawdown 85.2% spec, 92.4% realistic | Not a pass (no metric named; drawdown under the fail line) | Not a pass (no metric named; drawdown between the lines on the spec account). No metric is under the fail line now | No |
| C6 | +3.01 points a year over SPY, drawdown −23.82% against −47.52% | +2.91, −25.81% against −47.52% (realistic: +2.39, −26.82% against −47.77%) | Pass | Pass | No |
| C7 | Cut 60.8%, 40.1%, 38.8%; Sharpe 0.79, 0.82, 0.53 against 0.47, 0.63, 0.28 | Cut 61.4%, 42.2%, 38.0%; Sharpe 0.76, 0.81, 0.48 against 0.47, 0.63, 0.28 | Pass, 3 of 3 | Pass, 3 of 3 | No |
| C8 | 13.98% against 10.01%, lead +3.97; drawdown −25.45% | 13.68% against 10.01%, lead +3.67; drawdown −24.86% | Pass | Pass | No |
| C9 | Sharpe 0.7595 / 0.7613 / 0.7388 at 100% / 130% / 200%; 200% is 0.0225 below the best; drawdown 1.16 points deeper | 0.7520 / 0.7477 / 0.7160; 200% is 0.0360 below the best (100%); drawdown 1.31 points deeper | Pass, margin 0.0075 | **Between the lines**: outside the 0.03 pass line by 0.0060, inside the 0.05 fail line | **Yes** |
| C10 | One day: equity 37.1% of the position. Five days, 8,261 windows: 28.1% realistic, 27.1% spec. Forced sales 0 of 7 | The same: 37.1%; 28.1% and 27.1%; 0 of 7 | Pass as worded | Pass as worded | No |

- C1: the criteria name neither the account nor the block length. The verdict above read it on every block and both accounts. On that reading it is no longer a pass everywhere.
- C4: the verdict above gave its margin on the every-offset count (95.07%). That count is now 94.60%. The 1,000 random draws, which skip shifts under 60 sessions, still pass at 96.2%.
- C6 before 2005: SPY and the sector files hold price closes for the whole span, so no fallback was needed. The Sahm publication table starts with December 2004. Earlier months use the fixed 36-day lag, the documented fallback (`05-history.md`, "How to read this").
- C6 treatments B and D (200% step on for the whole span): drawdown −47.43% and −49.31% against −47.52% for SPY. It was −48.90% and −52.09%. The every-input window from 28 March 2003 still meets the fail line taken alone (−12.32% against −7.53%).
- C10 and October 1987: the price rules now read price closes, so "NAV as published" is the like-for-like basis. On it the five-session loss is 49.3% (realistic) and 47.1% (spec), under the 50% line by 0.7 points. On dividend-adjusted NAV it is 57.3% and 52.6%, as before. The replay itself did not change.

### Decision rule

| Rule | Check | Old | New |
| --- | --- | --- | --- |
| Stop if C1 and C4 both fail | Neither fails | No | No |
| Stop if C6 and C7 both fail | Both pass | No | No |
| Reduce if C9 or C10 fails | C9 is between the lines, not a fail. C10 passes | No | No |
| Reduce if C1 or C4 is between the lines | C1 is between on the realistic account at blocks 63 and longer. C4 is between on the every-offset count | No | **Yes** |
| Reduce if three or more of C2, C3, C5, C6, C7, C8 are not passes | C2, C3, C5: three | Yes | **Yes** |
| Go otherwise | | Not reached | Not reached |

- Outcome: **reduce**, now by two rules instead of one.
- The verdict above said one owner ruling on C2, C3 or C5 would turn it to go. That no longer holds. Go would now also need rulings that C1 is read on the spec account or on blocks under 63, and that C4 is read on the random draws.
- Removal candidates: none of 16, on either account. Closest is still the credit_turn recovery flag (+0.32 points return, +1.44 points drawdown, spec account).
- Section 9 items: 36 variants, one candidate, the same one ("increases wait 5 closes"). It adds 0.078 Sharpe and 0.40 drawdown points (spec), 0.102 and 2.18 (realistic). In 2005 to 2017 it is still worse (−0.06 Sharpe, spec).

### What the cap costs (realistic account, 2005 to 2026)

From `05-ablation.md` section 3.

| Calm exposure | Return per year, old | Return per year, new | Sharpe above cash, old | Sharpe above cash, new | Worst drawdown, old | Worst drawdown, new |
| --- | --- | --- | --- | --- | --- | --- |
| 200% (the rule) | 13.66% | 13.23% | 0.74 | 0.72 | −23.33% | −22.63% |
| 130% | 11.86% | 11.68% | 0.76 | 0.75 | −22.26% | −21.41% |
| 100% | 11.00% | 10.93% | 0.76 | 0.75 | −22.17% | −21.32% |

- The cap now gives up 1.55 to 2.30 points a year for a drawdown 1.2 to 1.3 points shallower.
- The best Sharpe of the three is now at 100%, by 0.004 over 130%. It was at 130%.

### Limits, old and new

From `05-bootstrap.md` sections 2, 5 and 8.

| Figure | Old | New |
| --- | --- | --- |
| Lead over the same-volatility mix, whole period, spec / realistic | 5.64 / 4.46 points a year | 5.18 / 4.03 |
| The same without calendar 2008 and 2009 | 1.85 / 0.83 | 1.62 / 0.61 |
| The same without the five largest SPY drawdown episodes | −2.70 / −3.16 | −3.14 / −3.54 |
| Since 25 May 2011, realistic account: mean daily lead over SPY, per year | 0.25 points (t = 0.1) | −0.00 points (t = −0.0) |
| Since 25 May 2011, realistic account: against the same-exposure mix | trails by 0.66 | trails by 0.98 |
| C1 on the period since 25 May 2011, block 63, spec / realistic | 23.8% (between) / 36.4% (past the fail line) | 27.4% / 41.0% (both past the fail line) |
| Largest t-statistic of the lead, 12 rows | 1.99 | 1.95 |

- Since the NFCI became point-in-time, the realistic account has matched SPY's return and no more. Its worst drawdown in that period is −22.63% against −33.78% for SPY.
- C8: one session late is still worse than on time in 2 of 4 sub-periods (2005 to 2009 and 2020 to 2026).

### Not run, not checked

- No new experiment was added. The near-high cue and the RSP / SPY cue of the section 9 items still read dividend-adjusted closes. They are test cues, not rules of section 4.
- The five-day 1987 replay was not run at 130%.
- The re-run was not recomputed by an independent checker. The first run was.

## Owner rulings, 15 December 2026 (cards Q-28, Q-29, Q-30, Q-31)

This note was added on 15 December 2026. Nothing above it was changed.

- **Q-28.** The owner accepted the recommendation: C2, C3 and C5 are not ruled for the results above. They stay "not a pass". The three wordings are to be fixed before the first review.
- **Proposed wordings** are in `05-CRITERIA-NEXT-REVIEW.md`. In short:
  - **C2:** block length 63 sessions, realistic account.
  - **C3:** "best point" means strictly best on Sharpe above cash, realistic account; a tie is not "best"; parameters that a 20% move cannot change are left out of the count.
  - **C5:** the metric is Sharpe above cash, realistic account. Return and drawdown are reported beside it.
- **They apply from the next review only.** They do not re-judge the results of 14 and 15 December 2026. The verdict above stays REDUCE as written, by the two rules of the re-run section.
- **`05-CRITERIA.md` is not edited.** The proposal is a separate file. It waits for the owner's confirmation.
- The wordings were written after the December results were seen. That is a weakness. It is the reason they do not apply backwards.
- **Q-29.** Default accepted: C10 passes as worded, and the October 1987 replay is reported beside it.
- **Q-30.** The candidate "increases wait 5 closes" is dropped. No further work.
- **Q-31.** No paid dividend source. The owner states that Alpha Vantage's free dividend data matches Twelve Data on every date checked from 1999 on, and that the dividends for 1996 to 1998 are estimated. Nothing before 1999 is cross-checked here, and the owner's statement was not verified here. Two results above start before 1999 and carry that flag: criterion C6 (1994 to 2004) and the C10 tail tests (SPY from 1993, the VFINX fund from 1980, October 1987). Their results files `05-history.md` and `05-tail-and-open-items.md` were made again on 15 December 2026 with the flag printed. No number changed.

## Re-run on the 15 December baseline (Amendment 5)

**No criterion changes standing. The verdict stays REDUCE, by the same two rules.**

Written 15 December 2026. Nothing above this section was changed.

- Baseline now: the rules after Amendment 5 of 15 December 2026 (card Q-02, "Adopt A and B"). No re-entry fires on the session where a new 20-day low cancels one. A re-entry fires only from an exposure below 100%. Spec account: 14.83% a year, worst drawdown −22.16% (`python report.py`). It was 14.82% and −22.16%. The target differs on 4 sessions (23 and 27 February and 8 July 2009, 26 June 2020).
- All five modules were run again with `--markdown` on 15 December 2026, same methods, seeds and grids. Source of every "new" number below: the five results files as they now stand. The files measured on the Amendment 2 baseline are in git history (commit d615239). "Old" below is the "new" column of the section above.
- Each module was run once. A second run to confirm the files was not made.
- The lines of `05-CRITERIA.md` are applied as written. The readings are the ones the verdict above used.
- One method note. The random re-entry placebo of C5 keeps rule A (a day whose low cancels a placebo re-entry does not fire). It does not apply rule B to the placebo days, because the placebo picks the days: the "any day" family, which is C5 as worded, puts fires on days at 100% or more. The number of fires to match is now 32, not 34.

### Criteria table, old and new

Period 3 January 2005 to 11 December 2026 unless a row says otherwise. "Changed" means the standing changed, not the number.

| # | Old result (Amendment 2) | New result (Amendment 5) | Standing | Changed |
| --- | --- | --- | --- | --- |
| C1 | 4.78% to 6.08% spec. Realistic: 9.06% and 9.50% at blocks 10 and 21; 10.49%, 11.21%, 11.46% at blocks 63, 126, 252 | 4.75% to 6.07% spec. Realistic: 9.07% and 9.50% at blocks 10 and 21; 10.51%, 11.27%, 11.56% at blocks 63, 126, 252 | Pass on the spec account. Between the lines on the realistic account at blocks 63 and longer | No |
| C2 | Block 10: 83.4% spec, 82.5% realistic; 21: 87.1%, 85.9%; 63: 91.1%, 89.9% (on the line); 126: 92.7%, 91.6%; 252: 94.2%, 93.3% | Block 10: 83.56%, 82.71%; 21: 87.29%, 86.15%; 63: 91.22%, 90.04% (on the line); 126: 92.74%, 91.63%; 252: 94.21%, 93.29% | Not a pass (no block length named) | No |
| C3 | 60 of 60 moves kept. Largest lead lost 19.0% spec, 24.4% realistic. Best by Sharpe: 13 strictly, 16 of 33 with ties (16 of the 30 that move, 53%). By drawdown: 6 strictly, 24 of 33 with ties (21 realistic) | 60 of 60 kept. Largest lead lost 19.0%, 24.4%. Best by Sharpe: 11 strictly, 14 of 33 with ties (14 of the 30 that move, 47%). By drawdown: 6 strictly, 24 of 33 with ties (21 realistic) | Not a pass (fail clause not measurable as written). Fewer readings are over half: now only the ones that judge "best" by drawdown with ties | No |
| C4 | Worst family 96.2% on 1,000 draws; the same family on every offset 94.60% spec, 94.76% realistic; pooled 98.77% | Worst family 96.3% on 1,000 draws; the same family on every offset 94.64% spec, 94.80% realistic; pooled 98.79% spec, 98.78% realistic | Pass on the random draws. Between the lines on the every-offset count, by 0.36 points (line 95%) | No |
| C5 | Any day: Sharpe 99.7% spec, 99.8% realistic; return 100.0%; drawdown 85.2% spec, 92.4% realistic | Any day: Sharpe 99.7% spec, 99.8% realistic; return 100.0%; drawdown 85.1% spec, 92.6% realistic | Not a pass (no metric named; drawdown between the lines on the spec account) | No |
| C6 | +2.91 points a year over SPY, drawdown −25.81% against −47.52% | The same. No session before 2005 changes under Amendment 5 | Pass | No |
| C7 | Cut 61.4%, 42.2%, 38.0%; Sharpe 0.76, 0.81, 0.48 against 0.47, 0.63, 0.28 | Cut 61.4%, 42.2%, 38.0%; Sharpe 0.77, 0.81, 0.49 against 0.47, 0.63, 0.28 | Pass, 3 of 3 | No |
| C8 | 13.68% against 10.01%, lead +3.67; drawdown −24.86% | 13.57% against 10.01%, lead +3.56; drawdown −25.19% | Pass | No |
| C9 | 0.7520 / 0.7477 / 0.7160 at 100% / 130% / 200%; 200% is 0.0360 below the best (100%); drawdown 1.31 points deeper | 0.7524 / 0.7480 / 0.7162; 200% is 0.0362 below the best (100%); drawdown 1.31 points deeper | Between the lines: outside the 0.03 pass line by 0.0062, inside the 0.05 fail line | No |
| C10 | One day: equity 37.1% of the position. Five days: 28.1% realistic, 27.1% spec. Forced sales 0 of 7 | The same. Sections 1 to 9 of `05-tail-and-open-items.md` differ only in the line that names the baseline | Pass as worded | No |

- The decision rule reads as in the section above: reduce, by "C1 or C4 is between the lines" and by "three or more of C2, C3, C5, C6, C7, C8 are not passes".
- Removal candidates: none of 16, on either account. Closest is still the credit_turn recovery flag (+0.31 points return, +1.44 points drawdown, spec account).
- Section 9 items: 36 variants, one candidate, the same one ("increases wait 5 closes": +0.078 Sharpe and +0.40 drawdown points on the spec account, +0.101 and +2.27 on the realistic account). The owner dropped it on 15 December 2026 (card Q-30).

### What moved most

- **One session late costs more.** A cuts to 50% for one session on the four days. Traded one session late, that cut lands a day late. C8: the lead over SPY is 3.56 points a year, down from 3.67, and the drawdown is −25.19%, from −24.86%. Both stay inside the pass lines (2 points, −30%). The pessimistic account of `honest.py` (one session late, 10 bp, margin at fed funds + 3.5%) returns 12.13% a year with a worst drawdown of −25.63%. Under the rule before Amendment 5 it was 12.24% and −25.23% (`tests/test_honest.py` pins both).
- **The step "2 recovery flags needed, lowered to 1" is much milder.** In `05-params.md`, readings C and D of C3, that one move lost 42.5% of the lead on the spec account and 53.8% on the realistic account. It now loses 23.0% and 29.8%. No single move loses more than half the lead in any reading now. Before, readings C and D did on the realistic account. This does not change C3's standing: the verdict read C3 on reading A, and the fail clause is still not measurable as written.
- **Pairs (not part of C3):** corners kept 1,736 of 1,740 on the spec account as before, 1,737 on the realistic account (was 1,736).
- **Cap table** (`05-ablation.md` section 3, realistic account): 200% 13.23% a year, Sharpe 0.72, −22.63%; 130% 11.69%, 0.75, −21.41%; 100% 10.93%, 0.75, −21.32%. Only the 130% return moves, by 0.01.

### Not run, not checked

- The table "Limits, old and new" of the section above was not restated. Its sources are sections 2, 5 and 8 of `05-bootstrap.md`, which were run again and are on file.
- The re-run was not recomputed by an independent checker, and not run a second time.
- The owner's decision on card Q-27 (no blanket cap) and the rulings of 15 December 2026 above are not changed by this section.
