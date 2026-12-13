# Phase 5 criteria: go / reduce / stop (ROB-08)

Written and committed on 13 December 2026, before any Phase 5 test was run. These lines are not to be edited after results are read; a change needs a dated note saying why.

**Baseline under test:** spec section 4 rules with the finance flag built from point-in-time NFCI (owner's decision, 13 December 2026), 2005-01-03 to the latest data. "Realistic account" is the Phase 4 definition: 5 bp cost, margin at fed funds + 2.5% on calendar days, cash at fed funds − 0.15%, 15% dividend withholding, drifting margin.

**Possible verdicts**
- **Go:** keep the rules as they are, 200% when no flag is on.
- **Reduce:** keep the overlay but cap calm exposure at 130% or 100%.
- **Stop:** the overlay is not supported by the evidence; hold SPY or pause until redesigned.

## Tests and pass lines

| # | Test | Pass | Fail |
| --- | --- | --- | --- |
| C1 | Block bootstrap (ROB-03) of annual return minus the constant-mix benchmark at the same volatility | Share of resamples at or below zero is 10% or less | More than 25% |
| C2 | Block bootstrap of worst drawdown against SPY | Strategy's drawdown is shallower in 90% or more of resamples | Under 75% |
| C3 | Parameter surface (ROB-01, ROB-09): every threshold and window moved ±20%, one at a time | 80% or more of moves keep the return above the same-volatility benchmark and the drawdown shallower than −30%; no single move loses more than half the lead | Under 60%, or the baseline is the best point of its neighbourhood on more than half the parameters |
| C4 | Placebo (ROB-04): shuffled and time-shifted flags | Real rules beat 95% or more of placebos on Sharpe above cash | Under 80% |
| C5 | Placebo: random re-entry dates at the same frequency | Real re-entry beats 90% or more | Under 60% (re-entry then becomes a removal candidate, not a stop) |
| C6 | Before 2005, rules frozen (ROB-05) | Drawdown shallower than SPY's and return no more than 1 point a year below SPY | Deeper drawdown than SPY, or more than 3 points a year below |
| C7 | Other assets, rules frozen (ROB-07): RSP, QQQ, one non-US index | On 2 of 3 or more: drawdown cut by a third or more and Sharpe above cash at least equal to buy and hold | On 0 of 3 |
| C8 | Realistic account, one session late (ROB-06) | Beats SPY under the same tax by 2 points a year or more; drawdown shallower than −30% | Lead under 1 point, or drawdown deeper than −35% |
| C9 | The 200% step (ROB-02, ROB-09): 200% against 100% and 130% when calm, realistic account | Sharpe above cash at 200% is within 0.03 of the best of the three, and its drawdown is no more than 5 points deeper than at 100% | Sharpe lower by more than 0.05, or drawdown deeper by more than 10 points |
| C10 | Tail at 200% (ROB-10): worst one-day and five-day SPY falls on record (including an October 1987 size day) from a zero-flag state | One-day loss leaves equity above a 25% maintenance requirement; five-day loss, with the rules acting on schedule, costs under 50% of the account | A one-day fall on record forces a sale |

## Decision rule

- **Stop** if C1 and C4 both fail, or if C6 and C7 both fail.
- **Reduce** if C9 or C10 fails, or if C1 or C4 lands between pass and fail, or if three or more of C2, C3, C5, C6, C7, C8 are not passes.
- **Go** otherwise.

A component whose removal improves both return (by 0.5 points a year or more) and drawdown (by 2 points or more) is listed as a removal candidate. It is not removed in this phase.

## Spec section 9 items (ROB-11)

Each is tested on full history and reported. None is adopted in this phase. An item becomes a candidate for a later, separately approved change only if it improves both Sharpe above cash and drawdown on the full period, still does so with its own parameter moved ±20%, and beats 90% of placebo versions.

## Reading the results

- Every variant that is run is reported, including the ones that look bad.
- Many variants are tested, so a single good cell is not evidence. Only the lines above decide.

## Live run (from spec section 9 item 4)

- Review after 3 re-entries or 12 months, whichever comes first.
- Revisit the rules if the live account trails SPY by more than 5 points over 12 months with no crash.
- Pause and review if the live drawdown passes −30%.
