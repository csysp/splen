# Open cards

As of 17 December 2026, after the owner's ruling of that day on card Q-39 ("Count from value week", spec Amendment 6). This is a short list of the cards that are still open. The full text, evidence and commands for each card are in `OPEN-QUESTIONS.md`, which stays the source. Until a card is answered, its default applies.

Current baseline (Amendment 5): 14.83% a year, worst drawdown −22.16% (`python report.py`, run 15 December 2026). Before Amendment 5 it was 14.82% and −22.16% (`python report.py --before-amendment-5`).

## 1. The numbers are in, the owner decides

No card. Q-02 was closed on 15 December 2026: after seeing the numbers the owner ruled "Adopt A and B". Both re-entry decisions are now the rule (spec Amendment 5). See "Closed" below.

## 2. Waiting for the owner's figures

| Card | Question | Default in force | What is known |
| --- | --- | --- | --- |
| Q-04 | Broker margin rate, commissions, CAD or USD | USD margin model only | Owner, 15 December 2026: a taxable corporate account, not an RRSP. Margin is allowed. Gains are taxed inside the corporation. Rates, commissions and currency follow later |

## 3. Built, waiting for the owner to switch it on

Phase 6 is built (15 to 17 December 2026). Nothing runs on a schedule. No scheduled task was created, changed or fired from the repository. The ledger holds one live record, the close of 14 December 2026. The closes of 15 and 16 December were not run. 15 December is lost for good. 16 December could be recorded only by a live run on 17 December (UTC); if none was made that day, it is lost too.

| Card | What is built | What waits for the owner |
| --- | --- | --- |
| Q-03 | The daily entry point `python daily_run.py`, the Saturday recap `python weekly_recap.py`, the alerts, and the instructions for the daily session in `DAILY_TASK_PROMPT.md` | Create the daily scheduled task from `DAILY_TASK_PROMPT.md` and choose its time. Until then nothing runs daily. A session that is missed stays a gap in the ledger for good |
| Q-22 | `SATURDAY_TASK_PROMPT.md`. It names the fetch step (inside `daily_run.py`), the `top_risk` fields, the `nfci_carried_forward` field and the "not evaluated" reading of the score. Both prompts were dry-run on 17 December 2026 in a scratch clone of the repository, without the push (`docs/LIVE-OPERATIONS.md`, section "Dry run of the two task prompts") | Switch the Saturday task in the owner's account to this file. That task is reported to carry its own copy of the tracker's logic. A copy skips the stale-data protocol |

## 4. Open, nothing to build now

| Card | What is open |
| --- | --- |
| Q-23 | Six section 9 items were never tested, for lack of data: a VIX-based leverage cap, a tail hedge, a 2× ETF, FOMC wording, the dot plot, market-implied cuts. `OPEN-QUESTIONS.md` (card Q-23) now lists what data each would need. No new test was run |

## Closed

- Answered on 13 December 2026: Q-25. Fixed or resolved before 14 December 2026: Q-12, Q-15, Q-17.
- Answered on 14 December 2026: Q-01, Q-08, Q-09, Q-13, Q-19, Q-27, Q-34, Q-36.
- Answered on 15 December 2026: Q-05, Q-06, Q-07, Q-10, Q-11, Q-14, Q-16, Q-18, Q-24, Q-28, Q-29, Q-30, Q-31 (with Q-26), Q-32, Q-33, Q-35, Q-37, Q-38, Q-39.
- Answered later on 15 December 2026: Q-02, "Adopt A and B". A: no re-entry on the session where a new 20-day low cancels one. B: a re-entry only from an exposure below 100%. Built as spec Amendment 5 and the default of `strategy.py`. Effect: 14.82% to 14.83% a year, worst drawdown −22.16% unchanged, re-entry fires 34 to 32, cancels 20 to 18, cancel and fire on the same day 5 to 0, target differs on 4 sessions (`python report.py` and `python report.py --before-amendment-5`). The target at the 11 December 2026 close is unchanged at 100%. The measurement is `phases/Q-02-REENTRY-DECISIONS.md`. Owner ruling of 17 December 2026 on the placebo test (`robust_ablation.py`, random re-entry dates): "Keep B off there". The placebo draws keep A and switch B off, because a random date is not tied to a cut position. This was already how it was built; no code changed.
- Built on 15 December 2026 (Phase 6, first part): Q-20. The ledger is `live/ledger.jsonl`, written only by `ledger.py`. `daily_run.py` adds one record per run. Fills and hand overrides are entered with `python ledger.py fill` and `python ledger.py override`; an override needs a reason. `python ledger.py verify` checks the file. The first live record is the close of 14 December 2026: target 100%, order "none" (`python daily_run.py`, run on 15 December 2026 at 19:16 UTC). How to use it: `docs/LIVE-OPERATIONS.md`.
- Done on 15 December 2026: Q-21. `python fetch_data.py --tickers --fred --cboe --cftc` filled `data/sent/` (1,807 daily Cboe files, 7 October 2019 to 14 December 2026, and the two history files from 1 November 2006) and `data/cot/tff_sp.json` (1,070 reports to 8 December 2026). `python toprisk.py` and `python paper.py` then ran to the end with exit status 0 and no code change. `paper.py` gives $99,437 on 11 December 2026, as before. `data/` is not in git, so a new checkout must run the download again.
- Built on 15 to 17 December 2026 (Phase 6, second part): the Saturday recap (`weekly_recap.py`), the monthly drift report (`drift_report.py`; first report `.planning/live/DRIFT-2026-12.md`, made on 17 December 2026), the live return on a second account with margin interest on calendar days, and the two task prompts. Requirements LIVE-02, LIVE-04 to LIVE-07 and CTX-03 are built; LIVE-04 is not operating until the tasks exist (`REQUIREMENTS.md`).
- Answered on 17 December 2026: the open point of Q-39. "Count from value week": the 12 days of the NFCI carry are counted from the Friday of the week the value describes, as the code already did. Spec Amendment 6. No code change.
- See the tables at the end of `OPEN-QUESTIONS.md`.

## Left with the owner by the answered cards

These are not open cards. They are things an answered card still asks of the owner.

- Q-28: confirm or change the proposed wordings for C2, C3 and C5 in `phases/05-CRITERIA-NEXT-REVIEW.md` before the first review. The ruling says the wordings are to be fixed. The file is a proposal written here, not the owner's text.
- Q-07: does the choice of 130% after a D11 prompt count as a hand override that is logged? The ruling says only that hand overrides are logged. Built meanwhile: the ledger takes it as an override (`python ledger.py override`), and `docs/LIVE-OPERATIONS.md` says to enter it that way.
- Q-20: which dollar figure starts the live return? Built: $97,588, the tracker's paper value at the 14 December close, which leaves out dividends. With dividends the same paper run stands at $98,329. The percentages do not depend on it.
- Phase 6, 17 December 2026: the closes of 15 and 16 December were not run, so nobody was told their orders. The backtest run again on data downloaded on 17 December gives a target of 0% on 15 December (the re-entry of 30 November was cancelled by a new 20-day low) and 50% on 16 December. The dry run of `DAILY_TASK_PROMPT.md` in a scratch clone gave the same for the close of 16 December: hold 0%, target 50%, order "buy from 0% to 50%". That record is not in the repository's ledger (`.planning/live/DRIFT-2026-12.md`, `docs/LIVE-OPERATIONS.md`). What to hold now is the owner's call.
- Phase 6: the daily task needs a start time. The run reports on the last session before the run date, so it must start after midnight UTC and before the next close. Whether every FRED value is out soon after midnight UTC has not been tried (`DAILY_TASK_PROMPT.md`, notes for the owner).
- Phase 6: spec section 7 still describes the old Saturday flow (fetch 320 bars, run `weekly_watch.py prices`, read FactSet by hand). The body is frozen. A new amendment that points section 7 at the two prompts has not been written; it needs the owner's word.
- Phase 6: on a no-signal day, does "hold" also stop an order from the day before that is not carried out yet? `docs/LIVE-OPERATIONS.md` says yes, unless the owner enters an override. That reading was made here, not by the owner.
- Q-34: the owner's wording of the look-back does not have two details of Amendment 3 (days counted between week Fridays; a report that leaves out the year is passed over). Read without them, 7 of the 277 known readings would be unknown and no `revenue_raised` would change. The code was left as Amendment 3 says. Confirm or change.
- Q-38: a top-risk signal that could not be evaluated counts as off. Without the Cboe file the 7-signal score is then a lower bound and a prompt can be missed. In the 320-session replay 11 days that prompted on 3 of 8 no longer prompt; each reads "2/7 (3/8)" with `complacent` not evaluated (27 January to 9 February and 21 to 24 September 2026). The target and the order are the same on all of them. Phase 6 (Q-21, Cboe history) closes the gap.
- Q-38: `revenue_raised` joins the threshold only after the 2005 to 2026 event study. Its history starts in September 2018, so that study cannot be run on the data on file.
- Q-31: card Q-26 found two SPY dividends missing after 1999 (December 2005, September 2012). The owner's statement covers the dates that were checked.
