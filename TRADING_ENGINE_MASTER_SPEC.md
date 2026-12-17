# SPY Stress-Overlay Strategy — Master Specification

**Owner:** roy (Halifax, Canada) · **Compiled:** 2026-12-13 · **Status:** live paper run (2× rules) from 2026-06-01, tracked weekly.

This is the authoritative build specification. It records every decision made in the design and testing sessions of 12–13 December 2026: what to build, the exact rules and parameters, the data, and what was tested and rejected. Where this file and older code disagree, this file wins.

Companion material:

- **Code:** `trading_engine_code.zip`, the reference implementation. Key files are `ref.py`, `weekly_watch.py`, `toprisk.py` and `paper.py`.
- **Working doc:** "Trading engine — discussion and follow-up" (Claude Doc). It holds the live weekly log, the open discussion items and the full build-and-test record.

---

## 1. Summary of decisions

| # | Decision | Status |
|---|---|---|
| D1 | Drop the original sector-rotation engine (regime tilts, sector scoring, volume tiers, event overlay). It lost money in every layer and every component in 2018–2026, both before and after costs. | Final |
| D2 | Trade **SPY only**, plus cash. Exposure ranges from 0% to 200%. No shorting and no sector positions. | Final |
| D3 | Set exposure from **six stress flags**: four "fast" and two "slow". | Final |
| D4 | Slow flags alone cannot cut exposure below 100%. A cut needs at least one fast flag. | Final |
| D5 | Use **200%** exposure when 0 flags are on. This replaced 130% on 2026-12-13. | Final, live |
| D6 | **Volatility exit:** go to 0% when SPY's 10-day realized volatility is above 2× its 1-year median. The exit does not override an active re-entry. | Final, live |
| D7 | **Re-entry override** after a sell-off. It needs recovery signals plus a liquidity gate, or a credible Fed pivot. | Final |
| D8 | Gate re-entry on **core** US liquidity: Fed securities held outright minus TGA minus reverse repo. Total balance sheet is not used, because emergency lending misled the signal in 2008. | Final |
| D9 | **Verbal-pivot** alternative gate: the 2-year yield is down at least 0.25 pp over 21 trading days *and* the real-time Sahm indicator is below 0.30. | Final, provisional |
| D10 | **Correction over** = stress flags at 0–1 for 10 straight trading days. | Final |
| D11 | Use the **top-risk score** as context only, not as a trading rule. A score of 3 or more is a judgment prompt: no new money, and consider 130% instead of 2×. | Final |
| D12 | Show institutional hedging, the macro regime gauge, drawdown depth and speed, and futures positioning as **context only**. | Final |
| D13 | Execution timing: the signal is taken at close *t* and traded at close *t+1*. | Final |
| D14 | Benchmark against SPY total return. The paper run starts with $100,000 on 2026-06-01. | Final |
| D15 | Weekly update every Saturday at 09:37 Halifax time. The dollar value is carried forward from the previous log row. | Final |
| D16 | Corporate revenue (FactSet next-year S&P 500 revenue estimate) is **context only**. Revenue estimate *revisions lag the market*: raises are a late-cycle caution, cuts have come near bottoms. Do **not** use revenue to cap the macro gauge. A 12-week raise of ≥ 0.25 pt (versus the report dated 84 days earlier) near the 52-week high adds an eighth top-risk signal, `revenue_raised`. | Final (14 Dec 2026) |

---

## 2. Instruments and accounts

- **Risk asset:** SPY. Canadian equivalents: VFV, XUS, ZSP (unhedged), XSP (hedged).
- **2× exposure:**
  - In an RRSP or TFSA, use a 2× daily S&P 500 ETF: SSO (US) or HSU (Canada). Margin is not allowed in registered accounts.
  - In a taxable account, margin at about fed funds + 1.5% can be used instead.
  - At 200%, hold the full position in the 2× ETF, or 1× + margin.
- **Cash:** a T-bill or money-market ETF, e.g. SGOV or BIL (USD), CASH or ZMMK (CAD).
- Sector ETFs (XLK, XLC, XLY, XLP, XLE, XLF, XLV, XLI, XLB, XLRE, XLU) and RSP are **data inputs only**. They are never traded.

---

## 3. Data

| Input | Series / source | Publication lag applied |
|---|---|---|
| SPY, RSP, 11 sector ETFs (daily OHLCV) | Twelve Data `time_series` (MCP connector) | Close of the day |
| ETF dividends (for backtests) | Alpha Vantage `DIVIDENDS` | n/a |
| Baa–10y credit spread | FRED `BAA10Y` | 1 day |
| Chicago Fed NFCI | FRED `NFCI` (weekly) | 5 days |
| VIX | FRED `VIXCLS` | 1 day |
| Fed securities held outright | FRED `WSHOSHO` (weekly) | 2 days |
| Treasury General Account | FRED `WTREGEN` | 2 days |
| Overnight reverse repo | FRED `RRPONTSYD` | 1 day |
| Fed funds | FRED `DFF` | 1 day |
| 2-year Treasury yield | FRED `DGS2` | 1 day |
| Real-time Sahm indicator | FRED `SAHMREALTIME` (monthly) | 36 days |
| Regime inputs | FRED `ICSA` (6), `CFNAI` (57), `INDPRO` (48), `CPILFESL` (45), `T5YIE` (1) | Days shown in brackets |
| Index put/call ratio | Cboe daily JSON `cdn.cboe.com/data/us/options/market_statistics/daily/<YYYY-MM-DD>_daily_options` (`INDEX PUT/CALL RATIO`) | Same day |
| First-release macro (backtests) | FRED API (ALFRED) `output_type=4` | Actual release date |
| S&P futures positioning (context) | CFTC public reporting API, dataset `gpe5-46if`, code `13874A` | Report date + 6 days |
| S&P 500 calendar-year revenue and earnings growth estimates (context) | FactSet Earnings Insight weekly PDF, `advantage.factset.com/hubfs/Website/Resources%20Section/Research%20Desk/Earnings%20Insight/EarningsInsight_<MMDDYY>[A].pdf`; sentence "For CY 20XX, analysts are projecting earnings growth of a% and revenue growth of b%" (text form available from Sep 2018) | Friday of publication |

**Data rules**
- Every series is aligned as-of its public date: observation date + lag, then forward-filled to trading days. No value may be used before it was published.
- Download FRED data from `https://fred.stlouisfed.org/graph/fredgraph.csv?id=<ID>` with curl, using `--retry 4 --retry-all-errors`. Do **not** send a browser user-agent to FRED.
- Cboe requests need the user-agent `Mozilla/5.0`.
- **Network allowlist needed:** fred.stlouisfed.org, api.stlouisfed.org, publicreporting.cftc.gov, cdn.cboe.com, advantage.factset.com.
- **Connectors needed:** Twelve Data and Alpha Vantage.
- **Unreachable:** Yahoo, Stooq, www.cftc.gov file downloads, aaii.com (bot-blocked). The S&P DJI index-earnings spreadsheet (sp-500-eps-est.xlsx) is no longer public.
- **Alpha Vantage free tier (25 calls/day):** top-20 company EARNINGS_ESTIMATES only, used as a concentration cross-check. Key held by the owner; never embed it.
- The FRED API key is held by the owner. Do **not** embed it in code or docs.

---

## 4. Signal definitions (exact)

All rolling windows count trading days, and all comparisons use data known at close *t*.

### 4.1 Fast stress flags
1. **credit:** `BAA10Y > rolling_mean(BAA10Y, 126) + 0.25`.
2. **finance:** NFCI is above its 52-week rolling mean **and** `NFCI − NFCI(4 weeks earlier) > 0`. This is computed on the weekly series, then aligned as-of.
3. **vol:** `VIX > 1.25 × rolling_median(VIX, 252)`. The median is taken on FRED's full daily history.
4. **trend:** `SPY_close < rolling_mean(SPY_close, 200)`.

### 4.2 Slow stress flags
5. **rotation:**
   - cyc = equal-weight daily return of XLY, XLI, XLF and XLB; def = equal-weight daily return of XLP, XLU and XLV.
   - ratio = cumprod(1 + cyc) / cumprod(1 + def).
   - The flag is on when `ratio < rolling_mean(ratio, 200)`.
6. **liquidity:**
   - core = WSHOSHO/1e6 − WTREGEN/1e6 − RRPONTSYD/1e3, in trillions of USD. A missing RRP value counts as 0.
   - core13 = core / core(63 trading days earlier) − 1.
   - The flag is on when core13 ≤ 0, or when core13 is unknown.

Let `n` = the number of flags on (0–6), and `nfast` = the number of fast flags on (0–4).

### 4.3 Base exposure
```
if nfast == 0:   base = 2.00 if n == 0 else 1.00        # slow flags alone cannot cut below 100%
else:            base = 1.00 if n <= 1 else 0.50 if n <= 3 else 0.00
```

### 4.4 Volatility exit
```
rv10 = stdev(SPY daily returns, 10) × sqrt(252)
if rv10 > 2 × rolling_median(rv10, 252):  base = 0.00
```

### 4.5 Recovery flags
- **vol_crush:** `VIX ≤ 0.7 × max(VIX, 20)` and `max(VIX, 20) ≥ 25`.
- **breadth_thrust:**
  - share = the fraction of sector ETFs with a valid 10-day mean whose close is above that mean.
  - On when `share ≥ 0.8` and the 10-day minimum of share is ≤ 0.2.
- **credit_turn:** `BAA10Y ≤ max(BAA10Y, 20) − 0.15`.
- **fed_easing:** `DFF − DFF(21 days earlier) ≤ −0.25`, or the 4-week % change in WSHOSHO ≥ 3%.

### 4.6 Re-entry gate
```
gate = (core13 > 0)  OR  ( DGS2 − DGS2(21 days earlier) ≤ −0.25  AND  SAHMREALTIME < 0.30 )
```

### 4.7 Re-entry override (stateful, evaluated day by day)
```
left = 0
for each day k:
    if left > 0:
        if SPY_close[k] <= min(SPY_close, 20 days incl. k):   # new 20-day low
            left = 0  → cancelled; exposure reverts to base from day k
        else:
            left -= 1; target[k] = max(base[k], 1.00); continue
    if n[k] >= 2 and count(recovery flags[k]) >= 2 and gate[k]:
        left = 40; target[k] = max(base[k], 1.00)              # fired
    else:
        target[k] = base[k]
```
While the override is active, the volatility exit does **not** apply: target stays ≥ 100%.

### 4.8 Execution and P&L
- `position[t] = target[t−2]`: the signal at close t−2 is traded at close t−1, and that position earns day t's return.
- Daily return:
  ```
  r = position × SPY_return + max(1 − position, 0) × DFF/252 − max(position − 1, 0) × (DFF + 1.5%)/252 − |Δposition| × 0.0002
  ```
- In backtests, SPY returns are total returns (dividends reinvested). The live tracker uses price returns.

### 4.9 Correction over
The correction is over on the 10th consecutive trading day with `n ≤ 1`.


### 4.10 Owner override (pause and restart)
- **Purpose:** lets the owner step aside for a period without changing or stopping the rules. Added 17 Dec 2026 as procedure, not a rule change; the signal logic of §4.1–4.9 is untouched.
- **Record:** the discussion doc's "Owner overrides" table: start date, hold level h (0 = cash, or any level 0–2), reason, end date, restart mode, status, and the actual-vs-shadow gap at the end. One active override at a time.
- **Execution:** the override is treated like a target change: position = h from the close after the next close following the start date (same two-close lag as §4.8). P&L during the override: `h × SPY return + (1 − h)⁺ × DFF/252 − (h − 1)⁺ × (DFF + 1.5%)/252 − |Δposition| × 2 bp`.
- **Shadow:** while an override is active (and from then on, for comparison), the tracker also carries the rules-only value: shadow = previous shadow × (1 + rules strategy return). At the start, shadow = actual portfolio value.
- **Restart modes:** `now` = position returns to the rules' current target with the usual two-close lag after the end date; `next signal` = position stays at h until the rules' target next changes after the end date, then follows the rules.
- **Reporting:** the weekly update keeps running throughout and reports actual, shadow, the rules' target and the override status.
- **Live run:** override periods stay in the track record; the review rules (§10, item 4) judge the strategy on the shadow series and the owner's decisions on the actual-minus-shadow gap.

---

## 5. Context indicators (reported, not traded)

### 5.1 Top-risk score (0–8)
The score is counted only while `SPY_close ≥ 0.95 × max(SPY_close, 252)`. Otherwise it is 0.

| Signal | Definition |
|---|---|
| narrow | RSP/SPY total-return ratio down ≥ 2% over 63 days |
| breadth | Fewer than 50% of sector ETFs above their 50-day mean |
| credit | `BAA10Y ≥ min(BAA10Y, 63) + 0.20` |
| vol_w_price | VIX up ≥ 15% over 21 days **and** SPY up over the same 21 days |
| complacent | Institutional hedging rank ≤ 0.20 (§5.2) |
| defensive | Rotation flag on |
| late_cycle | `SAHMREALTIME − SAHMREALTIME(63 days earlier) ≥ 0.15` |
| revenue_raised | FactSet next-year revenue growth estimate up ≥ 0.25 pt versus the same calendar year in the report dated 12 weeks (84 days) earlier (added 14 Dec 2026; not yet in the 2005–2026 top-risk event study) |

**Process at score ≥ 3:** no new money, and consider 130% instead of 2×. This is a judgment prompt, not an automatic rule.

### 5.2 Institutional hedging
- Take the 10-day mean of the Cboe index put/call ratio.
- Rank it as the percentile of today's value against the prior 252 days.
- A rank ≥ 0.8 means heavily hedged, a mild positive for re-entries. A rank ≤ 0.2 means complacent, a false-break warning under stress.

### 5.3 Macro regime gauge (weekly, from `engine.py`)
- **Growth composite:** mean of three robust-scaled signals, each squashed with tanh(x / rolling MAD):
  - claims: −log(4-week mean / 26-week mean);
  - CFNAI: 3-month mean;
  - industrial production acceleration: 3-month annualized change minus 12-month change.
- **Growth reading:** up if the composite is > +0.2, down if < −0.2, otherwise carry the previous reading.
- **Inflation:** core CPI acceleration (3-month annualized minus 12-month) plus the 65-day change in T5YIE. If both point the same way, that is the reading; if they split, carry the previous one.
- **Quadrants:** Goldilocks, Reflation, Deflation, Stagflation. A new quadrant needs two weekly readings to confirm.
- **Early-warning gauge:**
  - RED: a new quadrant is pending confirmation.
  - AMBER: an axis is within 0.15 of its flip level, or projected to flip within 4 weeks at its current 4-week speed.
  - GREEN: otherwise.

### 5.4 Corporate revenue (FactSet)
- **Reading:** the latest calendar year in the weekly report (CY 2027 now). REV12 = change in that year's revenue growth estimate versus the report dated 12 weeks (84 days) earlier; if that report is missing, the nearest earlier report within 14 days. This is exactly what the backtest used (Q-34).
- **Backtest (Sep 2018 – Dec 2026, 380 weekly readings, SPY over the next 26 weeks):**

| REV12 | Weeks | SPY next 26w | P(10% drawdown) |
|---|---|---|---|
| Cut > 1 pt | 18 | +16.2% | 0% |
| Cut 0.25–1 pt | 59 | +11.0% | 15% |
| Flat (±0.25) | 79 | +8.3% | 20% |
| Raised 0.25–1 pt | 56 | +5.1% | 32% |
| Raised > 1 pt | 54 | +3.9% (−0.4% since mid-2021) | 24% (38%) |

- **Rejected:** the draft caps (contracting → ORANGE, next-year growth > 3 pt below current year or a 4-week cut ≥ 0.5 pt → YELLOW). Contracting fired only at the 2020 bottom (+18% next 26 weeks); the revision cut fired after selloffs (+15%); the 3-pt test gave +0.7% but no higher drawdown odds.
- **Caveats:** about two independent episodes (2020, 2022), overlapping windows, inflation-inflated nominal revenue in 2021–22.
- **Reading on 2026-12-11:** CY 2027 revenue +10.0% (9.1% on 18 Sep, 12 weeks earlier, so +0.9 pt: raised 0.25–1), earnings +16.3%.

### 5.5 Decline statistics
- Measure from the 252-day peak to its subsequent low: depth, trading days, and speed (% per day).
- Under 0.16% per day was the pattern of past bear markets; 0.5% per day or faster was the pattern of quick-recovery panics.

---

## 6. Backtest results (2005 – Dec 2026, total returns, first-release macro data where available)

| Version | Return/yr | 2015–25 | Sharpe 2005–17 / 2018–26 | Max drawdown |
|---|---|---|---|---|
| **Current: 200% + volatility exit** | **15.8%** | **16.6%** | 0.86 / 1.08 | **−20.7%** |
| 200%, no volatility exit | 14.8% | 16.7% | 0.78 / 1.05 | −28.7% |
| 130% + volatility exit | 13.3% | 14.7% | 0.89 / 1.17 | −20.6% |
| 130%, no volatility exit | 12.6% | 15.0% | 0.81 / 1.14 | −21.4% |
| SPY buy and hold | 10.4% | 13.5% | 0.53 / 0.74 | −55.2% |

- **Exposure changes:** about 25 a year.
- **Same signals on RSP (130% version):** 12.9%/yr against 9.8% for RSP.
- **Caveat:** after the first five-flag overlay, every component was designed after seeing which periods failed. Treat the backtest as an upper bound; the live record is the real test.

### Paper run (current rules, $100,000 from 2026-06-01)

| Month end | Portfolio | SPY ($100k) |
|---|---|---|
| 2026-06-30 | $97,647 | $98,968 |
| 2026-07-31 | $96,070 | $99,003 |
| 2026-08-31 | $101,698 | $101,656 |
| 2026-09-30 | $100,834 | $101,321 |
| 2026-10-30 | $100,632 | $100,403 |
| 2026-11-30 | $99,549 | $97,373 |
| **2026-12-11** | **$94,998** | **$93,703** |

- **Max drawdown:** −8.8% against −11.5% for SPY.
- **Exposure changes:** 20 in six months.

**State at close 2026-12-11**
- 4 of 6 flags on: finance, vol, trend, rotation.
- Core liquidity +0.4% over 13 weeks.
- Re-entry fired 2026-11-30 and is active until about late January 2027, unless SPY makes a new 20-day low.
- Volatility exit off: rv10 18.4% against an exit level of 23.8%.
- Top-risk score 0 (SPY is not within 5% of its high).
- Regime Reflation, gauge Amber.
- Correction not over.

---

## 7. Weekly tracker (scheduled task)

- **Schedule:** Saturdays at 09:37 America/Halifax, push notification on. Task ID `trig_013QgCEach43PGuyejiK8met`.
- **Steps:**
  1. Read the doc's Weekly log and take the newest row's date, Portfolio and SPY ($100k) values.
  2. Fetch 320 daily bars for 13 symbols (SPY, RSP and the 11 sector ETFs) through Twelve Data. The plan allows 8 credits a minute, so sleep 62 seconds after every 7 calls.
  3. Run `weekly_watch.py prices <PREV_DATE>`. It takes about 6–7 minutes, mostly Cboe fetches.
  4. New Portfolio = previous × (1 + `since_last_row.strategy_pct`); the same for SPY. Add one row at the top of the Weekly log. Do not edit anything else in the doc.
  4b. If the doc's Owner overrides table has an active row (or one ended since the last row), compute the actual portfolio from the override (§4.10) and carry the shadow value in the Notes.
  5. Read that Friday's FactSet Earnings Insight (WebFetch), log `FS rev CY27 x% (12w chg +y pts: <bucket>), EPS z%` in the Notes, and add `revenue_raised` to the top-risk score if it applies.
  6. Send a discussion message of up to 200 words.
- **Known gap:** the live script uses price returns and the latest revised FRED data, so its own "since June 1" figure differs from the replay. Dollar values must always be carried forward from the doc rows.

---

## 8. Tested and rejected (do not rebuild without new evidence)

- **Sector rotation**, in every form: regime tilts, momentum/trend scores, volume tiers, event overlay, long/short and long-only, weekly or event-driven.
- **Layer-1 short-term reversal:** t > 2 in no decade for any ETF.
- **Macro-regime exposure sizing:** weak on first-release data.
- **Shorting at peak stress:** forward returns at 4–5 flags were positive.
- **Re-entry gated by futures positioning, retail put/call, total US or G3 liquidity:** all failed in 2008.
- **Sizing re-entry by institutional hedging, or blocking it on light hedging:** redundant with the liquidity gate.
- **Top-risk score as a mechanical rule** (cap 100%, tighten on the first fast flag): no measurable gain.
- **Volatility exit that also overrides re-entries:** cut 2020 from +41% to +23%.
- **Half-weighting slow flags, or capping them at 100% with fast flags on:** deeper drawdowns (−26% and −31%).
- **Liquidity flag only on a larger drain** (core liquidity 13-week change ≤ −1%, −2% or −3% instead of ≤ 0%), tested 16 Dec 2026: 14.8–14.9%/yr against 15.8%, worst drop up to −24.9% against −20.7%, Sharpe 0.87–0.89 against 0.95, worse in both 2005–15 and 2016–26. The ≤ 0% flag's job is to block 2× whenever liquidity shrinks at all. Kept in `ref.py` as `liq_thr` (default 0 = spec).
- **Dollar stress as a trading rule**, tested 17 Dec 2026: see §9.2. Kept as context only.

---

## 9. Results of discussion-item tests (Dec 2026)

### 9.1 Liquidity lag (tested 16 Dec 2026)
- **Method:** weekly Friday data 2005–2026; core liquidity as in §4.2, known from the Friday after the Thursday H.4.1 release; 13-week change against SPY log returns.
- **Result:** liquidity leads SPY by about 2–6 months and the effect fades after about 6 months. Correlation of the 13-week liquidity change with the next 13 weeks of SPY ≈ +0.3. Liquidity also reacts to the market: large SPY falls were followed by Fed injections about 6 months later.
- **By size** (SPY over the 13 weeks starting 8 weeks later; P = odds of a 10% drop): up > 2%: +3.7%, P 8%; up 0–2%: +3.2%, P 3%; down 0–2%: +1.9%, P 11%; down > 2%: −1.4%, P 26%; all weeks +2.1%, P ≈ 10%.
- **By era:** longest under QE4 (2020–22, strongest 8–17 weeks ahead), immediate under QT1 (2017–19, 0–4 weeks), moderate under QT2 (2022–25, 13–21 weeks). Not stable enough to use as a fixed timer.
- **Decision:** no rule change; the ≤ 0% flag stays (threshold variants rejected, §8).

### 9.2 Dollar stress (tested 17 Dec 2026)
- **Data:** Fed broad dollar index `DTWEXBGS` and dollar against EM currencies `DTWEXEMEGS` (H.10, used 4 days after the date), EMB ETF weekly closes (Twelve Data). FRED's EM corporate spread `BAMLEMCBPIOAS` only starts Dec 2023, so it was not usable for the backtest.
- **Result (2006–2026, SPY over the 13 weeks starting 8 weeks later):** broad dollar up > 5% over 13 weeks: +1.9%, P(10% drop) 27%; up > 3%: +1.5%, 22%; dollar down > 3%: +4.9%, 6%; all weeks +2.2%, 12%. Adding EMB down > 3% did not sharpen it. The dollar moves with SPY in the same window (correlation −0.54) and the link is gone by 13 weeks ahead: a coincident stress gauge, not a long-lead warning.
- **Overlap with the engine:** 60% of dollar-surge weeks already had the engine at ≤ 50%. Only 6 weeks in 20 years had a dollar surge while the engine was at 2×.
- **Engine by Fed stance (2005–2026):** hiking 12.5%/yr vs SPY 7.8%; on hold 18.9% vs 15.6%; cutting 11.5% vs −0.7%; hiking and dollar up > 3%: −9.5% vs −18.4% at 55% average exposure.
- **Reading at 11 Dec 2026:** fed funds 4.00–4.25% after the 9 Dec hike (2027 median dot 4.6%); broad dollar +5.3–5.5% over 13 weeks, against EM currencies +5.2%, EMB −3.6%; core CPI 2.9% y/y, 5-year breakeven 2.07%.

### 9.3 Amendment candidate A3: leverage cap during hiking plus dollar surge (proposed, not in force)
- **Rule:** if fed funds (`DFF`, used the next day) is up ≥ 0.25 pt over 126 trading days **and** the broad dollar (`DTWEXBGS`, used 4 days after the date) is up > 3% over 63 trading days, a 200% target becomes 130%. Nothing else changes (re-entry floor 100% unaffected; the volatility exit still applies).
- **Backtest 2005–2026:** 15.95%/yr vs 15.81%, worst drop −20.7% (unchanged), Sharpe 0.96 vs 0.95. Variants (cap 100%; dollar > 5%; dollar alone, any Fed stance) gave the same result within 0.2%/yr.
- **Caveat:** it applied on only 29 days (Jan 2017; Oct–Nov 2023). The backtest neither proves nor disproves it; it is insurance for an untested case (flags clear while the Fed hikes into a strong dollar), consistent with the 130% brake used for top-risk ≥ 3.
- **Status:** condition on at 11 Dec 2026, no effect while the re-entry override holds 100%. Needs Fable's verification and an owner decision before it becomes an amendment.

## 10. Open items (from the discussion doc)

1. **Liquidity lag:** done (§9.1).
2. **SPY vs RSP switching cues:** relative trend, breadth, recovery phase.
3. **Black-swan response:** an intraday emergency rule (e.g. SPY down 4% or more intraday, or VIX above 35, cuts 2× to 100% the same day), leverage caps when the VIX is elevated, a tail hedge, and 2× ETF vs margin gap risk. At 2×, a −20% day costs about −40%.
4. **Pre-agreed review rules for the live run:** review after 3 re-entries or 12 months; revisit if the strategy trails SPY by more than 5 points over 12 months with no crash.
5. **A more direct verbal-pivot signal:** FOMC statement language, dot plot, market-implied cuts.
6. **Whipsaw:** require a flag change to persist 2–3 closes before acting. Test on the full history only.
7. **Owner preference to consider:** no 2× until the correction-over signal fires (owner is cautious about market tops).

---

## 11. Build checklist for the agent

- [ ] Implement §4 exactly in one module, with a single parameter object for the thresholds and windows listed here.
- [ ] Reproduce §6: 15.8%/yr and −20.7% max drawdown on 2005–2026 total-return data, and $94,998 on 2026-12-11 for the paper run. Investigate any difference over 0.2%/yr.
- [ ] Look-ahead test: scramble all inputs after a cutoff date and confirm targets before that date are unchanged.
- [ ] Keep the context indicators (§5) separate from the trading rules. They must never change `target`.
- [ ] Keep the weekly tracker output keys compatible with §7.
- [ ] Re-run the top-risk event study (2005–2026) with `revenue_raised` once a pre-2018 revenue-estimate source is available; until then it is unvalidated before 2018.
- [ ] Do not add parameters or tune thresholds on 2026 data. Record any proposed change as an open item with a full-history test.
