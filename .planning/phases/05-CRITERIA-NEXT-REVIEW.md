# Phase 5 criteria: proposed wordings for the next review (card Q-28)

Written on 15 December 2026. Status: **proposal**. It is not in force until the owner confirms it.

## What this file is

- `05-CRITERIA.md` was written before any Phase 5 test ran. It is not edited, here or anywhere.
- Three of its lines could not be measured as written: C2, C3 and C5. Each left one choice open.
- On 15 December 2026 the owner ruled (card Q-28): no ruling on the December results, and fix the three wordings before the first review.
- This file proposes the three fixed wordings.

## What it does not do

- It does not re-judge the results of 14 and 15 December 2026. Those stay as written in `05-VERDICT.md`: REDUCE.
- It does not change any pass line or fail line. The percentages are the ones of `05-CRITERIA.md`.
- It does not change C1, C4, C6, C7, C8, C9 or C10, or the decision rule.
- It applies from the next review on. By `05-CRITERIA.md` that review comes after 3 re-entries or 12 months of the live run, whichever comes first.

## One weakness, stated plainly

These wordings were written after the December results were seen. A choice made after the results is weaker than one made before. That is why they do not apply backwards.

## The three wordings

Lines marked "unchanged" are copied from `05-CRITERIA.md`.

### C2: which block length, which account

- **Test (unchanged):** block bootstrap of worst drawdown against SPY.
- **Fixed now:** the block length is 63 sessions. The account is the realistic account. The bootstrap is the stationary block bootstrap of `robust_bootstrap.py`, with its number of resamples and its seed as that file prints them.
- **Pass (unchanged):** the strategy's drawdown is shallower in 90% or more of resamples.
- **Fail (unchanged):** under 75%.
- **Reported beside it, not deciding:** blocks of 10, 21, 126 and 252 sessions, and the spec account.
- **Why 63:** it is one quarter. It is the middle of the five lengths that were run. Stress in this history lasts weeks to months, and shorter blocks cut those stretches apart.
- **Why the realistic account:** it is the account closest to real money. It is also the stricter of the two.

### C3: what "best point" means, which metric, which account

- **Test (unchanged):** parameter surface. Every threshold and window is moved by 20% down and 20% up, one at a time. The module is `robust_params.py`.
- **Pass (unchanged):** 80% or more of moves keep the return above the same-volatility benchmark and the drawdown shallower than −30%; no single move loses more than half the lead.
- **Fail (unchanged):** under 60%, or the baseline is the best point of its neighbourhood on more than half the parameters.
- **Fixed now:**
  - **Account:** the realistic account, for every part of C3.
  - **Metric for "best point":** Sharpe above cash.
  - **"Best point" of a parameter:** the baseline's Sharpe above cash is strictly higher than at the move down and strictly higher than at the move up. A tie with either neighbour is not "best".
  - **Which parameters count:** a parameter counts when at least one of its two moves changes the target on at least one day. A parameter that a 20% move cannot change is left out of both counts: the share of moves kept and the "more than half". The whole-number thresholds are of this kind.
  - **"More than half":** more than half of the parameters that count.
- **Reported beside it, not deciding:** the same counts by worst drawdown, the spec account, the counts with ties, and each whole-number threshold moved by one whole step.
- **Why Sharpe above cash:** C4 and C9 in `05-CRITERIA.md` already use it. One metric across the criteria is simpler to check.
- **Why strict:** "the best point" names one point. A tie means the surface is flat there, and a flat surface is not a sign of tuning.

### C5: which metric, which account

- **Test (unchanged):** placebo, random re-entry dates at the same frequency. The dates are drawn from any day, as worded.
- **Fixed now:** the metric is Sharpe above cash. The account is the realistic account. The placebo is the one of `robust_ablation.py` (re-entry on random days, any measured day, same number of fires), with the number of draws and the seed that file prints.
- **Pass (unchanged):** the real re-entry beats 90% or more.
- **Fail (unchanged):** under 60%. The re-entry then becomes a removal candidate, not a stop.
- **Reported beside it, not deciding:** the same share by return and by worst drawdown, and the spec account.
- **Why Sharpe above cash:** C4, the other placebo test, names it. The two placebo tests then read on the same metric.

## Not covered here

- C1 and C4 have a gap of the same kind: the re-run section of `05-VERDICT.md` says C1 names neither the account nor the block length, and that C4 can be read on the random draws or on every offset. They are not part of card Q-28 and are not worded here. They should be fixed before the next review as well, by the owner.
- Results that start before 1999 carry the dividend flag of card Q-31. That touches C6 and C10, not C2, C3 or C5.

## To put this in force

The owner confirms or changes the wordings above, with a date, before the first review. Until then this file is a proposal and `05-CRITERIA.md` alone decides.
