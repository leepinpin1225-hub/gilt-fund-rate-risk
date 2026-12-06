"""Rate risk for a UK gilt fund (IGLT holdings, 3 Dec 2026).
First-order (duration) approximations only: the holdings file gives duration but not convexity."""
import json, math, datetime as dt
from pathlib import Path
R = Path(__file__).resolve().parent.parent
D = R / 'data'
rows = [l.split(';') for l in (D / 'iglt_holdings.txt').read_text().strip().split('\n')]
g = [dict(mv=float(r[1]), dur=float(r[4]), mat=r[5]) for r in rows if r[0] == 'T']
cash = sum(float(r[1]) for r in rows if r[0] == 'C')
tot = sum(x['mv'] for x in g) + cash
val = dt.date(2026, 12, 3)
def yrs(m): return (dt.date(int(m[:4]), int(m[4:6]), int(m[6:])) - val).days / 365.25
buckets = {'0-5y': 0, '5-10y': 0, '10-20y': 0, '20y+': 0}
bmv = dict.fromkeys(buckets, 0)
for x in g:
    y = yrs(x['mat']); k = '0-5y' if y < 5 else '5-10y' if y < 10 else '10-20y' if y < 20 else '20y+'
    dv = x['mv'] * x['dur'] * 1e-4
    buckets[k] += dv; bmv[k] += x['mv']
dv01 = sum(buckets.values())
fund_dur = dv01 / tot * 1e4
# scenarios (first order): P&L = -DV01 * shift_bp
ys = {}
for part in (D / 'fred_raw.txt').read_text().strip().split('|'):
    k, v = part.split('='); ys[k] = [int(a) for a in v.split(',')]   # bp
gb = ys['GB']
months = [f'{2000 + i // 12}-{i % 12 + 1:02d}' for i in range(len(gb))]
chg = [gb[i] - gb[i - 1] for i in range(1, len(gb))]
top = sorted(range(len(chg)), key=lambda i: -chg[i])[:5]
i_sep22 = months.index('2022-09')
sep22 = gb[i_sep22] - gb[i_sep22 - 1]
aug_oct22 = gb[months.index('2022-10')] - gb[months.index('2022-08')]
scen = [('Parallel +100bp', 100), ('Parallel -100bp', -100), ('Sep 2022 size shock (UK 10y monthly avg, Aug to Sep)', sep22),
        ('Aug to Oct 2022 (UK 10y monthly avg)', aug_oct22)]
scen_out = [dict(name=n, bp=b, pnl_gbp_m=round(-dv01 * b / 1e6, 1), pnl_pct=round(-dv01 * b / tot * 100, 2)) for n, b in scen]
# historical simulation VaR: apply each historical monthly UK 10y change to today's DV01
pnl = sorted(-dv01 * c for c in chg)   # ascending: worst first
def q(p):  # empirical lower quantile, simple rank method
    k = max(0, math.ceil(p * len(pnl)) - 1); return pnl[k]
var95, var99 = -q(0.05), -q(0.01)
es95 = -sum(pnl[:math.ceil(0.05 * len(pnl))]) / math.ceil(0.05 * len(pnl))
out = dict(asof='2026-12-03', total_mv=round(tot, 2), dv01_gbp=round(dv01), fund_duration=round(fund_dur, 2),
           buckets=[dict(bucket=k, dv01=round(v), mv_m=round(bmv[k] / 1e6, 1), share=round(v / dv01 * 100, 1)) for k, v in buckets.items()],
           scenarios=scen_out, n_months=len(chg), var95_m=round(var95 / 1e6, 1), var99_m=round(var99 / 1e6, 1), es95_m=round(es95 / 1e6, 1),
           var95_pct=round(var95 / tot * 100, 2), var99_pct=round(var99 / tot * 100, 2),
           top_rises=[dict(month=months[i + 1], bp=chg[i]) for i in top],
           hist=[c for c in chg])
json.dump(out, open(R / 'results' / 'risk_latest.json', 'w'))
print(json.dumps({k: v for k, v in out.items() if k != 'hist'}, indent=1))
