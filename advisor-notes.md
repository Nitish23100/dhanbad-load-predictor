# Advisor Notes — Gap-Filling for Power Demand Forecasting

**Provenance warning:** Nothing in this file comes from the source videos. This is
judgment-based guidance for adapting `time-series-forecasting.md` and
`data-analyst-foundations.md` to this specific dataset (52,416 rows, 10-minute
intervals, single year, multi-feeder, with weather + holiday requirements). Where
this file disagrees with the video-derived files, that disagreement is intentional
and explained — the video content was built for a different dataset shape
(hourly PJM load, multi-year) and some of it does not transfer cleanly.

---

## 1. Why the video's lag values (364/728/1092 days) are wrong for this dataset

The video's lag scheme exploits multi-year hourly data to get same-day-of-week
alignment a year back. You have **one year** of **10-minute** data — there is no
"a year ago" to look back to, and even if there were, 10-minute granularity means
"364 days ago" is 52,416 rows back, which doesn't exist in a 52,416-row dataset.

**Use instead** (lags appropriate to 10-min cadence, within-year only):
- `lag_10min` (1 step back) — immediate momentum
- `lag_1hr` (6 steps back)
- `lag_1day` (144 steps back) — same time yesterday
- `lag_1week` (1,008 steps back) — same time, same weekday, last week

Same-day-of-week alignment (the reason the video chose 364 over 365) still
matters — just achieve it with `lag_1week`, not a yearly lag.

## 2. Rolling window features — both source files explicitly say "Not covered"

Add these, since they were flagged as a real gap in both verified files:
- Rolling mean and rolling std over the last 1 hour (6 steps), 6 hours (36 steps),
  and 1 day (144 steps) of each feeder's consumption.
- Justify in the notebook: rolling stats smooth sensor noise and capture
  short-term trend/volatility that single lag values miss.
- Standard caveat: rolling windows must be computed using only past values
  (`.rolling().mean()` is already causal in pandas — no shift needed beyond what
  `.rolling()` does by default — but double-check no leakage if you center the window).

## 3. Multi-step forecasting (96 steps = 24 hours) — not shown in either source file

The video's approach (single model, predict as far as the smallest lag allows)
doesn't directly give you 96 sequential 10-minute predictions. Two realistic options
for a 2-week sprint:

- **Direct multi-output**: train one model per horizon step (or a single model with
  `MultiOutputRegressor`), each predicting one of the 96 future steps directly from
  known features (no recursive lag dependency on your own forecast).
- **Recursive**: predict step 1, feed it back in as a lag feature to predict step 2,
  and so on. Simpler to implement, but errors compound over 96 steps.

**My recommendation**: direct multi-output is safer here, specifically because your
forecast horizon (96 steps) is much larger relative to your shortest lag (which
should now be ~6 steps for 1 hour) than the video's case was. Recursive error
compounding over 96 steps is a real risk worth avoiding given the time you have.

## 4. Exogenous regressors (weather, holidays) — flagged as a gap, not shown in either file

This is mechanically simple once you have the data, but worth being explicit about
the one subtlety: weather and holiday flags are **known in advance** for your
forecast window (you'll have tomorrow's weather forecast and you already know which
days are holidays) — unlike lag features, which depend on values you don't have yet.
Join these as ordinary columns onto both train and future-prediction rows; no special
handling needed beyond a clean merge on timestamp/date.

## 5. Datetime cleaning specific to this file — neither source file anticipated this

Both source files assume either no datetime corruption or simple format
inconsistency. Your actual file has rows reordered by day-of-month-across-months for
days 1–12, switching to normal chronological order from day 13 onward (see prior
analysis). The correct parser:

```python
def parse_dt(s):
    s = s.strip()
    if '-' in s:
        return pd.to_datetime(s, format='%d-%m-%Y %H:%M')
    else:
        return pd.to_datetime(s, format='%m/%d/%Y %H:%M')

df['Datetime'] = df['Datetime'].apply(parse_dt)
df = df.sort_values('Datetime').reset_index(drop=True)
```
Verified: after this fix, the dataset is fully gap-free, duplicate-free, and
monotonic (52,416 rows = exact expected count for Jan 1–Dec 30, 2017 at 10-min
intervals). No interpolation or imputation is needed for missing timestamps —
there are none once parsed correctly. Outlier handling on the power/weather *values*
themselves (not the timestamps) is still a separate, normal step — use the IQR or
visual-inspection methods already in `data-analyst-foundations.md` for that.

## 6. Multivariate outlier checks — flagged as a gap in `data-analyst-foundations.md`

The univariate outlier methods in both files (histogram tails, boxplots, single-column
thresholding) won't catch a case where, say, temperature is normal but a feeder's
consumption is anomalously high for that temperature — which is exactly the kind of
outlier a weather-driven forecasting model needs to catch. Add a simple scatter of
each feeder's consumption against temperature, colored by season/month, to visually
spot points that don't follow the expected relationship before trusting them as
training data.

## 7. Model architecture justification — what the rubric actually wants

Milestone 2 gives 15 points specifically for justifying your model choice against your
EDA findings, not just picking XGBoost because the source video used it. In your
notebook, explicitly state: multi-feeder, multi-exogenous-variable, fixed daily/weekly
seasonality pattern (visible in your EDA boxplots-by-hour) → tree-based boosting
handles non-linear weather/holiday interactions well without requiring you to manually
specify seasonal decomposition (unlike ARIMA/SARIMA) — but flag in the same paragraph
that you are choosing this for time and explainability tradeoffs, not because it is
unconditionally "best" for time series (it is not natively suited to sequential
dependence, which is exactly why the lag/rolling features above are doing that job
manually).
