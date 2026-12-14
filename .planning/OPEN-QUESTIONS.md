# Open questions and grey areas

Updated 14 December 2026. The master spec (`TRADING_ENGINE_MASTER_SPEC.md`) is followed wherever it gives an answer. Each card below is a point where the spec is silent, contradicts itself, contradicts the code, or contradicts something the owner said on 13 December. Until a card is answered, the **default** listed on it applies.

Measured figures come from the repo code on data downloaded 13 December 2026 (2005 to 11 Dec 2026). Unless a card says otherwise, they were measured before Amendment 1, on the baseline of that time (revised NFCI): 15.83%/yr, worst drawdown −20.68%.

**Amendment 1 (13 December 2026, card Q-25):** the baseline now reads the NFCI as published at the time. Same period: 15.25%/yr, worst drawdown −22.87%. The "effect" figures on the other cards have not been measured again on the new baseline.

## A. Needs the owner: changes results or the live position

### Q-01 Fed easing: which balance-sheet series?
- **Spec:** section 4.5 and D8 say securities held outright (WSHOSHO). The section 6 results and the $94,998 paper figure only reproduce with total assets (WALCL), which is what `v_bottom.py:30` uses. The tracker uses WSHOSHO.
- **Effect:** WSHOSHO gives 15.59%/yr and −21.96%, with 30 re-entries, not 26. The gap is in 2009 and 2023. No difference since June 2026.
- **Default:** backtest stays on WALCL so the spec's numbers reproduce; tracker stays on WSHOSHO. This means backtest and tracker run different rules.
- **Recommendation:** WSHOSHO everywhere, and restate section 6.

### Q-02 Re-entry rules: the spec's pseudo-code or the owner's two decisions of 13 December?
- **Owner said:** no re-entry on the day a new 20-day low cancels one; a re-entry fires only from a cut position (exposure below 100%).
- **Spec:** section 4.7 has neither condition. After a cancel the same day can fire again, and a fire needs only two or more flags.
- **Effect:** none in history with WALCL. With WSHOSHO the same-day re-fire happens three times (23 Feb, 27 Feb and 2 Mar 2009); blocking it gives 15.63%/yr and −21.39%. The cut-position rule has never mattered in history but could live: a fire at 100% would block cuts and the volatility exit for 41 days.
- **Default:** the spec's pseudo-code, as coded. The two decisions are parked, not applied.

### Q-03 Who acts on the signal each day?
- **Spec:** D13 and section 4.8 trade at the close after every signal (about 25 changes a year, 19 in the six-month paper run). D15 and section 7 run the tracker once a week, on Saturday.
- **Owner said (13 Dec):** the signal is acted on daily and the weekly report is a recap.
- **Gap:** nothing in the repo or the spec runs daily. A Saturday-only check acts up to four sessions late on most changes, and at 200% that delay is the largest unmodelled risk.
- **Measured 13 Dec 2026:** acting one session late gives 16.11%/yr with a −22.70% drawdown; acting only on the week's last session gives 17.06% and −24.35%; five sessions late 15.67% and −24.95%. Delay deepens drawdowns by 2 to 4 points; it does not reduce the long-run return in this sample.
- **Measured in Phase 5 (14 Dec 2026, current baseline, `phases/05-params.md` section 3):** one session late gives 15.51%/yr and −24.92% on the spec account. The whole-period gain from delay is not uniform: one session late is worse than on time in 2005 to 2009 (11.08% against 14.32%) and in 2020 to 2026 (19.16% against 21.35%). Do not read it as "waiting helps".
- **Default:** plan assumes a daily run will be built (Phase 6). Until then the results describe a process that is not being operated.

### Q-04 Account, instrument and currency
- **Spec:** section 2 allows a 2× daily ETF (SSO or HSU) in an RRSP or TFSA, or margin in a taxable account, and lists Canadian-listed funds. The owner said "margin" on 13 December.
- **Gap:** every figure is a USD margin model at fed funds + 1.5%. Not modelled: a daily-reset 2× ETF (fees, path dependence), how 50% and 100% are held alongside it, CAD/USD moves in unhedged funds, CAD cash rates, dividend withholding. The paper account's currency is not stated.
- **Measured:** margin at fed funds + 3% gives 15.31%/yr. With the margin loan left to drift between trades, leverage peaked at 2.16× (a margin call needs 4×).
- **Owner said (13 Dec, later):** margin account for now.
- **Measured:** a realistic margin account earns 14.25%/yr (cost 5 bp, margin at fed funds + 2.5%, 15% dividend withholding, cash at fed funds − 0.15%, drifting margin). Each extra basis point of trading cost takes about 0.22 points a year.
- **Still open:** the broker's actual margin rate and commissions, CAD or USD, and capital-gains tax.
- **Default:** USD margin model only.

### Q-05 Where does the track record start?
- **Spec:** "live paper run (2× rules) from 2026-06-01". D5 and D6 adopted 200% and the volatility exit on 13 December 2026.
- **Gap:** June to 11 December is a replay under rules chosen after seeing that period. Under the rules in force at the time the same period ends near $90,540, not $94,998.
- **Default:** follow the spec's $100,000 from 1 June, but label rows before 13 December as replay in the plan and reports. The clean test starts 14 December 2026.

### Q-06 Volatility exit and a fresh re-entry
- **Spec:** D6 says the exit "does not override an active re-entry". It does not say whether a new re-entry may fire while the exit is on.
- **Code:** it can. This is the current position: the exit was on from 30 November to 7 December, the re-entry fired on 30 November, and the target has been 100% since, where the exit alone would say 0%.
- **Related:** an exit at 0 or 1 flags cannot be lifted by a re-entry, because a fire needs two flags.
- **Default:** as coded.

### Q-07 Is the spec frozen?
- **Spec:** section 10 forbids new parameters or tuning on 2026 data. Section 9 lists seven open items that would change exposure, including "no 2× until the correction is over" and an intraday emergency cut. D11 lets a top-risk score of 3 or more prompt a hand-set 130%.
- **Gap:** the volatility exit added three parameters (10 days, 2×, 252 days) on 13 December with no robustness test. Hand-set exposure cannot be backtested or checked for parity.
- **Default:** this spec is treated as frozen version 1.0. Section 9 items stay open items and are tested on full history in Phase 5 before any adoption. Any hand override is logged in the ledger as an override.

### Q-24 What counts as "QE"?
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
  - **Which series for the recovery flag.** See Q-01: the spec text says holdings, the backtest uses total assets.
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
  - The vintage staleness limit is strict: the newest release must hold the week that is public 5 days after its Friday. In a holiday week the release comes on Thursday (117 of 808 releases), so a run on that Wednesday stops as stale. A Saturday run is not affected. A 6-day limit would let such a Wednesday run pass, but would also let a normal Wednesday-evening run pass with last week's release. Default: keep 5 days and fail closed.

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

### Q-27 Phase 5 verdict is "reduce": which cap on calm days?
- **Finding (14 Dec 2026, `phases/05-VERDICT.md`):** the pre-registered rule gives reduce, by one criterion. The criteria say "cap calm exposure at 130% or 100%" and do not say which.
- **Measured, realistic account, 3 Jan 2005 to 11 Dec 2026:**

| Calm exposure | Return per year | Sharpe above cash | Worst drawdown | A 20.47% day costs |
| --- | --- | --- | --- | --- |
| 200% (rule now) | 13.66% | 0.74 | −23.33% | 40.9% |
| 130% | 11.86% | 0.76 | −22.26% | 26.6% |
| 100% | 11.00% | 0.76 | −22.17% | 20.5% |

- **Effect today:** none. The target at the 11 December 2026 close is 100%. The cap matters on the first day with no flag on, when the tracker will print 200%.
- **Default:** code and tracker unchanged (200%), because only the owner changes a rule. The verdict stands as a recommendation until answered.
- **Recommendation:** 130%, as a dated Amendment 2 to the spec, before the next day with no flag on. It has the best Sharpe of the three and was the rule before D5. Until the amendment, treat any tracker order above 130% as needing the owner's sign-off.

### Q-28 Three wordings the criteria left open (they decide go against reduce)
- **Finding:** C2, C3 and C5 could not be measured as written, so each was counted as not a pass. A ruling that any one is a pass turns the verdict to go. The criteria file allows a change only by a dated note that says why.
- **C2, block length:** 84.0% to 94.1% over blocks of 10 to 252 sessions (2005 to 2026). It passes from block 63 on the spec account and from 126 on the realistic account; it is between the lines at 10 and 21.
- **C5, metric:** the real re-entry beats 99.6% of random dates on Sharpe and 99.9% on return, but 44.0% (spec) and 46.3% (realistic) on drawdown, which is under the fail line.
- **C3, "best point":** by Sharpe the baseline is best or tied on 12 of 33 parameters. By drawdown it is strictly best on 5 and tied on 13 (spec account; 4 and 14 on the realistic account), which is 18 of 33 and over half. Also open: the account, and three whole-number thresholds that 20% cannot move (one step on "recovery flags needed", 2 to 1, loses 55.3% of the lead on the realistic account).
- **Default:** no ruling; all three stay "not a pass" and the verdict stays reduce.
- **Recommendation:** leave them unruled. A ruling made after the results are seen is weaker than the lines it edits, and the weak post-2011 evidence and the 1987 replay point the same way as reduce. Fix all three wordings before the next review.

### Q-29 Does the October 1987 five-day window count in C10?
- **Finding:** C10 as worded reads SPY's record (from 1993): worst five-session loss 28.1%, pass. Replayed on the VFINX fund, the five sessions to 19 October 1987 cost 57.3% of the realistic account on dividend-adjusted NAV (the backtest's basis) and 49.3% on NAV as published. The rules were still at 200% on the crash day because both price rules first turned on at the close of 16 October.
- **Effect on the verdict:** none either way. The C10 fail line (a forced sale at 25% maintenance) is not triggered.
- **Default:** C10 is a pass as worded; the 1987 replay is reported beside it.
- **Recommendation:** treat it as the main reason to take the cap in Q-27, and do not ask for a rule change from one window.

### Q-30 The one section 9 candidate: "increases wait 5 closes"
- **Finding:** of 36 variants, one meets all three lines on both accounts: an increase in the target must persist 5 closes before it is traded (+0.059 Sharpe and +1.12 drawdown points on the spec account, 2005 to 2026).
- **Against it:** the spec says 2 to 3 closes, and those fail line 1 on the spec account. The flag-level form fails line 2. The gain is all in 2018 to 2026; in 2005 to 2017 it is worse. One hit in 36 can be chance.
- **Default:** not adopted; no further work.
- **Recommendation:** drop it. Revisit only if the live run shows whipsaw costs.

### Q-31 Dividend data: pay for a second source?
- **Finding:** see Q-26. Missing dividends are confirmed in SPY (1993 to 1995, December 2005, September 2012), QQQ (2000 to 2011) and RSP (September 2012). The effect on every lead measured is about 0.1 points a year or less, but it is an estimate.
- **Default:** keep the Twelve Data files; nothing corrected.
- **Recommendation:** get one independent total-return series for SPY (an Alpha Vantage key, as the spec's own build used, or an allowed host with S&P 500 total return) and re-run `report.py` and `robust_history.py` once.

## B. Wording gaps: small effect, default chosen

| ID | Grey area | Spec | Code | Measured effect | Default |
| --- | --- | --- | --- | --- | --- |
| Q-08 | Override length | "left = 40" | Fire day plus 40 days: 41 days at the floor | None between code and spec | 41 days, as coded |
| Q-09 | Price basis for trend, 20-day low, realized volatility | "SPY_close"; backtests use total returns, tracker uses price | Backtest: total-return closes. Tracker: raw closes | Price closes in the backtest: 15.58%/yr, −20.23%, 28 fires | Backtest as coded; tracker difference stays a known gap |
| Q-10 | Missing reverse-repo values | "A missing RRP value counts as 0" | Blanks are carried forward; only dates before the first value are 0 | Blank as 0: 15.68%/yr, liquidity flag flips on 87 days | As coded, until the spec says which blanks |
| Q-11 | Window calendar for VIX median and credit average | "FRED's full daily history" | Backtest rolls on trading days; tracker on FRED's rows | 5 to 7 days differ; 15.86%/yr at most | As coded |
| Q-12 | Tracker liquidity window | 63 trading days | **Fixed 13 Dec 2026:** tracker now counts 63 trading days, as the backtest does | Tracker target changed on 10 of the last 320 days; its own since-June figure went from $93,931 to $92,355 on a 320-bar window; today's target unchanged (100%); core liquidity reads +0.44%, not +0.37% | Done |
| Q-13 | Sahm publication lag | 36 days | 36 days | One day early in 21 of 262 months | Spec's 36 days |
| Q-14 | Zero-flag day during an override with the exit on | Floor is 100% | Floor is 100% | Identical in history | As coded |
| Q-15 | Top-risk "narrow" signal | RSP/SPY total-return ratio | **Fixed:** the tracker uses adjusted closes when the price files have them and reports which basis it used | Context only | Done |
| Q-16 | 130% rows of the results table | 13.3%/yr and −20.6% with the exit | 13.35%/yr and −20.32% | Within data-vendor noise | Note only |
| Q-17 | "First-release macro data where available" | Section 6 header | The six flags used no first-release data; NFCI was revised | **Measured 13 Dec 2026:** from the first vintage (May 2011) point-in-time NFCI gives 15.11%/yr and −22.87% against 15.92% and −18.16% | **Resolved 13 Dec 2026 by Q-25 (Amendment 1):** the finance flag now uses the NFCI as published from 25 May 2011. Still revised: NFCI before that date. The other five flags use series that are not re-estimated |
| Q-18 | One-day liquidity flip | Not covered | In the old tracker, core liquidity read −1.3% on 9 Dec 2026 on a weekday count and +0.1% on a trading-day count; the backtest shows a similar one-day dip on 10 Dec | No effect (re-entry active) | Tracker side explained by Q-12; backtest dip still to investigate |

## C. Not covered by the spec

- **Q-19 Stale or missing data.** The spec has no rule. **Built 13 Dec 2026:** the tracker now refuses to print a signal when an input is missing, behind by more than one session or release, implausible (close at or below zero, a one-day move over 25%, a FRED value outside a wide band), has gaps, or carries an unfinished bar dated today. Still open for the owner: the limits themselves (`MAX_MISSED`, `MAX_DAILY_MOVE`, `FRED_RANGE` in `weekly_watch.py`) are my choices, and a frozen feed that repeats the same close is not detected.
- **Q-20 Record keeping.** The spec carries dollar values forward from the doc's weekly log. Nothing stores the daily signal, target and fill. Default: add an append-only ledger in Phase 6; the doc log stays the owner's view.
- **Q-21 Cboe history.** **Built 13 Dec 2026:** `python fetch_data.py --cboe --cftc` downloads the put/call and positioning files; a full run takes about 17 minutes. It has not been run into this session's `data/` yet, so `paper.py` has only been run on a scratch copy.
- **Q-22 The scheduled Saturday task** lives outside the repo (a Claude scheduled task). Its prompt is not in version control.
- **Q-23 Spec section 9 open items** (liquidity lag, SPY against RSP switching, black-swan response, review rules, pivot signal, whipsaw filter, no 2× until correction over): **Tested 14 Dec 2026** (`phases/05-tail-and-open-items.md`): 36 variants, none adopted, one candidate (Q-30). Not run for lack of data or scope: a VIX-based leverage cap, a tail hedge, a 2× ETF, FOMC wording, the dot plot and market-implied cuts.

## D. From the `seedv3` branch (14 December 2026)

Only what is new against `spec-v2` was brought in: the spec changes (D16, section 5.4, the eighth top-risk signal, the Saturday task's FactSet step) and the files `revenue.py`, `macro5.py`, `factset/`, `gold/gold_usd.py` and `data/events.json`. They are committed as delivered. Nothing in the trading rules changed, and none of the new files is used by the backtest or the tracker yet.

### Q-32 `macro5.py` applies the revenue caps that D16 rejects
- **Spec (D16, section 5.4):** do not use revenue to cap the macro gauge; the draft caps (contracting gives ORANGE, weakening gives YELLOW) were tested and rejected.
- **Code:** `macro5.py` still has those caps in `level_row` (the `rev` argument), plus a revenue condition for DARK GREEN.
- **Default:** the spec wins. The file is kept as delivered but is not wired in; the `rev` argument must stay unused.
- **Recommendation:** remove the revenue modifiers from `macro5.py` when it is rebuilt.

### Q-33 Is the five-level gauge part of the spec?
- **Spec section 5.3** describes a three-level gauge (RED, AMBER, GREEN). `macro5.py` is a five-level one (DARK GREEN to RED) and the spec does not mention it.
- `macro5.py` also reads `/tmp/USREC.csv` and old `data.py` loaders, so it does not run in this repository as it stands.
- **Default:** context only, not shown by the tracker. Owner to say whether it replaces the three-level gauge, sits beside it, or was an experiment.

### Q-34 `revenue_raised` is not in the tracker's score yet
- **Spec section 5.1:** the top-risk score is now 0 to 8, with `revenue_raised` (FactSet next-year revenue estimate up 0.25 points or more over 13 weeks).
- **Code:** `toprisk.py` and `weekly_watch.py` still count 7 signals. Section 7 has the Saturday task read the FactSet report and add the signal by hand.
- **In the way of coding it:** this environment cannot reach `advantage.factset.com`; the FactSet scripts in `factset/` have fixed paths from another machine and need `pdftotext`; there is no history before September 2018.
- **Default:** leave the hand step as section 7 describes. The tracker's own score stays 0 to 7 and its output should say so.
- **Recommendation:** allow the host, then build a small tested reader that keeps a weekly file of the estimates and feeds the tracker, with the same fail-closed checks as the other inputs.

### Q-35 Two revenue sources that measure different things
- `revenue.py` sums Alpha Vantage estimates for the 20 largest companies (19 after one exclusion). The spec calls this a concentration cross-check only. Section 5.4 and the top-risk signal use FactSet's whole-index figure.
- `revenue.py` reads its key from `AV_KEY` or `~/.secrets/av_key`; no key is in the repository.
- **Default:** FactSet is the signal; the Alpha Vantage figure is reported beside it and never feeds the score.

### Q-36 `gold/gold_usd.py` is not in the spec
- It prints the 13-week correlation of gold against the dollar index. No decision, data row or context section mentions it.
- **Default:** kept as delivered, not used. Owner to say what it is for.

### Q-37 Spec section 6 and the "known gap" predate Amendment 1
- The `seedv3` spec still shows 15.8% and −20.7% and the $94,998 paper value, and says the live script uses "the latest revised FRED data".
- This branch runs on point-in-time NFCI (Amendment 1): 15.25% and −22.87%, paper replay $100,662, and the tracker no longer reads revised NFCI for recent dates.
- **Default:** the body of the spec is left as the owner wrote it; Amendment 1 at the top carries the restated numbers.
- **Recommendation:** fold Amendment 1 into sections 6 and 7 in the owner's next spec revision, together with the Phase 5 verdict (Q-27).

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
