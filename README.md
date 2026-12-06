# UK Gilt Fund: Interest-Rate Risk

**Interactive page:** https://leepinpin1225-hub.github.io/#p6

How much does a GBP 4.2bn UK gilt fund lose if yields rise, where on the curve does that risk sit, and what would a September-2022-size shock cost today?

## Findings (holdings as of 3 Dec 2026)

| Measure | Result |
|---|---|
| Fund DV01 | **£3.00m per basis point** (duration 7.1 years) |
| Where the risk sits | 20y+ gilts: 17% of value but **37.8% of DV01** |
| Parallel +100bp | £-299.8m (-7.1%) |
| September 2022 size shock (+117bp, UK 10y monthly average) | £-350.7m (-8.31%) |
| August to October 2022 (+178bp) | £-533.6m (-12.64%) |
| One-month VaR, historical simulation (321 months since 2000) | 95%: £83.9m (1.99%) · 99%: £122.9m (2.91%) |
| Expected shortfall 95% | £117.3m |

Sanity check: IGLT's month-end NAV fell from 11.28 to 10.37 (-8.1%) in September 2022; the first-order model with today's duration and that month's yield change gives -8.3%. The durations then and now differ, so this is a rough check, not a back-test.

| DV01 by maturity | Market value | DV01 | Share of DV01 |
|---|---|---|---|
| 0-5y | £1,646.0m | £369,931 | 12.3% |
| 5-10y | £1,066.2m | £665,108 | 22.2% |
| 10-20y | £801.6m | £828,788 | 27.6% |
| 20y+ | £703.5m | £1,133,894 | 37.8% |

## Method

- DV01 per bond = market value × duration × 0.0001; fund DV01 is the sum
- Scenarios: first-order P&L = −DV01 × shift
- VaR: apply each of 321 historical monthly changes in the UK 10-year yield to today's DV01; 95% and 99% empirical quantiles

## Limitations

Duration only (no convexity); one risk factor and parallel shifts; monthly averages smooth intramonth spikes; holdings are a single-day snapshot.

## Repository

```
src/rate_risk.py         DV01, buckets, scenarios, VaR
data/fred_raw.txt        UK, US, Japan and France 10y yields in basis points, Jan 2000 to Oct 2026
results/                 results for 3 Dec 2026
sql/lab_rate_risk.sql    SSMS lab with interview practice
```
Holdings come from the gilt-fund-valuation-recon repository (download the iShares file yourself).

## Sources

iShares IGLT holdings and NAV history (ishares.com). OECD 10-year government bond yields via FRED, Federal Reserve Bank of St. Louis.

Built with Python and T-SQL, with Claude as a coding assistant. Every figure was checked against its source file.

Pin-Hsuan (Jane) Lee, University of Warwick
