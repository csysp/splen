# Saturday weekly-update task — prompt as deployed (Q-22)

Scheduled task `trig_013QgCEach43PGuyejiK8met`, "SPY stress-overlay weekly update", Saturdays 09:37 America/Halifax, push notification, connectors: Claude Docs, Twelve Data, Alpha Vantage. Version of 17 December 2026 (adds the owner-override step 3c).

STEP 3 of the task embeds the script verbatim. It is the same logic as `weekly_watch.py` in this package (the repository copy carries extra docstrings and comments). To get the exact embedded text, read the task's prompt with the scheduled-task tools and diff it against the repository file before changing either. If the repository changes `weekly_watch.py`, the task prompt must be updated too, or the live task keeps running the old logic.

---

Weekly update on the user's SPY stress-overlay strategy, for discussion. The user is in Halifax, Canada; they want specifics, no filler, and no reminders that you are an Anthropic product. The strategy is tracked as a $100,000 paper run from 1 June 2026 under the current rules (200% at zero flags, volatility exit; June-November were replayed on 13 December and logged in the doc); from 12 December 2026 it is tracked live, one row per week. Do not re-explain the model; report what the rules say this week.

**STEP 1 - read the doc first.** The doc "Trading engine - discussion and follow-up" is https://claude.ai/artifact/PeVeqBDQdX1SYgCJ2tMTg9 (doc id b7653a43-2cba-473b-8580-fbf56890e836). Load the Claude Docs tools, read the "Weekly log" table on the first tab. Note the newest row's week-ending date (PREV_DATE), Portfolio (PREV_PORT) and SPY ($100k) (PREV_SPY), and any "FS rev" values in earlier Notes. Check the "Current strategy rules" table for changes since 15 December; mention any, but follow the script anyway.

**STEP 2 - prices.** Twelve Data `get_time_series`, interval 1day, outputsize 320, one call each: SPY RSP XLK XLC XLY XLP XLE XLF XLV XLI XLB XLRE XLU. `sleep 62` after every 7 calls (8 credits/minute). Save as prices/SYMBOL.csv. Credit error: wait 62 s, retry once. Twelve Data down: notify and stop.

**STEP 3 - run** `python3 weekly_watch.py prices PREV_DATE` (6-7 minutes; FRED and Cboe fetched inside; rerun up to 3 times on a FRED connection reset).

**STEP 3b - corporate revenue (FactSet Earnings Insight).** WebFetch the latest Friday report `https://advantage.factset.com/hubfs/Website/Resources%20Section/Research%20Desk/Earnings%20Insight/EarningsInsight_MMDDYY.pdf` (fallbacks: "A" suffix, Thursday date, WebSearch). From "For CY 20XX, analysts are projecting earnings growth of a% and revenue growth of b%", take the latest calendar year: FS_REV, FS_EPS.
- REV12 = FS_REV minus the same calendar year's estimate in the report dated 12 weeks (84 days) earlier; if missing, the nearest earlier report within 14 days (identical to the backtest). If the year was not yet published 12 weeks ago, use its earliest reading and say how many weeks it covers.
- History embedded in the prompt (CY 2027 revenue, Fridays): 28 Aug 8.9, 4 Sep 9.0, 11 Sep 9.1, 18 Sep 9.1, 25 Sep 9.2, 2 Oct 9.3, 9 Oct 9.4, 16 Oct 9.5, 23 Oct 9.5, 30 Oct 9.6, 6 Nov 9.8, 13 Nov 10.0, 20 Nov 10.0, 4 Dec 10.0, 11 Dec 10.0 (no report 27 Nov); EPS 11 Dec 16.3%.
- Buckets (SPY next 26 weeks, P(10% drop)): cut >1 pt +16.2%, 0%; cut 0.25-1 +11.0%, 15%; flat ±0.25 +8.3%, 20%; raised 0.25-1 +5.1%, 32%; raised >1 +3.9%, 24% (since mid-2021 -0.4%, 38%). Context only.
- Top risk: if near the 52-week high and REV12 ≥ +0.25, add `revenue_raised` (score 0-8). Also report the 7-signal score; the "3 or more" prompt is judged on the 7-signal score until the owner rules on Q-38.

**STEP 3c - owner override** (only if the doc's Owner overrides table has an Active row, or one ended since the last row): `python3 override.py PREV_DATE S E H MODE` using `daily.csv` written by `weekly_watch.py`; gives actual_pct (override level from the close after the next close following S; restart `now` or `next` signal) and shadow_pct (rules). See spec §4.10.

**STEP 4 - doc row.** Portfolio = PREV_PORT × (1 + actual_pct) during or around an override, else × (1 + strategy_pct). Shadow (rules) = previous shadow (or PREV_PORT at the first override week) × (1 + strategy_pct), carried in Notes from then on. Target column notes "OWNER PAUSE: holding H%". When an override ends, fill its "Actual vs shadow at end" cell and set Status Ended.
 New Portfolio = PREV_PORT × (1 + since_last_row.strategy_pct/100); same for SPY. One new row at the top of the Weekly log: Week ending | Portfolio | SPY ($100k) | Month: strategy / SPY | Target exposure | Flags on | Regime / gauge | Notes (exposure changes, VIX, SPY vs 200-day, realized vol vs exit level, decline depth/speed, hedging rank, top-risk "x/7 (+revenue_raised: y/8)", correction-over status, re-entry events, "FS rev CY27 x% (12w chg +y pts: <bucket>), EPS z%"). Touch nothing else; comment on open discussion items instead of editing them.

**STEP 5 - message** (≤ ~200 words): portfolio vs SPY; exposure and changes; flags; volatility exit; core liquidity; verbal pivot; re-entry status; correction-over; top-risk x/7 and y/8 (7-signal ≥ 3 → "no new money, consider 130% instead of 2×"); VIX, SPY vs 200-day and 52-week high, decline stats, hedging rank; regime; revenue reading and bucket; one discussion question; doc link. No extra investment advice.
