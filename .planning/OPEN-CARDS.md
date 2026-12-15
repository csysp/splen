# Open cards

As of 15 December 2026, after the owner's rulings of that day. This is a short list of the cards that are still open. The full text, evidence and commands for each card are in `OPEN-QUESTIONS.md`, which stays the source. Until a card is answered, its default applies.

Current baseline (Amendment 2): 14.82% a year, worst drawdown −22.16% (`python report.py`, run 15 December 2026).

## 1. Waiting for numbers, then the owner decides

| Card | Question | Default in force | What is needed |
| --- | --- | --- | --- |
| Q-02 | Re-entry: apply the owner's two decisions of 13 December? A: no re-entry on the day a new 20-day low cancels one. B: a re-entry fires only from a cut position (exposure below 100%) | Spec pseudo-code, as coded. The two decisions are parked. No default changes | A backtest of A and B against the baseline: change in return per year, worst drop and number of re-entries, and the five days where a cancel and a fire coincide. The owner decides after seeing it |

## 2. Waiting for the owner's figures

| Card | Question | Default in force | What is known |
| --- | --- | --- | --- |
| Q-04 | Broker margin rate, commissions, CAD or USD | USD margin model only | Owner, 15 December 2026: a taxable corporate account, not an RRSP. Margin is allowed. Gains are taxed inside the corporation. Rates, commissions and currency follow later |

## 3. Open until Phase 6 is built

| Card | What is missing |
| --- | --- |
| Q-03 | Nothing runs daily. The owner acts on the signal each day; the daily run is Phase 6 work |
| Q-20 | No ledger of the daily signal, target and fill. Hand overrides are to be logged there (Q-07) |
| Q-21 | Cboe history is not downloaded into `data/`; `paper.py` and `toprisk.py` have not run end to end |
| Q-22 | The Saturday task's instructions are to live in the repository as `SATURDAY_TASK_PROMPT.md` (owner, 15 December 2026). The file does not exist yet. It must name the fetch step, the new `top_risk` fields and the `nfci_carried_forward` field |
| Q-23 | Section 9 items not run for lack of data: a VIX-based leverage cap, a tail hedge, a 2× ETF, FOMC wording, the dot plot, market-implied cuts |

## Closed

- Answered on 13 December 2026: Q-25. Fixed or resolved before 14 December 2026: Q-12, Q-15, Q-17.
- Answered on 14 December 2026: Q-01, Q-08, Q-09, Q-13, Q-19, Q-27, Q-34, Q-36.
- Answered on 15 December 2026: Q-05, Q-06, Q-07, Q-10, Q-11, Q-14, Q-16, Q-18, Q-24, Q-28, Q-29, Q-30, Q-31 (with Q-26), Q-32, Q-33, Q-35, Q-37, Q-38, Q-39.
- See the tables at the end of `OPEN-QUESTIONS.md`.

## Left with the owner by the answered cards

These are not open cards. They are things an answered card still asks of the owner.

- Q-28: confirm or change the proposed wordings for C2, C3 and C5 in `phases/05-CRITERIA-NEXT-REVIEW.md` before the first review.
- Q-38: `revenue_raised` joins the threshold only after the 2005 to 2026 event study. Its history starts in September 2018, so that study cannot be run on the data on file.
- Q-31: card Q-26 found two SPY dividends missing after 1999 (December 2005, September 2012). The owner's statement covers the dates that were checked.
