# State

**Updated:** 13 December 2026
**Current phase:** none started; planning; Phase 2 decisions complete, D-02 open until Phase 3
**Branch:** `claude/fervent-wright-ohfkgj`

## Done so far

- Seed code imported (commit `194275f`).
- Five-dimension scan with independent verification; findings in `codebase/CONCERNS.md`. Nothing was run on real data.

## Decisions

| ID | Question | Status |
| --- | --- | --- |
| D-01 | When is the signal acted on? | **Decided:** checked after every close, traded when the target changes. The weekly report is a recap only. The tracker must run daily. |
| D-02 | Fed easing: total balance sheet (WALCL, as backtested) or securities held outright (WSHOSHO, as the tracker does)? | **Open.** Phase 3 runs both; recommendation is WSHOSHO. |
| D-03 | May a cancelled re-entry fire again the same day? | **Decided:** no. It may fire again only on a later day that is not itself a new 20-day low. |
| D-04 | May a re-entry fire when exposure is already 100% (only slow flags on)? | **Decided:** no. A re-entry fires only when exposure is below 100%. |
| D-05 | How is leverage held? | **Decided:** margin. Account type and broker rate still needed for Phase 4. |
| D-06 | 2× at zero flags instead of 130%? | **Not adopted.** Tested as a variant in Phase 5 (ROB-09). |

## Instruction from owner

Planning phase only: no code is to be built or run until the owner says so.

## Blockers

- No data in the repo and no API keys in this environment.
- Network hosts for FRED, ALFRED, CFTC and Cboe are not yet allowed here.

## Notes for the live position

Until Phase 2 is done, treat the tracker's output with care: it uses a different Fed-easing series and price basis from the backtest, and with a stale or missing download it can print a normal-looking signal.
