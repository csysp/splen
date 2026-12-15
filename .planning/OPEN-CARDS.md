# Open cards

As of 15 December 2026. This is a short list of the cards that are still open. The full text, evidence and commands for each card are in `OPEN-QUESTIONS.md`, which stays the source. Until a card is answered, its default applies.

Current baseline (Amendment 2): 14.82% a year, worst drawdown −22.16% (`python report.py`).

## 1. Needs the owner: can change results or the live position

| Card | Question | Default in force | Recommendation |
| --- | --- | --- | --- |
| Q-02 | Re-entry: apply the owner's two decisions of 13 December (no re-entry on the day a new low cancels one; fire only from a cut position)? | Spec pseudo-code, as coded. The two decisions are parked | Decide. A cancel and a fire now fall on the same day 5 times in history (four in 2009, one in June 2020). The cost of blocking them is not measured on the current baseline |
| Q-03 | Who acts on the signal each day? | Daily run assumed; it is built in Phase 6 | None needed if Phase 6 goes ahead |
| Q-04 | Broker margin rate and commissions, CAD or USD, capital-gains tax | USD margin model only | Give the broker's actual rates |
| Q-05 | Where does the track record start? | $100,000 from 1 June 2026; rows before 13 December labelled replay | Clean test starts 14 December 2026 |
| Q-06 | May a new re-entry fire while the volatility exit is on? | Yes, as coded. This is the current position | Confirm |
| Q-07 | Is the spec frozen? | Frozen as version 1.0; hand overrides are logged | Confirm |
| Q-24 | What counts as "QE"? | WSHOSHO, all security types summed, measured when settled | State which grey areas matter; any other definition is a new rule |
| Q-28 | Three criteria wordings (C2, C3, C5) that decide go against reduce | No ruling; all three stay "not a pass" | Leave unruled; fix the wordings before the next review |
| Q-29 | Does the October 1987 five-day window count in C10? | C10 passes as worded; the 1987 replay is reported beside it | Keep as is |
| Q-30 | Section 9 candidate: "increases wait 5 closes" | Not adopted | Drop it |
| Q-31 | Pay for a second dividend source? (includes Q-26) | Keep the Twelve Data files; nothing corrected | Get one independent SPY total-return series and re-run once |
| Q-38 | Is 3 still the right top-risk threshold with 8 signals? | 3 of 8 | Confirm, or count the prompt on the 7 signals of the study |
| Q-39 | Stale-data limits that are not zero: reverse repo (1 missing day) and the NFCI wait (5 or 6 days) | Reverse repo 1; NFCI 5 days | Decide the NFCI wait. With 5 days the tracker gives no signal on the Wednesday before a Thursday release (8 of the last 320 closes) |

## 2. From the `seedv3` files

| Card | Question | Default in force |
| --- | --- | --- |
| Q-32 | `macro5.py` still applies the revenue caps that D16 rejects | Spec wins; file kept as delivered, not wired in |
| Q-33 | Is the five-level gauge part of the spec? | Context only, not shown by the tracker |
| Q-35 | Should the tracker print the Alpha Vantage top-20 revenue cross-check? | No. FactSet is the only revenue input |
| Q-37 | Spec sections 6 and 7 predate Amendments 1 and 2 | Body left as written; the amendments carry the restated numbers |

## 3. Wording gaps: small effect, default chosen

| Card | Grey area | Default in force |
| --- | --- | --- |
| Q-10 | Missing reverse-repo values: zero or carried forward? | Carried forward, as coded |
| Q-11 | Window calendar for the VIX median and credit average | As coded |
| Q-14 | Zero-flag day during an override with the exit on | Floor is 100%, as coded |
| Q-16 | 130% rows of the spec's results table differ slightly from the code | Note only |
| Q-18 | One-day dip in backtest core liquidity on 10 December 2026 | No effect; still to investigate |

## 4. Open until Phase 6 is built

| Card | What is missing |
| --- | --- |
| Q-20 | No ledger of the daily signal, target and fill |
| Q-21 | Cboe history is not downloaded into `data/`; `paper.py` and `toprisk.py` have not run end to end |
| Q-22 | The Saturday task's prompt is not in the repository. The task also needs the new fetch step, or it gets "no signal" |
| Q-23 | Section 9 items not run for lack of data: a VIX-based leverage cap, a tail hedge, a 2× ETF, FOMC wording, the dot plot, market-implied cuts |

## 5. Decided, being applied

| Card | Decision | Status |
| --- | --- | --- |
| Q-34 | Revenue signal compares with the report 12 weeks back (owner, 14 December) | Built 15 December: the signal, the tracker and `toprisk.py` use 84 to 98 days; spec Amendment 3 |

## Closed

Q-01, Q-08, Q-09, Q-12, Q-13, Q-15, Q-17, Q-19, Q-25, Q-27, Q-36. See the tables at the end of `OPEN-QUESTIONS.md`.
