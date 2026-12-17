# Open questions and grey areas

Updated 17 December 2026. The master spec (`TRADING_ENGINE_MASTER_SPEC.md`) is followed wherever it gives an answer. Each card below is a point where the spec is silent, contradicts itself, contradicts the code, or contradicts something the owner said on 13 December. Until a card is answered, the **default** listed on it applies.

Measured figures come from the repo code on data downloaded 13 December 2026 (2005 to 11 Dec 2026). Unless a card says otherwise, they were measured before Amendment 1, on the baseline of that time (revised NFCI): 15.83%/yr, worst drawdown −20.68%.

**Amendment 1 (13 December 2026, card Q-25):** the baseline now reads the NFCI as published at the time. Same period: 15.25%/yr, worst drawdown −22.87%. The "effect" figures on the other cards have not been measured again on the new baseline.

**Amendment 2 and the owner's decisions of 14 December 2026.** The owner answered seven cards: "Q-36 gold is superflous for this engine remove it. Q-08 lets go with as coded. Q-09 migrate to tracker. Q-13 follow Sahm publication dates. Q-19 setup strict stale data protocols. Q-01 use WSHOSHO for everything". Q-27 was confirmed the same day: no blanket cap. The baseline is now 14.82%/yr, worst drawdown −22.16%, 34 re-entry fires (`python report.py`, run 15 December 2026; rule before Amendment 5; now `python report.py --before-amendment-5`, which printed the same three figures on 17 December 2026). Each of the seven cards below is marked ANSWERED and says what was built. Figures on the other cards were measured on an older baseline and have not been measured again, unless the card says so.

**Owner rulings of 15 December 2026.** The owner ruled on 22 cards. They were relayed from the owner's planning agent, and the owner then said "Build from the note". Each card below is marked with its ruling. The table "Answered by the owner on 15 December 2026" at the end lists them. Spec Amendment 4 records the ones that touch a rule. Still open: Q-04 (broker rates, commissions, currency) and the Phase 6 cards Q-03, Q-20, Q-21, Q-22 and Q-23. The short list is `OPEN-CARDS.md`. Those rulings did not move the baseline: 14.82%/yr and −22.16% (`python report.py`, 15 December 2026; rule before Amendment 5; now `python report.py --before-amendment-5`).

**17 December 2026.** The owner ruled "Count from value week" on the open point of Q-39 (spec Amendment 6, no code change). Phase 6 is built and not operating: Q-03 and Q-22 wait for the owner to create or switch the scheduled tasks.

**Phase 6, 15 December 2026.** Q-20 and Q-21 are closed. Q-03 and Q-22 are built in the repository and wait for the owner: no scheduled task was created or changed. Q-23 now lists the section 9 items that were never tested and the data each would need. Each card below has the details.

**Amendment 5, later on 15 December 2026 (card Q-02).** After seeing the Q-02 numbers the owner ruled "Adopt A and B". Both re-entry decisions are now the rule. The baseline is now 14.83%/yr, worst drawdown −22.16%, 32 re-entry fires (`python report.py`, run 15 December 2026). The rule before it prints with `python report.py --before-amendment-5`. Figures on the other cards were measured on an older baseline and have not been measured again, unless the card says so.

## A. Needs the owner: changes results or the live position

### Q-01 Fed easing: which balance-sheet series? ANSWERED 14 December 2026: WSHOSHO for everything
- **Owner's decision (14 Dec 2026):** "Q-01 use WSHOSHO for everything". Recorded in Amendment 2 of the spec.
- **Built:** `strategy.Params.fed_easing_series` is `"WSHOSHO"` by default. `ref.py`, `report.py`, `honest.py`, `paper.py`, `toprisk.py` and the tracker follow it. WALCL stays only as a named comparison: `Params(fed_easing_series="WALCL")`, `report.py --walcl`, the variant rows of `honest.py`, and `--before-amendment-2`.
- **Measured effect, WSHOSHO alone on the Amendment 1 baseline, 3 Jan 2005 to 11 Dec 2026:** 15.13%/yr (was 15.25%), worst drawdown −22.87% (the same), 30 re-entry fires (was 26), 17 cancels (was 13). The target differs on 11 sessions. The Fed easing flag differs on 337 sessions. Realistic account: 13.54%/yr and −23.33%.
- **Tracker:** it already used WSHOSHO. Target at the 11 December 2026 close: 100% before and after.
- **`v_bottom.py` changed on 15 December 2026 (review finding R-3):** its Fed easing flag now reads WSHOSHO. The module computes the strategy's rule and is imported by `putcall.py`, whose header `paper.py` and `toprisk.py` run, so "everything" covers it. No live code or test calls its `recovery_flags`; only the research scripts `liquidity.py`, `positioning.py` and the body of `putcall.py` do. On 3 January 2005 to 11 December 2026 its flag now equals the strategy's on all 5,521 sessions (337 differed before). The outputs of those three research scripts were made with WALCL and were not run again.
- **Not changed:** `engine.py`, `data.py` and `liquidity.py` use WALCL for the regime gauge and net-liquidity research, not for this rule. The robust modules of Phase 5 still name WALCL in two liquidity variants.
- **Earlier figure on this card** (15.59%/yr, −21.96%) was measured before Amendment 1 and is replaced by the line above.

### Q-02 Re-entry rules: the spec's pseudo-code or the owner's two decisions of 13 December? ANSWERED 15 December 2026: adopt A and B
- **Owner's decision (15 December 2026, after seeing the numbers below):** "Adopt A and B". Recorded in Amendment 5 of the spec.
  - **A:** on a session where a new 20-day low cancels an active re-entry, no new re-entry fires. That session's target is the exposure before the override. The block lasts that one session.
  - **B:** a re-entry fires only when the exposure worked out for that session before the override (after the volatility exit) is below 100%.
  - These are the readings that were built and measured as the main cases. The other readings on this card were not adopted.
- **Built:** `strategy.Params` has two new fields, `reentry_on_cancel_day="blocked"` and `reentry_from="cut"`, and `strategy.reentry_override` follows them. The backtest, `report.py`, `honest.py`, the robust modules and the tracker all run that function, so they agree. `tests/spec_oracle.py` was changed from the amendment text on its own. The rule before stays reachable: `strategy.Params(**strategy.BEFORE_AMENDMENT_5)` and `python report.py --before-amendment-5` (or `--refire-on-cancel-day` and `--fire-from-any-exposure`, one part each).
- **Effect** (3 January 2005 to 11 December 2026, 5,521 sessions; `python report.py` against `python report.py --before-amendment-5`): 14.82% to 14.83% a year; worst drawdown −22.16% unchanged; re-entry fires 34 to 32; cancels 20 to 18; cancel and fire on the same day 5 to 0. The target differs on 4 sessions: 23 February, 27 February and 8 July 2009, and 26 June 2020. Realistic account 13.23% and −22.63%, unchanged to two decimals. Traded one session late with the pessimistic account of `honest.py` the return is 12.13% a year (was 12.24%) and the worst drawdown −25.63% (was −25.23%).
- **Tracker:** target at the 11 December 2026 close 100% and no order, before and after. Its output lists the two fields under `rules`.
- **Checked:** the default equals the case "A + B" of `q02_reentry.py` and the oracle on every session since 29 January 1993. New golden frames `ref_a5_*`; the Amendment 2 frames still reproduce bit for bit under the switch.
- **Phase 5** was run again on the new default on 15 December 2026. No criterion changes standing (dated note at the end of `phases/05-VERDICT.md`).
- **`q02_reentry.py` and `phases/Q-02-REENTRY-DECISIONS.md`** keep the measurement as it was made. Their "baseline" is the rule before Amendment 5 and their row "A + B" is the default now. The document's first paragraph says so.
- **The text below is the card as it stood before the ruling.**
- **Owner said:** no re-entry on the day a new 20-day low cancels one; a re-entry fires only from a cut position (exposure below 100%).
- **Spec:** section 4.7 has neither condition. After a cancel the same day can fire again, and a fire needs only two or more flags.
- **Effect on the current default (Amendment 2, WSHOSHO and price closes), measured 14 Dec 2026:** a cancel and a fire fall on the same day 5 times in 3 Jan 2005 to 11 Dec 2026: 23 Feb, 27 Feb, 2 Mar and 8 Jul 2009, and 26 Jun 2020 (`python report.py` prints the count). Before Amendment 2 the count was 0. What blocking the same-day re-fire would cost has not been measured on the current default. An older figure (15.63%/yr and −21.39%) was measured with WSHOSHO before Amendments 1 and 2 and no longer applies. The cut-position rule has never mattered in history but could live: a fire at 100% would block cuts and the volatility exit for 41 days.
- **Default:** the spec's pseudo-code, as coded. The two decisions are parked, not applied.
- **Owner, 15 December 2026: still open.** Both decisions are to be backtested against the Amendment 2 baseline (14.82%/yr, −22.16%): A, no re-entry on the day a new 20-day low cancels one; B, a re-entry fires only from a cut position (exposure below 100%). To report: the change in annual return, worst drop and number of re-entries, and the five days where a cancel and a fire coincide. The owner decides after seeing the numbers. No default changes until then.
- **Backtest done, 15 December 2026. The owner decides. No default changed.** Full tables: `phases/Q-02-REENTRY-DECISIONS.md` (made with `python q02_reentry.py --markdown`; `python q02_reentry.py` prints the same as text). 5,521 sessions, 3 January 2005 to 11 December 2026.
  - **How it was built.** `q02_reentry.py` is a measurement module. It has its own copy of the re-entry loop of spec section 4.7 with two switches, `refire_block` (A) and `fire_from_cut` (B), both `"off"` unless a case turns one on. `strategy.py` was not changed and has no such switch, so the tracker and `python report.py` cannot run them. With both off the copy equals `strategy.reentry_override`, and the baseline frame equals the saved Amendment 2 frame bit for bit (`tests/test_q02_reentry.py`). `python report.py` still gives 14.82% and −22.16%.
  - **Reading used for A:** no fire on the session where a new 20-day low cancelled an active re-entry. That day takes the exposure before the override. The block lasts that one session.
  - **Reading used for B:** "exposure" is the target worked out for that session before the override (after the volatility exit). A fire needs it to be below 100%.
  - **A:** 14.83%/yr (+0.01) and −22.16% (no change). Re-entries 34 to 32, cancels 20 to 18. The target differs on 4 sessions. Realistic account: 13.23%/yr and −22.63%, both unchanged to two decimals. By sub-period, return a year: 2005 to 2009 +0.19, 2010 to 2019 0.00, 2020 on −0.11.
  - **The five days under A.** 23 Feb 2009: cut to 50% for one day, fires again on 24 Feb. 27 Feb 2009: 50% for one day, fires again on 2 Mar. 2 Mar 2009: nothing was active under A, so it is a plain fire, the same target. 8 Jul 2009: 50% for one day, and no new fire follows: the exposure before the override is back at 100% on 9 Jul and at 200% from 13 Jul. The next fire under A is 3 Jun 2010, as in the baseline. 26 Jun 2020: 50% for one day, fires again on 29 Jun. Return over the 41 sessions after each day, baseline and A: 7.37% and 8.16%; 20.62% and 21.06%; 21.58% and 21.57%; 29.43% and 29.56%; 14.47% and 13.72%.
  - **B:** no change at all. None of the 34 re-entries fired from 100% or more. This confirms the earlier line "has never mattered in history" on the current baseline. On 366 sessions the baseline had 2 or more flags at 100% or more; 21 of them had 2 recovery flags and 21 had the gate open, but never both on the same session.
  - **B live:** without B, a fire at 100% holds the target at 100% or more for the fire day and 40 more sessions. No cut and no volatility exit can act in that time, unless a new 20-day low cancels it.
  - **A and B together:** the same as A alone (14.83%, −22.16%, 32 re-entries).
  - **Other readings, measured next to them.** A as "no fire on any new-low day": 14.67%/yr (−0.15), 29 re-entries. B as "previous session's target below 100%": 14.74%/yr (−0.08), 32 re-entries, 8 baseline fires blocked. B as "held position below 100%": 14.71%/yr (−0.11), 30 re-entries, 6 baseline fires blocked. The worst drawdown stays −22.16% in all of them.
  - **Today:** no reading changes the target at the 11 December 2026 close (100%) or the re-entry that fired on 30 November. It fired from 0%, with no cancel that day. Looking ahead: that re-entry holds 100% while the rules alone say 0%. If a new 20-day low cancels it, the baseline may fire again the same day; under A the target would be the rules' own exposure that day.

### Q-03 Who acts on the signal each day?
- **Spec:** D13 and section 4.8 trade at the close after every signal (about 25 changes a year, 19 in the six-month paper run). D15 and section 7 run the tracker once a week, on Saturday.
- **Owner said (13 Dec):** the signal is acted on daily and the weekly report is a recap.
- **Gap:** nothing in the repo or the spec runs daily. A Saturday-only check acts up to four sessions late on most changes, and at 200% that delay is the largest unmodelled risk.
- **Measured 13 Dec 2026:** acting one session late gives 16.11%/yr with a −22.70% drawdown; acting only on the week's last session gives 17.06% and −24.35%; five sessions late 15.67% and −24.95%. Delay deepens drawdowns by 2 to 4 points; it does not reduce the long-run return in this sample.
- **Measured in Phase 5 (14 Dec 2026, current baseline, `phases/05-params.md` section 3):** one session late gives 15.51%/yr and −24.92% on the spec account. The whole-period gain from delay is not uniform: one session late is worse than on time in 2005 to 2009 (11.08% against 14.32%) and in 2020 to 2026 (19.16% against 21.35%). Do not read it as "waiting helps".
- **Default:** plan assumes a daily run will be built (Phase 6). Until then the results describe a process that is not being operated.
- **Owner, 15 December 2026:** Phase 6 work. Still open until Phase 6 is built.
- **Built 15 December 2026 (Phase 6):** `python daily_run.py` is the daily entry point and `python weekly_recap.py` is the Saturday recap, which reads the ledger and works out no signal. `DAILY_TASK_PROMPT.md` is the instruction for a daily scheduled session. **Not operating:** no scheduled task was created. That needs the owner's go-ahead. Until a daily task exists, the gap this card names is still there, and each missed session stays a gap in the ledger.

### Q-04 Account, instrument and currency
- **Spec:** section 2 allows a 2× daily ETF (SSO or HSU) in an RRSP or TFSA, or margin in a taxable account, and lists Canadian-listed funds. The owner said "margin" on 13 December.
- **Gap:** every figure is a USD margin model at fed funds + 1.5%. Not modelled: a daily-reset 2× ETF (fees, path dependence), how 50% and 100% are held alongside it, CAD/USD moves in unhedged funds, CAD cash rates, dividend withholding. The paper account's currency is not stated.
- **Measured:** margin at fed funds + 3% gives 15.31%/yr. With the margin loan left to drift between trades, leverage peaked at 2.16× (a margin call needs 4×).
- **Owner said (13 Dec, later):** margin account for now.
- **Measured:** a realistic margin account earns 14.25%/yr (cost 5 bp, margin at fed funds + 2.5%, 15% dividend withholding, cash at fed funds − 0.15%, drifting margin). Each extra basis point of trading cost takes about 0.22 points a year.
- **Owner said (15 Dec 2026):** it is a taxable corporate account, not an RRSP. Margin is allowed. Gains are taxed inside the corporation. So the RRSP and TFSA route of spec section 2 (a 2× daily ETF because margin is not allowed) does not apply to this account.
- **Still open (owner, 15 December 2026: these follow later):** the broker's actual margin rate, its commissions, and CAD or USD.
- **Not modelled:** tax on gains inside the corporation. The realistic account models a 15% dividend withholding and no tax on gains.
- **Default:** USD margin model only.

### Q-05 Where does the track record start? ANSWERED 15 December 2026: 14 December 2026
- **Owner's ruling (15 Dec 2026):** the clean live track record starts on 14 December 2026. Rows before that day stay labelled replay. Recorded in spec Amendment 4.
- **Built:** nothing new. The tracker already labels sessions up to 13 December 2026 as replay (`paper_run_since_2026_06_01.replay_note`), and `honest.py` splits the paper record at the same day.
- **Spec:** "live paper run (2× rules) from 2026-06-01". D5 and D6 adopted 200% and the volatility exit on 13 December 2026.
- **Gap:** June to 11 December is a replay under rules chosen after seeing that period. Under the rules in force at the time the same period ends near $90,540, not $94,998.
- **Default:** follow the spec's $100,000 from 1 June, but label rows before 13 December as replay in the plan and reports. The clean test starts 14 December 2026.

### Q-06 Volatility exit and a fresh re-entry. ANSWERED 15 December 2026: as coded
- **Owner's ruling (15 Dec 2026):** a new re-entry may fire while the volatility exit is on. As coded. Recorded in spec Amendment 4. No code change.
- **Spec:** D6 says the exit "does not override an active re-entry". It does not say whether a new re-entry may fire while the exit is on.
- **Code:** it can. This is the current position: the exit was on from 30 November to 7 December, the re-entry fired on 30 November, and the target has been 100% since, where the exit alone would say 0%.
- **Related:** an exit at 0 or 1 flags cannot be lifted by a re-entry, because a fire needs two flags.
- **Default:** as coded.

### Q-07 Is the spec frozen? ANSWERED 15 December 2026: yes, version 1.0
- **Owner's ruling (15 Dec 2026):** the spec is frozen as version 1.0. Every change from now on is a numbered amendment. Hand overrides are logged. Recorded in spec Amendment 4.
- **Built:** Amendment 4 in the spec. The ledger that takes the override entries is Phase 6 work (Q-20). Until it exists there is no place to log an override.
- **Owner to confirm (review finding F7):** does the choice of 130% after a D11 prompt count as a hand override that is logged? The ruling says only that hand overrides are logged. Amendment 4 leaves the point open.
- **Spec:** section 10 forbids new parameters or tuning on 2026 data. Section 9 lists seven open items that would change exposure, including "no 2× until the correction is over" and an intraday emergency cut. D11 lets a top-risk score of 3 or more prompt a hand-set 130%.
- **Gap:** the volatility exit added three parameters (10 days, 2×, 252 days) on 13 December with no robustness test. Hand-set exposure cannot be backtested or checked for parity.
- **Default:** this spec is treated as frozen version 1.0. Section 9 items stay open items and are tested on full history in Phase 5 before any adoption. Any hand override is logged in the ledger as an override.

### Q-24 What counts as "QE"? ANSWERED 15 December 2026: the default is accepted
- **Owner's ruling (15 Dec 2026):** the default on this card is accepted. QE means `WSHOSHO` as in D8, all security types summed, measured when settled. No code change.
- **Why it is open:** the owner asked on 13 December which QE is meant. The spec uses the idea in three places without defining it: the liquidity flag (4.2), the re-entry gate (4.6, D8) and the Fed-easing recovery flag (4.5).
- **Spec and code today:** QE holdings = FRED `WSHOSHO`, the Fed's securities held outright. That is Treasuries, mortgage-backed securities and agency debt together, at face value, weekly (Wednesday level, published Thursday). "Core liquidity" is that figure minus the Treasury's cash account (TGA) minus overnight reverse repo.
- **What it leaves out, on purpose:** emergency lending (discount window, 2008 facilities, the March 2023 bank programme) and central-bank swap lines. D8 excludes them because they made the signal read 2008 as easing.
- **Grey areas:**
  - **Purchases that are not stimulus.** The series rises on any purchase. The late-2019 Treasury-bill purchases were described by the Fed as reserve management, not QE, yet they count here.
  - **Treasuries against mortgage bonds.** They are summed. A run-off in one offset by buying the other reads as no change.
  - **QT.** Shrinking holdings turn the liquidity flag on and close the gate; a slower pace of QT does not count as easing.
  - **Announcement against settlement.** The series moves when purchases settle, days or weeks after an announcement. Markets move on the announcement.
  - **TGA and reverse repo are not QE.** They are in "core liquidity", so the flag and gate can flip with no change in Fed holdings (a debt-ceiling drawdown, for example).
  - **Level against pace.** The flag uses the 13-week change of core liquidity; the recovery flag uses a 4-week rise of 3% or more in the balance sheet. The two can disagree.
  - **Which series for the recovery flag.** Settled on 14 December 2026 (Q-01): holdings, WSHOSHO, in the backtest and the tracker.
  - **Other central banks.** ECB and Bank of Japan holdings were tested as a gate and rejected (spec section 8); they are not part of the definition.
- **Default:** QE means `WSHOSHO` as in D8, all security types summed, measured when settled. No change to code.
- **To settle it:** the owner states which of the grey areas matter. Any alternative definition (Treasuries only, announcement dates, excluding bill purchases) is a new rule and goes through a full-history test in Phase 5 (ROB-11).

### Q-25 Should point-in-time NFCI become the rule's input? ANSWERED 13 December 2026: yes
- **Owner's decision (13 Dec 2026):** adopt point-in-time NFCI as the input to the finance flag, for the backtest and for the weekly tracker. Recorded as Amendment 1 at the top of the spec.
- **Finding that led to it:** today's NFCI history is smoother than what was published each week. Built only from what was known at the time, the finance flag differs on 418 sessions since May 2011.
- **Built:** `strategy.Params.nfci_source = "point_in_time"` is the default. The tracker reads `data/vintage/NFCI.csv` and fails closed without a current file. `python fetch_data.py --vintage` adds new releases only. The old input stays reachable (`nfci_source="revised"`, `--revised-nfci`).
- **Effect, 3 Jan 2005 to 11 Dec 2026, current rules:**

| | Before (revised NFCI) | Amendment 1 |
| --- | --- | --- |
| Return per year | 15.83% | 15.25% |
| Volatility | 16.90% | 17.04% |
| Sharpe above cash | 0.84 | 0.81 |
| Worst drawdown | −20.68% | −22.87% |
| Re-entry fires | 26 | 26 |
| Year 2022 | −15.6% | −20.5% |
| Paper replay, 1 Jun to 11 Dec 2026 | $94,999 | $100,662 |
| Tracker target at the 11 Dec close | 100% | 100% |

- **Limit:** vintages start on 25 May 2011. Before that the flag still uses revised NFCI, so 2005 to May 2011 is not point-in-time. Using the 25 May 2011 history for those days instead gives 14.73%/yr and the same drawdown.
- **Left for the owner:**
  - The weekly log in the doc carries $94,998 forward. The restated replay is $100,662. Whether the log is restated is not decided.
  - The Saturday task (Q-22) needs one more step before the tracker: `python fetch_data.py --vintage`. It also needs network access to alfred.stlouisfed.org and a place where the vintage file persists between runs.
  - The vintage staleness limit: until 14 December 2026 the newest release had to hold the week that is public 5 days after its Friday, so a run on the Wednesday before a Thursday release (117 of 808 releases) stopped as stale. The stale-data protocol build of 14 December 2026 changed this to 6 days without an owner decision. **Put back to 5 days on 15 December 2026** (review finding P-07): at 6 days a mid-week replay could read last week's release when this week's was already out. The default of this card stands: 5 days, fail closed. Card Q-39 asks whether to wait one day more.

### Q-26 SPY dividend data
- **Finding:** the Twelve Data price file shows no SPY dividend on 16 December 2005 or in September 2012. The spec's own build used Alpha Vantage dividends.
- **Effect:** small on results; it slightly understates SPY and the strategy in those two years.
- **Default:** keep the Twelve Data series. Cross-check against a second dividend source before Phase 5.
- **Found in Phase 5 (14 Dec 2026, `phases/05-history.md` section 11):**
  - The gap is confirmed as far as it can be. IVV, another S&P 500 fund from the same vendor, shows four dividends in each year; SPY shows three. IVV's total return is 4.86% against 4.27% in 2005 and 16.04% against 15.36% in 2012. In 2004, 2006, 2011 and 2013 the two agree within 0.1 points.
  - Size: about 0.40 points in 2005 and 0.54 in 2012. The rules held 100% on both days, so SPY and the rules are understated alike, by about 0.04 points a year over 2005 to 2026. No lead changes.
  - New: the SPY file has no dividend in 1993 and 1994 and three in 1995. SPY over 1994 to 2004 is understated by about 0.3 points a year, so the C6 lead (+3.01) is overstated by about 0.1.
  - New: QQQ has no dividend in the file from 2000 to 2011; RSP lacks September 2012. The C7 count (3 of 3) does not move.
  - No second source could be reached: FRED has no total-return series, and Twelve Data's dividends endpoint answers 403 on this plan. IVV is a second fund, not a second source.
- **Still open:** see Q-31.

### Q-27 Phase 5 verdict is "reduce": which cap on calm days? ANSWERED 14 December 2026: no blanket cap
- **Owner's decision (14 Dec 2026):** no blanket cap. 200% stays the rule on days with no flag on (spec D5). 130% exists only as the judgment prompt of spec D11 when the top-risk score is 3 or more. It is not automatic and the tracker's target stays 200%. The "reduce" verdict stays on file (`phases/05-VERDICT.md`, dated note at its end).
- **Built:** the tracker output gains `d11_judgment_prompt`, only when the target is 200% and the top-risk score is 3 or more. It holds the score, the threshold of 3, 130%, `"automatic": false` and one message line. Tests prove that the target, the order and every other field are equal with and without it, and that it is absent otherwise.
- **Measured effect:** none on any result. At the 11 December 2026 close the target is 100% and the score is 0, so the prompt is absent.
- **Still open:** the score now counts 8 signals (card Q-38). The recommendation further down this card (130% as an amendment) was not taken. The table below was measured on the Amendment 1 baseline.
- **Finding (14 Dec 2026, `phases/05-VERDICT.md`):** the pre-registered rule gives reduce, by one criterion. The criteria say "cap calm exposure at 130% or 100%" and do not say which.
- **Measured, realistic account, 3 Jan 2005 to 11 Dec 2026:**

| Calm exposure | Return per year | Sharpe above cash | Worst drawdown | A 20.47% day costs |
| --- | --- | --- | --- | --- |
| 200% (rule now) | 13.66% | 0.74 | −23.33% | 40.9% |
| 130% | 11.86% | 0.76 | −22.26% | 26.6% |
| 100% | 11.00% | 0.76 | −22.17% | 20.5% |

- **Effect today:** none. The target at the 11 December 2026 close is 100%. The cap matters on the first day with no flag on, when the tracker will print 200%.
- **Default before the decision:** code and tracker unchanged (200%), because only the owner changes a rule. The verdict stands as a recommendation until answered.
- **Recommendation before the decision (not taken):** 130%, as a dated Amendment 2 to the spec, before the next day with no flag on. It has the best Sharpe of the three and was the rule before D5. Until the amendment, treat any tracker order above 130% as needing the owner's sign-off.

### Q-28 Three wordings the criteria left open. ANSWERED 15 December 2026: unruled now, fixed before the first review
- **Owner's ruling (15 Dec 2026):** the recommendation is accepted. C2, C3 and C5 stay unruled for the December results. The three wordings are to be fixed before the first review.
- **Built 15 December 2026:** proposed wordings in `phases/05-CRITERIA-NEXT-REVIEW.md`, and a dated note at the end of `phases/05-VERDICT.md`. They apply from the next review only. They do not re-judge the results of 14 and 15 December. `phases/05-CRITERIA.md` is not edited. The proposal waits for the owner's confirmation.
- **Note:** the "Finding" line below was written on the first run. On the Amendment 2 re-run the verdict is reduce by two rules, and a ruling on one of the three no longer turns it to go (`phases/05-VERDICT.md`, "Re-run on the 14 December baseline").
- **Finding:** C2, C3 and C5 could not be measured as written, so each was counted as not a pass. A ruling that any one is a pass turns the verdict to go. The criteria file allows a change only by a dated note that says why.
- **C2, block length:** 84.0% to 94.1% over blocks of 10 to 252 sessions (2005 to 2026). It passes from block 63 on the spec account and from 126 on the realistic account; it is between the lines at 10 and 21.
- **C5, metric:** the real re-entry beats 99.6% of random dates on Sharpe and 99.9% on return, but 44.0% (spec) and 46.3% (realistic) on drawdown, which is under the fail line.
- **C3, "best point":** by Sharpe the baseline is best or tied on 12 of 33 parameters. By drawdown it is strictly best on 5 and tied on 13 (spec account; 4 and 14 on the realistic account), which is 18 of 33 and over half. Also open: the account, and three whole-number thresholds that 20% cannot move (one step on "recovery flags needed", 2 to 1, loses 55.3% of the lead on the realistic account).
- **Default:** no ruling; all three stay "not a pass" and the verdict stays reduce.
- **Recommendation:** leave them unruled. A ruling made after the results are seen is weaker than the lines it edits, and the weak post-2011 evidence and the 1987 replay point the same way as reduce. Fix all three wordings before the next review.

### Q-29 Does the October 1987 five-day window count in C10? ANSWERED 15 December 2026: the default is accepted
- **Owner's ruling (15 Dec 2026):** the default is accepted. C10 is a pass as worded, and the 1987 replay is reported beside it. No rule change from one window.
- **Flag (Q-31):** the 1987 replay starts before 1999. See card Q-31.
- **Finding:** C10 as worded reads SPY's record (from 1993): worst five-session loss 28.1%, pass. Replayed on the VFINX fund, the five sessions to 19 October 1987 cost 57.3% of the realistic account on dividend-adjusted NAV (the backtest's basis) and 49.3% on NAV as published. The rules were still at 200% on the crash day because both price rules first turned on at the close of 16 October.
- **Effect on the verdict:** none either way. The C10 fail line (a forced sale at 25% maintenance) is not triggered.
- **Default:** C10 is a pass as worded; the 1987 replay is reported beside it.
- **Recommendation:** treat it as the main reason to take the cap in Q-27, and do not ask for a rule change from one window. (On 14 December 2026 the owner decided against a blanket cap, see Q-27. This card stays open.)

### Q-30 The one section 9 candidate: "increases wait 5 closes". ANSWERED 15 December 2026: dropped
- **Owner's ruling (15 Dec 2026):** dropped. Not adopted and no further work. Card closed.
- **Finding:** of 36 variants, one meets all three lines on both accounts: an increase in the target must persist 5 closes before it is traded (+0.059 Sharpe and +1.12 drawdown points on the spec account, 2005 to 2026).
- **Against it:** the spec says 2 to 3 closes, and those fail line 1 on the spec account. The flag-level form fails line 2. The gain is all in 2018 to 2026; in 2005 to 2017 it is worse. One hit in 36 can be chance.
- **Default:** not adopted; no further work.
- **Recommendation:** drop it. Revisit only if the live run shows whipsaw costs.

### Q-31 Dividend data: pay for a second source? ANSWERED 15 December 2026: no
- **Owner's ruling (15 Dec 2026):** no paid dividend source. The owner states that Alpha Vantage's free dividend data matches Twelve Data on every date checked from 1999 on, and that dividends for 1996 to 1998 are estimated. Any test or result that starts before 1999 is to be flagged.
- **Not verified here.** The statement is the owner's. No Alpha Vantage data is in this repository and none was downloaded.
- **Built 15 December 2026:** a plain flag where such results are printed and in their results files. No number was changed.
  - `robust_history.py`: the "before 2005" results start on 14 February 1994. The flag is in "How to read this", in sections 3, 4, 5, 6 and 6b, and in the caveats. `phases/05-history.md` was made again with `python robust_history.py --markdown`.
  - `robust_tail.py`: sections 1 to 6 read SPY's record from 1993 and the VFINX fund from 1980. The flag is in "How to read this", in sections 1, 3, 4c, 5 and 6, and in the caveats. `phases/05-tail-and-open-items.md` was made again with `python robust_tail.py --markdown`.
  - Tests that read these periods on real data: `tests/test_robust_history.py` (the tests that use `real_sections` and `real_early`) and `tests/test_robust_tail.py` (the 1987 tests on the VFINX file). They pin the numbers above and now also check that the flag is printed.
  - Other tests that read the whole record from 29 January 1993 carry the flag in their docstring since the review of 15 December (finding F4): the three golden-frame tests, `test_the_three_sets_of_golden_frames_differ` and the oracle test in `tests/test_real_data.py`, and one or two tests each in `tests/test_parity.py`, `tests/test_lookahead.py`, `tests/test_robust_ablation.py`, `tests/test_robust_bootstrap.py`, `tests/test_robust_params.py` and `tests/test_q02_reentry.py`. `test_tests_on_the_whole_record_carry_the_dividend_flag` lists them. These tests compare two runs of the same files, so the dividend data cannot make them pass or fail.
  - The flag text was reworded the same day. The first version said "the owner states that dividends before 1999 are not cross-checked". The owner stated that the two sources match from 1999 on and that 1996 to 1998 are estimated. The flag now says that, and that nothing before 1999 is cross-checked here.
  - Not flagged: the legacy scripts `layer1_reversal.py` and `reversal_backtest.py` (from 1993, the dropped sector engine).
  - Where the flagged results are quoted: criterion C6 and the October 1987 replay in `phases/05-VERDICT.md` (dated note at its end), `STATE.md` and `README.md`.
- **Not flagged, with the reason:** `report.py`, `honest.py`, `robust_params.py`, `robust_ablation.py` and `robust_bootstrap.py` measure 2005 on. The tracker's calendar and frozen-feed checks read SPY from 1993 but only price closes and dates, no dividends. The legacy scripts `layer1_reversal.py` and `reversal_backtest.py` start in 1993; they belong to the dropped sector engine (D1), have no results file, and were not changed.
- **One thing the statement does not settle:** card Q-26 found two SPY dividends missing from the Twelve Data file after 1999 (December 2005 and September 2012), by comparing with IVV. The owner's statement covers the dates that were checked. Whether those two dates were among them is not known here.
- **Finding:** see Q-26. Missing dividends are confirmed in SPY (1993 to 1995, December 2005, September 2012), QQQ (2000 to 2011) and RSP (September 2012). The effect on every lead measured is about 0.1 points a year or less, but it is an estimate.
- **Default:** keep the Twelve Data files; nothing corrected.
- **Recommendation:** get one independent total-return series for SPY (an Alpha Vantage key, as the spec's own build used, or an allowed host with S&P 500 total return) and re-run `report.py` and `robust_history.py` once.

## B. Wording gaps: small effect, default chosen

| ID | Grey area | Spec | Code | Measured effect | Default |
| --- | --- | --- | --- | --- | --- |
| Q-08 | Override length | "left = 40" | Fire day plus 40 days: 41 days at the floor | None between code and spec | **ANSWERED 14 Dec 2026 by the owner: "lets go with as coded".** 41 days at the floor. No code change. Card closed |
| Q-09 | Price basis for trend, 20-day low, realized volatility | "SPY_close"; backtests used total returns, tracker uses price | **Since 14 Dec 2026:** backtest and tracker both use price closes for trend, the 20-day low, realized volatility, rotation and breadth. Returns, equity and the benchmark stay total-return | Price closes alone on the Amendment 1 baseline: 14.86%/yr (was 15.25%), −22.16% (was −22.87%), 28 fires. Target differs on 139 sessions, a flag on 268. Trend flag on for 1,205 sessions (was 1,089), rotation for 2,538 (was 2,690) | **ANSWERED 14 Dec 2026 by the owner: "migrate to tracker".** `Params.signal_prices = "price"` (Amendment 2). Tracker and backtest give the same target on each of the last 320 sessions. Tracker target at the 11 Dec close: 100% before and after. Still different: the tracker's returns exclude dividends, and Q-11. The Phase 5 robust modules still read total-return closes and must be changed before their re-run |
| Q-10 | Missing reverse-repo values | "A missing RRP value counts as 0" | Blanks are carried forward; only dates before the first value are 0 | Blank as 0: 15.68%/yr, liquidity flag flips on 87 days | As coded, until the spec says which blanks. **ANSWERED 15 Dec 2026 by the owner: the default is accepted.** Carried forward, as coded (also card Q-39) |
| Q-11 | Window calendar for VIX median and credit average | "FRED's full daily history" | Backtest rolls on trading days; tracker on FRED's rows | 5 to 7 days differ; 15.86%/yr at most | As coded. **ANSWERED 15 Dec 2026 by the owner: the default is accepted** |
| Q-12 | Tracker liquidity window | 63 trading days | **Fixed 13 Dec 2026:** tracker now counts 63 trading days, as the backtest does | Tracker target changed on 10 of the last 320 days; its own since-June figure went from $93,931 to $92,355 on a 320-bar window; today's target unchanged (100%); core liquidity reads +0.44%, not +0.37% | Done |
| Q-13 | Sahm publication lag | 36 days | **Since 14 Dec 2026:** each value counts from the close of the day it was published. ALFRED vintage dates for 87 months (August 2019 to November 2026), jobs-report days of `data/events.json` for 176 (December 2004 to July 2019), 36-day lag for the 540 months before December 2004 | The 36-day rule was early in 52 of 263 months, by up to 44 days (September 2025). Publication days alone on the Amendment 1 baseline: the Sahm input differs on 331 sessions, "Sahm below 0.30" on 13, the verbal pivot on 3; the gate and the target on none. 15.25%/yr and −22.87%, unchanged | **ANSWERED 14 Dec 2026 by the owner: "follow Sahm publication dates".** `Params.sahm_dates = "published"` (Amendment 2), same functions in the tracker. Since the stale-data protocol a value without a publication day stops the tracker (Q-19) |
| Q-14 | Zero-flag day during an override with the exit on | Floor is 100% | Floor is 100% | Identical in history | As coded. **ANSWERED 15 Dec 2026 by the owner: the default is accepted** |
| Q-15 | Top-risk "narrow" signal | RSP/SPY total-return ratio | **Fixed:** the tracker uses adjusted closes when the price files have them and reports which basis it used | Context only | Done |
| Q-16 | 130% rows of the results table | 13.3%/yr and −20.6% with the exit | 13.35%/yr and −20.32% | Within data-vendor noise | Note only. **ANSWERED 15 Dec 2026 by the owner: the default is accepted** |
| Q-17 | "First-release macro data where available" | Section 6 header | The six flags used no first-release data; NFCI was revised | **Measured 13 Dec 2026:** from the first vintage (May 2011) point-in-time NFCI gives 15.11%/yr and −22.87% against 15.92% and −18.16% | **Resolved 13 Dec 2026 by Q-25 (Amendment 1):** the finance flag now uses the NFCI as published from 25 May 2011. Still revised: NFCI before that date. The other five flags use series that are not re-estimated |
| Q-18 | One-day liquidity flip | Not covered | In the old tracker, core liquidity read −1.3% on 9 Dec 2026 on a weekday count and +0.1% on a trading-day count; the backtest shows a similar one-day dip on 10 Dec | No effect (re-entry active) | Tracker side explained by Q-12; backtest dip still to investigate. **ANSWERED 15 Dec 2026 by the owner: the default is accepted** (no effect; the dip itself was not investigated) |

## C. Not covered by the spec

- **Q-19 Stale or missing data. ANSWERED 14 December 2026: "setup strict stale data protocols".** The protocol is written down in `docs/STALE-DATA-PROTOCOL.md`. Built in `weekly_watch.py`:
  - **Zero tolerance.** The last SPY row must be the last session that has closed, by a session calendar that matches all 8,526 SPY sessions on file. Every FRED rule series must hold every observation the rules read at that close. The limits went from 1 to 0 for prices, the daily series and the Sahm value. One limit stays at 1 (RRPONTSYD): card Q-39.
  - **Frozen feed.** Stop at 5 identical closes in a row (longest on file: 3), 5 identical VIX values (3), 9 Baa spread values (7), 10 two-year yields (8), or a newest price bar equal to the bar before it in open, high, low, close and volume (never on file).
  - **Download age.** A live run needs `manifest.json` to show that every rule input was fetched after the last close and at most 24 hours before the run. A run with `--today` in the past is a replay, is exempt and says so. `fetch_data.py` now records `checked` for each rule input.
  - **Outcome.** A failed check gives `"status": "no_signal"`, the failed checks in plain words and the instruction "Hold the current position. Do not trade on old data. Fix the data and run again." No target, no order.
  - **`--allow-stale` was removed.** It printed a target from inputs that had failed a check.
  - **Review fixes of 15 December 2026** (two reviewers, findings P-01 to P-12):
    - Sahm (P-01, a blocker): the FRED file and the file of publication days could both be one or two reports behind and the tracker printed a target. A month's value is now due by the close of the 11th of the next month, by a calendar in the code (`SAHM_DUE_DAYS`, `SAHM_LATE_REPORTS`). 260 of the 263 publication days on file are that early; the 3 late ones and the one month with no value are named. This also covers `Params(sahm_dates="lag36")`, which had no Sahm check (P-09).
    - Holes inside the window (P-02): SPY must have a row for every session of the calendar, each daily FRED rule series a value on every day it is published for, and the weekly rule series rows 7 days apart.
    - Frozen feed (P-03): 5 or more of the 12 funds repeating their close on the newest day stop the tracker (the most on file is 3). What still passes is written down: up to 3 repeats of SPY alone in a file with closes only, 3 of VIXCLS, 7 of BAA10Y, 8 of DGS2.
    - Status (P-04, P-05): only a live run with the rules in force says `"ok"`. A run date in the past says `"replay"`. `--revised-nfci` says `"comparison"`: it is a rule switch that leaves the vintage checks out. Both carry `not_a_signal`.
    - RSP (P-08): a damaged RSP file is now a warning. It is context and stopped the signal before.
    - Fetch time (P-10): `checked` in the manifest always comes from the clock. `fetch_data.py --now` no longer sets it.
    - Command line (P-11): an unknown option gives the no-signal JSON and exit status 1, not an empty output.
    - Not changed (P-12): SPY up 20% in one day and a VIX of 150 are inside the sanity bands and pass. `MAX_DAILY_MOVE` (25%) and `FRED_RANGE` are as before.
  - **Measured:** tracker target at the 11 December 2026 close is 100% before and after. Replay of the whole tracker at the close of each of the last 320 sessions: 8 no-signal runs, each at the close of a Wednesday before a Thursday NFCI release (15 October and 12 November 2025, 21 January, 18 February, 27 May, 9 September, 14 October and 11 November 2026). The same replay on the day before the next session, for the sessions before a weekend or a holiday: 0 no-signal runs.
  - **The weekly procedure (P-06):** spec section 7, steps 2 and 3, as written give no signal, because a price folder the task fills itself has no fetch times. The README run block and a line in the spec's Amendment 2 block now name the two commands that do. The task prompt (Q-22) is the owner's to change.
  - **Not built:** a count of no-signal runs in a row. There is no ledger yet (Q-20, Phase 6).
  - **For the owner:** a live run on today's `data/` gives no signal, because the manifest there has no fetch time for the price and FRED files. The weekly step must fetch them with `fetch_data.py` (Q-22). `MAX_DAILY_MOVE` and `FRED_RANGE` are unchanged and are still my choices.
- **Q-20 Record keeping.** The spec carries dollar values forward from the doc's weekly log. Nothing stores the daily signal, target and fill. Default: add an append-only ledger in Phase 6; the doc log stays the owner's view.
  - **Built 15 December 2026 (Phase 6):** `ledger.py` and `live/ledger.jsonl`. One record per daily run, written by `daily_run.py`. Each record holds the run time, live or replay, the close, every rule input with its value and date, the flags, the gate, the volatility exit, the target, the position to hold, the order, the status and failed checks, the top-risk score, the D11 prompt, the revenue reading, the git commit and the hash of the record before it. The file is append-only: a second run for a close with another result adds a `correction` record. Fills and hand overrides (Q-07, CTX-03) are entered by hand with `python ledger.py fill` and `python ledger.py override`. `python ledger.py verify` checks the hash chain, the order, duplicates and gaps against the session calendar. The count of closes in a row without a signal comes from the ledger. Tests: `tests/test_ledger.py`, `tests/test_daily_run.py`. Page: `docs/LIVE-OPERATIONS.md`.
  - **First live record:** the close of 14 December 2026, status `ok`, target 100%, order "none" (`python daily_run.py --data-dir <folder>`, 15 December 2026, 19:16 UTC).
  - **For the owner:** the live return starts at $97,588, the tracker's paper value at that close, which leaves out dividends. With dividends the same paper run stands at $98,329. Say which figure is the start. The percentages do not depend on it.
- **Q-21 Cboe history.** **Built 13 Dec 2026:** `python fetch_data.py --cboe --cftc` downloads the put/call and positioning files; a full run takes about 17 minutes. It has not been run into this session's `data/` yet, so `paper.py` has only been run on a scratch copy.
  - **Done 15 December 2026:** run into `data/` with `python fetch_data.py --tickers --fred --cboe --cftc` (exit status 0). On a filled `data/` the plain `--cboe --cftc` form stops and asks for `--refresh`; `--tickers --fred` with no names leaves the price and FRED files alone. Result: 1,807 daily Cboe files (7 October 2019 to 14 December 2026; Cboe had no file for 1 day), `equitypc.csv` and `indexpc.csv` (3,253 rows each, 1 November 2006 to 4 October 2019), and `cot/tff_sp.json` (1,070 reports, 13 June 2006 to 8 December 2026).
  - `python toprisk.py` and `python paper.py` then ran to the end for the first time: exit status 0, no code change needed. `toprisk.py` reads put/call data for 5,060 days and prints "Score now: 0/7 (0/8)". `paper.py` prints $99,437 for 11 December 2026 and "Max drawdown since June 1: strategy -7.2%  SPY -11.5%".
- **Q-22 The scheduled Saturday task** lives outside the repo (a Claude scheduled task). Its prompt is not in version control. **Owner, 15 December 2026:** the task's instructions are to live in the repository as `SATURDAY_TASK_PROMPT.md`.
  - **Built 15 December 2026 (Phase 6):** `SATURDAY_TASK_PROMPT.md`, and `DAILY_TASK_PROMPT.md` for the daily session. The Saturday prompt runs `python weekly_recap.py`, which reads the ledger. It runs `python daily_run.py` (fetch, tracker, ledger) only when the last closed session has no good record. On the first Saturday of a month it runs `python drift_report.py`. It names the `top_risk` fields (`score_text` as "x/7 (y/8)", `signals`, `revenue_raised`, `score_of_8`, `revenue`), the `nfci_carried_forward` field, and the "not evaluated" reading when the first figure is 2 (review finding F8).
  - **The copied tracker.** The task in the owner's account is reported to carry its own copy of the `weekly_watch.py` logic. A copy skips the stale-data protocol and can print a target from old data. The prompt tells the session to run only the repository's code and to report any code found in its older instructions.
  - **Dry run:** each prompt's commands were run in order on 17 December 2026, in a scratch clone of the repository with the working tree of that day. The ledger commit was made inside the clone; the push was not run. The log is in `docs/LIVE-OPERATIONS.md`, section "Dry run of the two task prompts". (A dry run started on 15 December 2026 stopped after step 2.)
  - **Waits for the owner:** the task in the owner's account was not changed. Switching it to this file is the owner's step.
- **Q-23 Spec section 9 open items** (liquidity lag, SPY against RSP switching, black-swan response, review rules, pivot signal, whipsaw filter, no 2× until correction over): **Tested 14 Dec 2026** (`phases/05-tail-and-open-items.md`): 36 variants, none adopted, one candidate (Q-30). Not run for lack of data or scope: a VIX-based leverage cap, a tail hedge, a 2× ETF, FOMC wording, the dot plot and market-implied cuts.
  - **Leftovers, written down on 15 December 2026 (Phase 6). No new test was run.** Each line names the section 9 item, what was not tested, and what a test would need. None of this data is in `data/` unless the line says so. A test of any of them needs the owner's go-ahead and the three lines of `phases/05-CRITERIA.md` (section "Spec section 9 items").

    | Section 9 item | Not tested | Data a test would need |
    | --- | --- | --- |
    | 3, leverage cap when the VIX is elevated | Any cap of the calm exposure by a VIX level | A close-based cap needs only the daily VIX close, which is on file (`fred_VIXCLS.csv`). It was left out for scope, not for data. The cap level has to be written down before the test. The vol flag already reads the VIX, so the test must show what the cap adds to it |
    | 3, the VIX leg of the emergency rule ("VIX above 35 cuts the same day") | Only the price leg was tested (SPY's low against the prior close, section 13 of `phases/05-tail-and-open-items.md`) | The VIX inside the session: at least its daily high and low. Cboe publishes a daily open, high, low and close history for the VIX. Only the close is on file |
    | 3, tail hedge | Not tested in any form | Prices of the hedge by day: S&P 500 put prices by strike and expiry (a paid source), or a published put-protection index, or VIX futures settlements from 2004. Also the rule for size and roll, written down first |
    | 3, a 2× ETF against margin, and its gap risk | Not modelled (also noted in Phase 4 and in the caveats of Phase 5) | Daily prices and distributions of a 2× S&P 500 fund (the oldest starts in June 2006) and its fee. Before 2006 the fund has to be built from SPY's daily return, fed funds and the fee. Gap risk needs the open of each session: SPY's is on file (`extra/SPY_ohlc.csv`), the fund's is not. For this account also the tax on the fund's distributions (card Q-04) |
    | 5, FOMC statement language | Not tested | The text of every statement by meeting date since 2005 (the Federal Reserve's site; that host is not on the list of allowed hosts), and a fixed rule that turns a text into "easing" or "not", written before the test. About 8 meetings a year, so few independent cases |
    | 5, the dot plot | Not tested | The median projection of the fed funds rate from each Summary of Economic Projections, with its release day. It exists only since 2012, four times a year: about 60 readings, and none for 2008 |
    | 5, market-implied cuts | Not tested. A cut in fed funds itself was tested as a gate leg (section 16) | Fed funds futures settlements by day and contract month since 2005 (exchange data, paid), or overnight index swap rates. A free stand-in is the 2-year yield less fed funds, both on file; the gate already reads the 2-year yield, so it is not a new signal |

    The facts about outside sources in this table (what exists and since when) are general knowledge. They were not checked against the sources here. The two files named as on file were listed with `ls data data/extra`. Checked again on 17 December 2026: `ls data/fred_VIXCLS.csv data/extra/SPY_ohlc.csv` lists both, and sections 10, 13, 16 and 21 of `phases/05-tail-and-open-items.md` are the sections cited. Nothing else in the table was re-checked.
  - **Tested only in part** (from `phases/05-tail-and-open-items.md`; listed so that "tested" is not read as "closed"): item 2 was tested as a seventh flag on the RSP to SPY ratio, not as a switch that holds RSP in place of SPY, and not with a breadth cue (that needs advance and decline data by day, not on file). Item 3's emergency cut was tested as a cut to 0% (section 13); the spec's example cuts 200% to 100%, and that form was not run. It used daily bars; the fill of a stop order in a fast market needs prices inside the session. Item 1 was measured as a later reading of the liquidity cue and as a description (section 21); the differences were not tested for significance.
  - **Item 4** (review rules for the live run) is not a test. It became the three live-run lines of `phases/05-CRITERIA.md`. The monthly drift report tracks them (`drift_report.py`, section 5 of each report).

## D. From the `seedv3` branch (14 December 2026)

Only what is new against `spec-v2` was brought in: the spec changes (D16, section 5.4, the eighth top-risk signal, the Saturday task's FactSet step) and the files `revenue.py`, `macro5.py`, `factset/`, `gold/gold_usd.py` (removed on 14 December 2026, Q-36) and `data/events.json`. They are committed as delivered. Nothing in the trading rules changed, and none of the new files is used by the backtest or the tracker yet. (Since 14 December 2026 the tracker reads the FactSet estimates through the new `revenue_estimates.py`, as context only; see Q-34.)

### Q-32 `macro5.py` applies the revenue caps that D16 rejects. ANSWERED 15 December 2026: caps removed
- **Owner's ruling (15 Dec 2026):** `macro5.py` no longer applies revenue caps. Its `rev` argument is ignored, as D16 requires. Recorded in spec Amendment 4.
- **Built 15 December 2026:** in `level_row` the two caps (contracting gives ORANGE, weakening gives YELLOW) and the revenue condition for DARK GREEN are removed. `rev` is still accepted and is ignored; a comment cites D16. Test: `test_macro5_ignores_revenue` in `tests/test_context.py` (the level function only). The script part of the file still does not run in this repository (Q-33) and was not touched.
- **The text below is the card as it stood before the ruling.**
- **Spec (D16, section 5.4):** do not use revenue to cap the macro gauge; the draft caps (contracting gives ORANGE, weakening gives YELLOW) were tested and rejected.
- **Code:** `macro5.py` still has those caps in `level_row` (the `rev` argument), plus a revenue condition for DARK GREEN.
- **Default:** the spec wins. The file is kept as delivered but is not wired in; the `rev` argument must stay unused.
- **Recommendation:** remove the revenue modifiers from `macro5.py` when it is rebuilt.

### Q-33 Is the five-level gauge part of the spec? ANSWERED 15 December 2026: the default is accepted
- **Owner's ruling (15 Dec 2026):** the default is accepted. The five-level gauge is context only and is not shown by the tracker.
- **Spec section 5.3** describes a three-level gauge (RED, AMBER, GREEN). `macro5.py` is a five-level one (DARK GREEN to RED) and the spec does not mention it.
- `macro5.py` also reads `/tmp/USREC.csv` and old `data.py` loaders, so it does not run in this repository as it stands.
- **Default:** context only, not shown by the tracker. Owner to say whether it replaces the three-level gauge, sits beside it, or was an experiment.

### Q-34 `revenue_raised` in the tracker's score: built; the owner chose 12 weeks (14 December 2026)
- **Owner's wording (15 Dec 2026):** the revenue look-back is 12 weeks: the report dated 84 days earlier, or the nearest earlier report within 14 days if that one is missing.
- **Checked against the built rule on 15 December 2026: no code change.** The built rule is the same window (84 to 98 days back) with the same order (the nearest report first). Of the 277 readings with a known change, 240 compare with the report 84 days back, 27 with the one 91 days back and 10 with the one 98 days back. Two details of the built rule go beyond the wording:
  - Days are counted between the Fridays of the two weeks, because 27 of the 381 reports are dated on a Thursday or a Wednesday. Counted on the plain report dates, 2 readings would be unknown (1 April 2021 and 2 April 2026; both are on under the built rule) and 13 would compare with a different report. No reading known under both would change its `revenue_raised`.
  - A report that leaves out the year is passed over like a missing one. That is the case in 5 readings.
  - **Owner to confirm (review finding F7).** These two details come from Amendment 3 (14 December). They are not in the wording of 15 December. Read without them, 7 of the 277 known readings would be unknown (2 and 5). The code was left as Amendment 3 says.
  - Scratch script `q34.py` (see `STATE.md` for the folder), run on `data/factset/estimates.csv`.
- **Since 15 December 2026 (card Q-38)** `revenue_raised` is reported separately and is not in the score that D11 is judged on. Where this card says "the score", read "the second figure of x/7 (y/8)".
- **Spec section 5.1:** the top-risk score is 0 to 8, with `revenue_raised` (FactSet next-year revenue estimate up 0.25 points or more over 13 weeks). Since Amendment 3 of 14 December 2026 this reads 12 weeks.
- **Was:** `toprisk.py` and `weekly_watch.py` counted 7 signals, and section 7 had the Saturday task read the FactSet report by hand. The host could not be reached.
- **Built 14 December 2026** (the owner allowed `advantage.factset.com`), reviewed and fixed the same day:
  - `revenue_estimates.py` reads the weekly PDF, keeps `data/factset/estimates.csv` and `missing.csv`, and computes the reading of section 5.4. `python fetch_data.py --factset` adds the weeks that are not on disk.
  - History: 432 weeks from 7 September 2018 to 11 December 2026. 381 reports read, 48 weeks with no report on the host, 3 reports without a usable sentence. Two text extractors (pypdf, pdftotext) agree on all 381.
  - The tracker's `top_risk` now has the eighth signal, the reading (`top_risk.revenue`) and the number of signals that could be evaluated. A missing, unreadable or old file is a warning and the signal is `null`. The target never depends on it (tests in `tests/test_context.py` and `tests/test_tracker.py`).
  - `toprisk.py` counts the signal from 30 November 2018, the first day it can be computed (7 December 2018 with the old 13-week rule). Before that day the score has 7 signals and the signal is unvalidated. `--no-revenue` gives the 7-signal study of spec section 8.
  - Reading at the 11 December 2026 close (`python revenue_estimates.py --as-of 2026-12-11`, 15 December): CY 2027 revenue +10.0%, 9.1% on 18 September, +0.9 points, "Raised 0.25-1 pt", earnings +16.3%. This is the spec's reading. The spec names 11 September as the earlier report; that is 13 weeks back and also gave 9.1%. `revenue_raised` is on; the score is 0 because SPY is not within 5% of its high.
- **Decided by the owner on 14 December 2026: "Move to 12 weeks".** Built on 15 December 2026. Spec Amendment 3 records it.
  - Before: the spec's text said 13 weeks and the signal followed it (the nearest report 91 to 105 days back). The table printed in spec 5.4 had been made with 84 to 98 days. The card asked which of the two should stand.
  - **Taken from the script behind the printed table (this is the 12-week rule):** the window. Each report date is moved to the Friday of its week. The earlier report is the nearest one that gives the year and is 84 to 98 days back (12, 13 or 14 weeks). The move to Friday was already in the code. It is part of the rule: counting plain days between the report dates gives 18, 60, 78, 56 and 52 weeks, not the printed counts (scratch script `exp.py`, 15 December 2026; not in the repository).
  - **Left out (habits of that script, not the rule):**
    - Its readings of three reports: 29 April 2022 not read, 9 September 2022 read as CY 2022 = 10.8, 15 December 2022 not found. The repository keeps its own readings.
    - The reading follows the report's own latest year even when that steps back. That turned the signal on from the wrong year on 2 July 2026. The rule "the year never steps back" stays. It makes 5 readings unknown.
    - Exactly −1.0 counted as "Cut > 1 pt". The row names say −1.0 belongs to "Cut 0.25 to 1 pt", so the repository's edges stay. Two readings sit on that edge (6 January and 10 February 2023). This moves rows of the table only. `revenue_raised` reads the 0.25 line and nothing else.
  - **Kept as built:** unknown is never zero, the 13-day age limit, and no row when two files for one date disagree.
  - **Evidence** (`tests/test_revenue_estimates.py`, the test with "table_printed_in_the_spec" in its name, run 15 December 2026 on `data/factset/estimates.csv` and `data/SPY.csv`): with the owner's three readings, the 84-to-98-day window and the two habits, the week counts (18, 59, 79, 56, 54), the drawdown shares (0%, 15%, 20%, 32%, 24%) and the "since mid-2021" figures (34 weeks, −0.4%, 38%) of the printed table come out. Three of the five mean returns match. Two come out 0.1 higher than printed: +16.3% against +16.2%, and +4.0% against +3.9%. An earlier note on this card said "exactly"; that was not reproduced for those two figures. With 91 to 105 days the same data give 20, 55, 76, 52 and 57 weeks.
  - **Effect on the signal's history** (scratch script `nearhigh12.py`, 15 December 2026; not in the repository): 277 of 381 reports now have a known change, against 271 with 13 weeks. Of the 269 reports known under both rules, `revenue_raised` differs on 3 (29 October 2021, 26 May 2023, 5 September 2025). It is on in 125 reports, against 122.
  - Today's reading is the same either way (9.1% on both 11 and 18 September 2026).
  - **Output names:** `rev13` is now `rev12` and `revenue_growth_13w_earlier` is now `revenue_growth_12w_earlier` (in the tracker: `rev12_pts` and `revenue_growth_12w_earlier_pct`). Every reader in the repository and every test was updated. The Saturday task's prompt is outside the repository (Q-22); if it names the old keys it must be changed by the owner.
- **The 5.4 table with the signal's rule** (`python revenue_estimates.py --backtest`, 15 December 2026; SPY price closes, 126 sessions from the first close after the report):

| REV12 | Weeks: built / spec | SPY next 26w: built / spec | P(10% drawdown): built / spec |
| --- | --- | --- | --- |
| Cut > 1 pt | 17 / 18 | +16.7% / +16.2% | 0% / 0% |
| Cut 0.25 to 1 pt | 58 / 59 | +10.6% / +11.0% | 16% / 15% |
| Flat (±0.25) | 77 / 79 | +8.4% / +8.3% | 19% / 20% |
| Raised 0.25 to 1 pt | 57 / 56 | +5.1% / +5.1% | 32% / 32% |
| Raised > 1 pt | 54 / 54 | +3.8% / +3.9% | 26% / 24% |
| Raised > 1 pt, since mid-2021 | 34 / not printed | −0.7% / −0.4% | 41% / 38% |

  - 381 reports, 263 readings in the table (spec: 380 and 266). The order of the rows is the same. Nothing was tuned.
  - Of the 381 reports, 277 have a known change. 85 are unknown because no report in the window gives the year (a new calendar year, and once a report that leaves the year out), 14 because no report sits 12 to 14 weeks back (the first 12 weeks, 17 November 2022 and 17 November 2023), and 5 because the report leaves out the year.
  - With the script's two habits on the repository's data (`--backtest --spec-rule`) the rows are 19 / 59 / 78 / 57 / 54 weeks and +16.1 / +11.0 / +8.4 / +5.1 / +3.8%. The differences from the printed table are the three reports named above.
  - The old 13-week table (`--backtest --13-weeks`): 20 / 54 / 75 / 52 / 57 weeks and +16.0 / +10.3 / +8.4 / +5.9 / +3.5%, 258 readings.
- **Choices made here that the spec does not fix (owner to confirm):**
  - **12 weeks earlier:** dates are moved to the Friday of their week. The earlier report is the nearest one 84 to 98 days before (12, 13 or 14 weeks) that gives the year. No such report: unknown.
  - **New calendar year:** for about 12 weeks after the report first shows a new latest year, the change is unknown, not zero.
  - **The year never steps back.** Five reports give only the current year (3 July 2024, 4 April, 6 June and 3 July 2025, 2 July 2026). Read on that year, the report of 2 July 2026 gave +2.0 points and turned the signal on, while the weeks before and after (CY 2027) were unknown. Now such a week has no reading: the change is unknown and the reason names the year left out. The rule looks back 8 weeks and uses only earlier reports.
  - **A report that lacks the year is passed over in the comparison.** If the report 12 weeks back is one of those five, the next older report inside 84 to 98 days is used. This settles 5 readings (27 September 2024, 27 June, 29 August and 26 September 2025, 25 September 2026). One stays unknown: 4 October 2024, where no other report in the window gives the year. (Scratch check on `weekly_readings`, 15 December 2026.)
  - **Knowledge time:** a report dated D counts from the close of D. All 256 reports with a same-day Last-Modified header were posted between 14:55 and 19:28 GMT, before the close. 102 older files were re-uploaded on 11 December 2020, so their header says nothing. Not a proof, but no case against it was found.
  - **Staleness:** the signal is unknown when the newest report is more than 13 days old (was 10). One week without a report never makes it unknown, on any day; two weeks do. FactSet skips two or three weeks every August, so the signal will be unknown for a week or two then. With 10 days, 73 trading days in the history were unknown on the Tuesday to Thursday after a single skipped week.
  - **Two files for one date:** after a hit the reader also asks for the next letter of that date. Different numbers are listed as a conflict and give no row. No conflict exists today.
  - **`complacent` is now `null`, not `false`, when the Cboe data is missing**, so that "out of how many" is true. This changes one value in the tracker output.
- **Found on the way:**
  - The report of 9 September 2022 has two different "CY 2022" sentences (one is a typo for 2023). It is left out, not guessed. The reports of 7 June and 12 July 2024 have no commentary ("technical issue" note). None of the three has a second file.
  - The report of the week of 16 December 2022 is on the host only as `EarningsInsight_121522B.pdf` and `...C.pdf` (same numbers). The first build tried no letter and "A" only and listed the week as "no report". It is now read: CY 2023 revenue 3.3%, a cut of 1.2 points against 16 September 2022. This also settles 31 March 2023 (cut of 1.3).
  - A review on 14 December found that 83 of the 361 reports without a letter also have an "A" file, usually posted later (median 32 minutes, up to 68 hours), with the same sentence values in all 83. Four of them were checked again here and exist.
  - `fetch_data.py --refresh` used to make the FactSet step ask for every old gap again. The first five were still missing, the step called that a refusal, and the new report was never added. `--refresh` now leaves old weeks alone, `--factset-recheck` asks for them, and known gaps do not count as a refusal.
  - Near a 52-week high since 30 November 2018, days with `revenue_raised` on were followed by a 10% fall within six months less often (15% of 370 days) than the other days (25% of 911). The 5.4 table is over all weeks, not only near highs. So the signal's use as a top-risk signal is not supported by this sample. (Computed on 15 December 2026 with the 12-week rule, from the backtest's SPY series and `toprisk.revenue_column`, in the scratch script `nearhigh12.py`; the full `toprisk.py` run still needs the Cboe file. With the 13-week rule the card said 14% of 379 and 24% of 928.)
- **Still open:**
  - The spec's body still says 13 weeks in D16, 5.1 and 5.4, and its 5.4 table is the printed one. Amendment 3 says how to read them. Owner to say whether the body should be rewritten.
  - No history before September 2018, so the 2007 to 2018 tops cannot test the signal (spec checklist, last item).
  - Section 7 step 5 still tells the Saturday task to read the report by hand. It can now be "run `python fetch_data.py --vintage --factset` first and copy `top_risk.revenue` into the Notes". The task's prompt is outside the repository (Q-22).
  - 48 weeks have no file under the names tried (Friday back to Monday, with no letter and with "A", "B", "C"). Most are holiday weeks and August. A review also tried the following Monday, a "-1" ending and four other name forms for them and found nothing.
  - The 380 reports downloaded in the first build were not downloaded again to record their second file. That would be 361 requests. The review found no difference in any of them.
  - `toprisk.py` still needs the Cboe history file (Q-21) to run to the end.
- **Recommendation:** keep the signal as coded and as context only. Confirm the other choices or name others.

### Q-35 Two revenue sources that measure different things. ANSWERED 15 December 2026: the default is accepted
- **Owner's ruling (15 Dec 2026):** the default is accepted. FactSet is the signal. The Alpha Vantage top-20 figure never feeds the score, and the tracker does not print it.
- `revenue.py` sums Alpha Vantage estimates for the 20 largest companies (19 after one exclusion). The spec calls this a concentration cross-check only. Section 5.4 and the top-risk signal use FactSet's whole-index figure.
- `revenue.py` reads its key from `AV_KEY` or `~/.secrets/av_key`; no key is in the repository.
- **Default:** FactSet is the signal; the Alpha Vantage figure is reported beside it and never feeds the score.
- **Built 14 December 2026:** the FactSet figure is now read by code (`revenue_estimates.py`, card Q-34) and is the only revenue input of the tracker. `revenue.py` is not wired in and was not run: it needs a key and a host that are not set up here.
- **Still open:** whether the tracker should print the Alpha Vantage cross-check at all. Until the owner says so it does not.
- Also unchanged: `factset/dl.py`, `parse.py` and `bt.py` are the owner's scripts with fixed paths. They are kept as delivered and nothing imports them. (`macro5.py` lost its revenue caps on 15 December 2026, Q-32.)

### Q-36 `gold/gold_usd.py` is not in the spec. ANSWERED 14 December 2026: removed
- **Owner's decision (14 Dec 2026):** "gold is superflous for this engine remove it".
- **Done:** `gold/gold_usd.py` and the `gold/` folder are deleted. Nothing imported the script, so no result changes. Other uses of the word in the repository (for example the GLD ticker in the legacy engine) are not part of this card and were left.

### Q-37 Spec section 6 and the "known gap" predate Amendment 1. ANSWERED 15 December 2026: the default is accepted
- **Owner's ruling (15 Dec 2026):** the default is accepted. The body of the spec is left as written and the amendments carry the restated numbers. This fits Q-07: the spec is frozen as version 1.0.
- The `seedv3` spec still shows 15.8% and −20.7% and the $94,998 paper value, and says the live script uses "the latest revised FRED data".
- This branch ran on point-in-time NFCI (Amendment 1): 15.25% and −22.87%, paper replay $100,662, and the tracker no longer reads revised NFCI for recent dates.
- Since Amendment 2 (14 December 2026) it runs on WSHOSHO, price closes for the signals and Sahm publication days: 14.82% and −22.16%, paper replay $99,437.
- **Default:** the body of the spec is left as the owner wrote it; Amendments 1 and 2 at the top carry the restated numbers.
- **Recommendation:** fold both amendments into sections 6 and 7 in the owner's next spec revision, together with the owner's decision on the Phase 5 verdict (Q-27: no blanket cap).

### Q-38 Top-risk score: is 3 still the right threshold with 8 signals? ANSWERED 15 December 2026: 3 of the 7 original signals
- **Owner's ruling (15 Dec 2026):** the "3 or more" warning (the D11 judgment prompt) is judged on the original 7 signals. `revenue_raised` is reported separately. The score is shown as "x/7 (y/8)". The 8th signal joins the threshold only after it has been through the 2005 to 2026 event study. Recorded in spec Amendment 4.
- **Built 15 December 2026:**
  - `weekly_watch.py`: `top_risk.score` counts the 7 original signals and `d11_judgment_prompt` is judged on it. `top_risk.signals` holds those 7. `top_risk.revenue_raised` is a field of its own. `top_risk.score_of_8` adds it. `top_risk.score_text` reads "x/7 (y/8)".
  - **A signal that could not be evaluated** counts as off. The denominators stay 7 and 8, and the text names what was left out, for example "0/7 (0/8); not evaluated and counted as off: complacent". `signals_evaluated` says how many of the 7 were evaluated.
  - **Side effect, for the owner (review finding F8).** Counting an unevaluated signal as off is a choice made here, not part of the ruling. Without the Cboe file `complacent` is never evaluated, so the first figure is a lower bound and a prompt can be missed. In the 320-session replay (no Cboe file), 11 days that prompted before on 3 of 8 no longer prompt: 27, 28, 29 and 30 January, 2, 5 and 9 February, and 21 to 24 September 2026. Each reads "2/7 (3/8); not evaluated and counted as off: complacent". The target (200%) and the order are the same before and after on all 11. Phase 6 (Q-21, Cboe history) closes the gap. `SATURDAY_TASK_PROMPT.md` must tell the reader to look at "not evaluated" when the first figure is 2.
  - `toprisk.py` and `paper.py` count the same way (`score_of_7`, `score_of_8`, `score_text`). The rule tests of `toprisk.py` use the 7-signal score. Neither script was run to the end: the Cboe history is not in `data/` (Q-21).
  - Tests: a whole tracker run with 2 of 7 and 3 of 8 gives a score of 2 and no prompt (`tests/test_context.py`); 3 of 7 gives the prompt with or without `revenue_raised`; the target and the order are the same in every case (`tests/test_tracker.py`).
- **Changed output fields:** `top_risk.signals` no longer has `revenue_raised`; it moved to `top_risk.revenue_raised`. `signals_evaluated` and `signals_not_evaluated` now cover the 7. New: `score_of_8`, `signals_judged`. A reader of the old fields must be changed (the Saturday task's prompt, Q-22).
- **At the 11 December 2026 close:** "0/7 (0/8)". SPY is not within 5% of its high, so both figures are 0. `revenue_raised` is on. The target is 100% and there is no prompt, as before.
- **Not done:** `revenue_raised` has not been through the 2005 to 2026 event study. Its history starts in September 2018, so that study cannot be run on the data on file.
- **The text below is the card as it stood before the ruling.**
- **Why it is open:** spec D11 makes a score of 3 or more a judgment prompt. The event study behind it counted 7 signals. Since 14 December 2026 the score counts 8: `revenue_raised` (FactSet, card Q-34) was added.
- **Effect:** with one more signal that can be on, a score of 3 is easier to reach than in the 7-signal study. How much easier has not been measured: `toprisk.py` cannot run here without the Cboe history (Q-21), and `revenue_raised` exists only from September 2018.
- **Also open (review finding R-7):** in `toprisk.py` the score's own price signals (near the 52-week high, vol_w_price, breadth, narrow) still read dividend-adjusted closes. The tracker's score reads price closes for the first three. This is context, not a rule input, and Amendment 2 did not change it. It could not be measured here for the same reason: `toprisk.py` cannot run without the Cboe history.
- **Default:** the threshold stays at 3 and the score counts all 8 signals. The tracker's prompt (`d11_judgment_prompt`, Q-27) uses that.
- **Owner to confirm:** keep 3 of 8, or count the prompt on the 7 signals of the study, or raise the threshold.

### Q-39 Stale-data protocol: two places that are not "zero today". ANSWERED 15 December 2026: NFCI 5 days and carried up to 12; reverse repo 1. Count RULED 17 December 2026: from the value's week
- **Owner's ruling (17 Dec 2026):** "Count from value week". The 12 calendar days are counted from the Friday of the week the value describes to the last close, as `weekly_watch.nfci_carry` already did. Recorded in spec Amendment 6. No code change.
- **Owner's ruling (15 Dec 2026):** keep the NFCI publication lag at 5 days, but carry the last published value forward for up to 12 calendar days instead of returning "no signal". The NFCI is released on Wednesdays (Thursday after a holiday). Reverse repo: keep the limit of 1 day, carried forward. Recorded in spec Amendment 4.
- **Built 15 December 2026** (`weekly_watch.py`, `docs/STALE-DATA-PROTOCOL.md`):
  - The release in force is the newest release in the file dated on or before the last close. When it lacks the week that is due (Friday 5 days or more before the last close), its value is carried and the signal is printed, as long as the last week in that release ended at most 12 calendar days before the last close. Past 12 days: no signal.
  - **The count (review finding F1). RULED 17 December 2026: "Count from value week"** (spec Amendment 6). The 12 days are counted from the Friday of the week the value describes to the last close. That is the count built on 15 December: 12 is the 5 days of lag plus one week, and only the close of a Wednesday before a Thursday release is carried. The other reading, from the release date, would have allowed 9 closes more (below); it is not the rule. No code changed. (Before the ruling: the first build of 15 December used the release-date count and wrote it down as the ruling; that was corrected the same day, and the owner was asked.)
  - The output says so: one warning line that starts with "NFCI carried forward", and the field `data_checks.nfci_carried_forward` in every run. When a newer release dated after the last close is already in the file, the warning and the field `newer_release_on_file` say so (review finding F2).
  - The download-age check of a live run is unchanged.
- **Measured 15 December 2026:**
  - Release weekdays in `data/vintage/NFCI.csv`: 808 releases, 691 on a Wednesday and 117 on a Thursday. 116 of the 117 Thursday releases are in a week with a federal holiday from Monday to Wednesday. The other is 6 January 2022 (the holiday was the Friday before). Two Wednesday releases came in such a week (6 July 2011, 5 December 2018). So the data fit "Wednesday, Thursday after a holiday" with three exceptions. The rule in the code reads the file's dates only.
  - Replay of the whole tracker at the close of each of the last 320 sessions: see `STATE.md` for the result (0 no-signal runs; the 8 Wednesday closes carry the release of the Wednesday before, whose last week is 12 days old).
  - Every close since the first release (3,911 closes): 126 carry a value. 110 print a signal: all are Wednesdays with a value 12 days old. 16 give no signal: 1 to 6 November 2012, 2 to 7 January 2020 and 22 December 2022 to 4 January 2023, the three weeks the Chicago Fed skipped. Counted from the release date, 9 of the 16 would print a signal: 1, 2 and 5 November 2012, 2, 3, 6 and 7 January 2020, 22 and 23 December 2022.
- **Reverse repo, confirmed in the code:** `MAX_MISSED["RRPONTSYD"]` is 1. Blank rows are dropped when the file is read and `strategy.asof` carries the last value forward. Zero is used only before the series starts. No code change.
- **Cost of the ruling (review finding F3):** the tracker cannot tell "not published yet" from "missing from the file". For the close of a Wednesday, a vintage file that lacks that Wednesday's release passes with the warning, in a replay and in a live run with a fresh manifest (status `ok`). The finance flag can be wrong for that one close. It stopped before. From the Thursday close on it stops again. Simulated on 15 December 2026 with the release of 18 November 2026 removed: the flag was on where the full file gives off; the target was 0% in both.
- **The text below is the card as it stood before the ruling.**
- **Why it is open:** the owner asked for a strict protocol (Q-19). Every limit is zero except the two below. Both are kept because real data shows that zero would stop the tracker on a normal day. Evidence and commands: `docs/STALE-DATA-PROTOCOL.md`.
- **RRPONTSYD, limit 1.** Since 23 September 2013 the series has no value on 7 of 3,296 Fed business days that no holiday explains: the Thursday before Good Friday in each year from 2014 to 2019, and 4 December 2018. With a limit of 0 the tracker would have stopped at the next close after each. None is later than April 2019.
- **NFCI as published: asked for after 5 days (the strict value), or after 6?** 117 of the 808 releases on file came on a Thursday. With 5 days the tracker stops at the close of a Wednesday before a Thursday release: 8 of the last 320 closes. A run on the next day passes, and a Saturday run is not affected. With 6 days there is no such stop, but a mid-week run can read last week's release when this week's is already out; in a live run only the download-age check stands against that, and a replay has nothing. The build of 14 December 2026 used 6. It was put back to 5 on 15 December 2026, because 5 is the default the owner has on card Q-25 and no decision changed it.
- **Also not zero, by design:** the regime gauge series (context) keep their earlier limits (daily 1, monthly 1), and an old regime series still stops the signal.
- **Default:** RRPONTSYD 1, NFCI 5 days.
- **Owner to confirm:** accept both, or set RRPONTSYD to 0 and accept the stops, or let the NFCI check wait 6 days.

## Answered by the spec (no longer open)

| Earlier question | Answer taken from the spec |
| --- | --- |
| 2× on zero-flag days? | Yes, 200% (D5). Now the code default. |
| Volatility exit? | Yes (D6). Now the code default. |
| Liquidity gate definition | Core liquidity: WSHOSHO − TGA − reverse repo (D8). |
| Is real money following this? | No: paper run of $100,000 (status line, D14). |
| Benchmark | SPY total return (D14). |
| Context indicators | Top-risk, hedging, regime gauge, decline statistics and positioning are reported only and never change the target (D11, D12). |
| Sector rotation and the other rejected ideas | Not to be rebuilt without new evidence (section 8). |
| Q-25: point-in-time NFCI as the rule's input? | Yes: Amendment 1 of 13 December 2026. |
| Q-17: "first-release data where available" | Resolved by Amendment 1 for the NFCI from 25 May 2011. |

## Answered by the owner on 14 December 2026

| Card | Owner's decision | Built | Measured effect |
| --- | --- | --- | --- |
| Q-01 | WSHOSHO for everything | Default of `strategy.Params`; WALCL only as a named comparison (Amendment 2) | Alone: 15.13%/yr, −22.87%, 30 fires. Target differs on 11 sessions |
| Q-08 | As coded | Nothing. 41 days at the floor stays | None |
| Q-09 | Migrate to the tracker's basis | Signals on price closes in the backtest; returns stay total-return (Amendment 2) | Alone: 14.86%/yr, −22.16%, 28 fires. Target differs on 139 sessions |
| Q-13 | Follow Sahm publication dates | Publication days from ALFRED and the jobs-report days, in the backtest and the tracker (Amendment 2) | No target changes. 15.25%/yr and −22.87% alone |
| Q-19 | Strict stale-data protocol | `docs/STALE-DATA-PROTOCOL.md`; zero tolerance, frozen-feed and download-age checks; `--allow-stale` removed | Tracker target at the 11 Dec close unchanged (100%). 320-session replay: 8 no-signal runs at a Wednesday close before a Thursday NFCI release, 0 on the runs before a weekend or holiday |
| Q-27 | No blanket cap; 130% only as the D11 judgment prompt | `d11_judgment_prompt` in the tracker output; dated note on the verdict | None. The prompt is absent today (target 100%) |
| Q-36 | Remove the gold script | `gold/` deleted | None |

## Answered by the owner on 15 December 2026

Relayed by the owner from their planning agent; the owner then said "Build from the note". Headline after this work: unchanged, 14.82%/yr and −22.16% (`python report.py`, 15 December 2026).

| Card | Owner's ruling | Built | Measured effect |
| --- | --- | --- | --- |
| Q-05 | The clean live track record starts 14 December 2026; earlier rows stay labelled replay | Nothing new; spec Amendment 4 | None |
| Q-06 | A new re-entry may fire while the volatility exit is on; as coded | Nothing; spec Amendment 4 | None |
| Q-07 | The spec is frozen as version 1.0; changes are numbered amendments; hand overrides are logged | Spec Amendment 4. The ledger is Phase 6 | None |
| Q-10, Q-11, Q-14, Q-16, Q-18 | The defaults are accepted | Nothing | None |
| Q-24 | Default accepted: QE is WSHOSHO, all types summed, when settled | Nothing | None |
| Q-28 | Recommendation accepted: no ruling on the December results; fix the three wordings before the first review | `phases/05-CRITERIA-NEXT-REVIEW.md` (a proposal) and a dated note on the verdict | None. The December verdict is not re-judged |
| Q-29 | Default accepted: C10 passes as worded; the 1987 replay is reported beside it | Nothing | None |
| Q-30 | Dropped | Nothing | None |
| Q-31 | No paid dividend source. Flag every test or result that starts before 1999 | Flag printed by `robust_history.py` and `robust_tail.py` and in their results files | No number changed |
| Q-32 | `macro5.py` no longer applies revenue caps; `rev` is ignored | Caps removed from `level_row`; one test | None on the tracker or the backtest (the file is not wired in) |
| Q-33 | Default accepted: the five-level gauge is context only, not shown | Nothing | None |
| Q-34 | Wording: the report 84 days earlier, or the nearest earlier report within 14 days | Nothing: the window is the same. Two details of Amendment 3 are not in the wording (Friday alignment; a report without the year is passed over). Read without them 7 of 277 readings would be unknown; no `revenue_raised` changes. Left as Amendment 3 says; the owner is asked to confirm | None |
| Q-35 | Default accepted: FactSet is the only revenue input | Nothing | None |
| Q-37 | Default accepted: the body of the spec stays as written | Nothing | None |
| Q-38 | The D11 prompt is judged on the 7 original signals; `revenue_raised` is reported separately; "x/7 (y/8)" | `weekly_watch.py`, `toprisk.py`, `paper.py` | Tracker at the 11 December close: target 100%, order none, as before. Score text "0/7 (0/8)" |
| Q-39 | NFCI: lag 5 days, last value carried for up to 12 calendar days. Reverse repo: limit 1, carried forward | `weekly_watch.py`, `docs/STALE-DATA-PROTOCOL.md` | 320-session replay: 0 no-signal runs (8 before); the 8 carried values are 12 days old. The 12 days are counted from the week's Friday: ruled by the owner on 17 December 2026 ("Count from value week", spec Amendment 6) |
| Q-22 | The Saturday task's instructions live in the repository as `SATURDAY_TASK_PROMPT.md` | Built 15 December 2026 (Phase 6), with `DAILY_TASK_PROMPT.md`. The task in the owner's account is not switched yet | None on the numbers |
| Q-02 | First ruling of 15 December: backtest the two decisions of 13 December first. Second ruling, later that day, after the numbers: "Adopt A and B" | Backtest in `phases/Q-02-REENTRY-DECISIONS.md` (`q02_reentry.py`). Then spec Amendment 5: A and B are the default of `strategy.py`; `--before-amendment-5` gives the rule before | 14.82% to 14.83% a year, −22.16% unchanged, fires 34 to 32, target differs on 4 sessions. Tracker at the 11 December close unchanged |
| Q-04 | Taxable corporate account, not an RRSP: margin allowed, gains taxed in the corporation. Rates, commissions and currency follow later | Card text | Still open |

All three Amendment 2 inputs together: 14.82%/yr, volatility 17.11%, Sharpe above cash 0.78, worst drawdown −22.16%, 34 fires, 20 cancels (`python report.py`). Realistic margin account: 13.23%/yr and −22.63% (`python honest.py`). Paper replay, 1 June to 11 December 2026: $99,437.

Since Amendment 5 (15 December 2026) the line above prints with `python report.py --before-amendment-5`. `python report.py` now gives 14.83%/yr, volatility 17.11%, Sharpe above cash 0.78, worst drawdown −22.16%, 32 fires, 18 cancels. Realistic margin account: 13.23%/yr and −22.63% (`python q02_reentry.py`, row "A + B"). Paper replay: $99,437, unchanged.
