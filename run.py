import sys
sys.path.insert(0, "src")
from pathlib import Path
from planning import run_all, margin_with_goodwill, ITEMS, critical_ratio, newsvendor_z, leftover_value

R = run_all()
for p, r in R.items():
    t = r["total"]
    print(f"{p:36s} fill {t['fill']:.3f} waste {t['waste_rate']:.3f} margin {t['margin']:,.0f}")
rows = "".join(f"<tr><td>{p}</td><td>{r['total']['fill']:.1%}</td><td>{r['total']['waste_rate']:.1%}</td><td>${r['total']['margin']:,.0f}</td></tr>" for p, r in R.items())
gw = "".join("<tr><td>{}</td>{}</tr>".format(p, "".join(f"<td>${margin_with_goodwill(r['total'], g):,.0f}</td>" for g in (0, 0.25, 0.5))) for p, r in R.items())
zr = "".join(f"<tr><td>{n}</td><td>{v[2]} wk</td><td>{critical_ratio(v[4], v[3], leftover_value(v[3], v[2])):.0%}</td><td>{newsvendor_z(v[4], v[3], v[2]):.2f}</td></tr>" for n, v in ITEMS.items())
Path("output").mkdir(exist_ok=True)
Path("output/report.html").write_text(f"""<!doctype html><meta charset=utf-8><meta name=viewport content="width=device-width,initial-scale=1">
<title>Perishable supply planning (synthetic)</title><style>body{{font:15px system-ui;max-width:880px;margin:24px auto;padding:0 16px;color:#1b1f24}}
table{{border-collapse:collapse;width:100%}}td,th{{border-bottom:1px solid #ddd;padding:6px;text-align:left}}.n{{color:#555;font-size:13px}}</style>
<h1>How much fresh produce to buy</h1><p class=n>Invented demand for 8 items, 66 scored weeks, identical for every policy.</p>
<table><tr><th>Buying policy</th><th>Fill rate</th><th>Expired share of purchases</th><th>Gross margin</th></tr>{rows}</table>
<h2>What if a missed sale costs more than its margin?</h2><p class=n>Margin after charging a share of the missed sales value (customer goodwill, lost regulars).</p><table><tr><th>Policy</th><th>0%</th><th>25%</th><th>50%</th></tr>{gw}</table>\n<h2>Why it differs by item</h2><p class=n>Target service level = (price - cost) / ((price - cost) + cost), where leftover stock keeps part of its cost if the item lasts another week (an approximation).</p>
<table><tr><th>Item</th><th>Shelf life</th><th>Target service</th><th>Safety factor z</th></tr>{zr}</table>
<p class=n>Limits: invented prices and demand, one stage, no transport or labour cost, no price changes in response to stock.</p>""")
