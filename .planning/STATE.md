# State

**Updated:** 13 December 2026
**Current phase:** none started; plan awaiting owner review
**Branch:** `claude/fervent-wright-ohfkgj`

## Done so far

- Seed code imported (commit `194275f`).
- Five-dimension scan with independent verification; findings in `codebase/CONCERNS.md`. Nothing was run on real data.

## Blocking decisions for the owner

| ID | Question | Why it matters | Needed by |
| --- | --- | --- | --- |
| D-01 | Do you check the signal and trade after every close, or once a week? | The backtest assumes every close. Weekly trading is a different strategy with different results. | Phase 2 |
| D-02 | Fed easing in the re-entry rule: total balance sheet (WALCL, as backtested) or QE holdings only (WSHOSHO, as the tracker does)? | They differ when emergency lending jumps, as in March 2023. | Phase 2 |
| D-03 | When a new 20-day low cancels a re-entry, may it fire again the same day? | Today it can, which makes the cancel do nothing on those days. | Phase 2 |
| D-04 | May a re-entry fire when exposure is already 100% (only slow flags on)? | Today it can, and it then blocks cuts for 40 days. | Phase 2 |
| D-05 | How is 130% held, and in what account type? | Decides what Phase 4 models: margin rate, 2× ETF, withholding, FX. | Phase 4 |

## Blockers

- No data in the repo and no API keys in this environment.
- Network hosts for FRED, ALFRED, CFTC and Cboe are not yet allowed here.

## Notes for the live position

Until Phase 2 is done, treat the tracker's output with care: it uses a different Fed-easing series and price basis from the backtest, and with a stale or missing download it can print a normal-looking signal.
