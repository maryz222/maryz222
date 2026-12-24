"""Draw every graphic on this profile from the result files in data-analytics-portfolio.

Usage: python build.py [path to a local clone of data-analytics-portfolio]
Writes light and dark SVGs to assets/.
"""

import csv
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).parent
REPO = Path(sys.argv[1]) if len(sys.argv) > 1 else HERE.parent / "data-analytics-portfolio"
OUT = HERE / "assets"
FONT = "-apple-system, BlinkMacSystemFont, 'Segoe UI', Helvetica, Arial, sans-serif"
EXPOSURE_SD = 0.0241  # one standard deviation of the exposure index

THEMES = {
    "light": dict(bg="#ffffff", panel="#f6f8fa", ink="#191919", ink2="#59636e", grid="#dfe3e8",
                  axis="#b7bec7", a="#257de0", b="#f47230", mute="#b6d5f8"),
    "dark": dict(bg="#0d1117", panel="#151b23", ink="#f0f6fc", ink2="#9198a1", grid="#2a313a",
                 axis="#4a525c", a="#338ced", b="#e76624", mute="#1757ac"),
}

STYLE = """<style>
text{font-family:%s}
@media (prefers-reduced-motion:no-preference){
.draw{stroke-dasharray:1;animation:draw var(--t,1.6s) cubic-bezier(.4,0,.3,1) both}
.fade{animation:fade .7s ease-out both}
.grow{transform-box:fill-box;transform-origin:left bottom;animation:grow .8s cubic-bezier(.2,.7,.2,1) both}
.up{transform-box:fill-box;transform-origin:left bottom;animation:up .8s cubic-bezier(.2,.7,.2,1) both}
}
@keyframes draw{from{stroke-dashoffset:1}to{stroke-dashoffset:0}}
@keyframes fade{from{opacity:0}to{opacity:1}}
@keyframes grow{from{transform:scaleX(0)}to{transform:scaleX(1)}}
@keyframes up{from{transform:scaleY(0)}to{transform:scaleY(1)}}
</style>""" % FONT


def rows(path):
    with open(REPO / path, newline="", encoding="utf-8") as f:
        return list(csv.DictReader(f))


def text(x, y, s, size, fill, weight=400, anchor="start", extra=""):
    s = s.replace("&", "&amp;").replace("<", "&lt;")
    return (f'<text x="{x:.1f}" y="{y:.1f}" font-size="{size}" fill="{fill}" '
            f'font-weight="{weight}" text-anchor="{anchor}" {extra}>{s}</text>')


def line(x1, y1, x2, y2, color, w=1, extra=""):
    return f'<line x1="{x1:.1f}" y1="{y1:.1f}" x2="{x2:.1f}" y2="{y2:.1f}" stroke="{color}" stroke-width="{w}" {extra}/>'


def svg(w, h, title, body, pad=0):
    # pad is a transparent margin, so cards keep a gap when they stack on phones
    W, H = w + 2 * pad, h + 2 * pad
    return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="{-pad} {-pad} {W} {H}" width="{W}" height="{H}" '
            f'role="img"><title>{title}</title>{STYLE}{"".join(body)}</svg>\n')


def delay(s):
    return f'style="animation-delay:{s:.2f}s"'


# ---------------------------------------------------------------- banner
def momentum_wealth():
    sys.path.insert(0, str(REPO / "industry-momentum"))
    from momentum import backtest as bt, data

    industries, _, _ = data.load(REPO / "industry-momentum" / "data" / "raw", refresh=False)
    spec = next(s for s in bt.grid() if s.label == "J=12, skip=0, top/bottom 20%")
    net = bt.run(industries, spec).net(10.0).loc["1928-01":]
    return (1 + net).cumprod()


def banner(c, wealth):
    W, H, left, right, top, base = 1200, 440, 48, 1130, 60, 362
    v = np.log10(wealth.to_numpy())
    lo, hi = v.min(), v.max()
    years = np.array([p.year + (p.month - 1) / 12 for p in wealth.index])
    X = lambda yr: left + (yr - years[0]) / (years[-1] - years[0]) * (right - left)
    Y = lambda u: base - 12 - (u - lo) / (hi - lo) * (base - 12 - top)
    pts = " ".join(f"{X(a):.1f},{Y(b):.1f}" for a, b in zip(years, v))
    b = [f'<defs><linearGradient id="g" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="{c["a"]}" '
         f'stop-opacity=".22"/><stop offset="1" stop-color="{c["a"]}" stop-opacity="0"/></linearGradient></defs>',
         f'<rect width="{W}" height="{H}" rx="14" fill="{c["panel"]}"/>']
    b.append(line(left, base, right, base, c["axis"]))
    for yr in range(1930, 2027, 10):
        b.append(line(X(yr), base, X(yr), base + 6, c["axis"]))
        b.append(text(X(yr), base + 27, str(yr), 17, c["ink2"], anchor="middle"))
    b.append(f'<polygon class="fade" {delay(1.6)} fill="url(#g)" points="{left},{base} {pts} {right},{base}"/>')
    b.append(f'<polyline class="draw" style="--t:3s" pathLength="1" fill="none" stroke="{c["a"]}" '
             f'stroke-width="2.5" stroke-linejoin="round" points="{pts}"/>')
    b.append(f'<circle class="fade" {delay(2.9)} cx="{X(years[-1]):.1f}" cy="{Y(v[-1]):.1f}" r="6" '
             f'fill="{c["a"]}" stroke="{c["panel"]}" stroke-width="2"/>')
    b.append(text(left, 112, "Mary Zou", 86, c["ink"], 750, extra='letter-spacing="-2.5"'))
    b.append(text(left + 3, 156, "I test whether a finding survives.", 29, c["ink"], 500))
    b.append(text(left + 3, 187, "Python and SQL for business and finance.", 20, c["ink2"]))
    i = int(np.argmin(np.abs(years - 1999.6)))
    b.append(f'<g class="fade" {delay(2.6)}>' + line(X(years[i]), Y(v[i]) + 8, X(years[i]), base, c["ink2"], 1.2, 'stroke-dasharray="4 4"')
             + text(X(years[i]) + 10, base - 38, "Strategy published, 1999.", 17, c["ink"], 600)
             + text(X(years[i]) + 10, base - 16, "Then the edge faded.", 17, c["ink2"]) + "</g>")
    b.append(text(left, H - 20, f"Growth of $1 in my industry momentum backtest, net of costs, log scale: ${wealth.iloc[-1]:,.0f} by 2026", 15, c["ink2"]))
    return svg(W, H, "Mary Zou. I test whether a finding survives. Line: growth of $1 in an industry momentum backtest, 1928 to 2026.", b)


# ---------------------------------------------------------------- cards
CW, CH = 600, 456


def card(c, kicker, head, sub, tags, chart, title):
    b = [f'<rect x="1" y="1" width="{CW-2}" height="{CH-2}" rx="14" fill="{c["panel"]}" stroke="{c["grid"]}" stroke-width="1.5"/>',
         text(30, 46, kicker, 19, c["ink2"], 500)]
    for i, h in enumerate(head):
        b.append(text(30, 84 + i * 35, h, 29, c["ink"], 700, extra='letter-spacing="-.4"'))
    b.append(text(30, 154, sub, 18, c["ink2"]))
    b += chart
    b.append(text(30, CH - 22, tags, 18, c["ink2"]))
    return svg(CW, CH, title, b, pad=7)


def forecast(c, wide):
    """Held-out error of each forecast. Drawn wide for desktop and as a normal card for phones."""
    err = {x["model"]: float(x["mape"]) for x in rows("electricity-forecast/results/scores.csv") if x["period"] == "test"}
    days = next(int(x["days"]) for x in rows("electricity-forecast/results/significance.csv") if x["period"] == "test")
    bars = [("Same hour last week", "last_week", c["mute"]), ("Linear model", "linear", c["mute"]),
            ("My model", "boosted", c["a"]), ("Grid operator", "ercot_forecast", c["b"])]
    left, top, step, full = (800, 52, 52, 310) if wide else (212, 186, 50, 290)
    b = [line(left, top - 8, left, top + 3 * step + 38, c["axis"])]
    for i, (name, key, color) in enumerate(bars):
        y, w, hot = top + i * step, err[key] / err["last_week"] * full, i >= 2
        b.append(text(left - 14, y + 21, name, 18, c["ink"] if hot else c["ink2"], 600 if hot else 400, "end"))
        b.append(f'<path class="grow" {delay(.2 + i*.15)} d="M{left} {y}h{w-4:.1f}q4 0 4 4v22q0 4 -4 4h{-(w-4):.1f}z" fill="{color}"/>')
        b.append(text(left + w + 12, y + 22, f"{err[key]:.1f}%", 20 if hot else 18, c["ink"] if hot else c["ink2"], 700 if hot else 400))
    head = [f"My forecast missed by {err['boosted']:.1f}%.", f"The grid operator's missed by {err['ercot_forecast']:.1f}%."]
    kicker, tags = "Texas electricity demand, one day ahead", "Python · LightGBM · new forecast every day"
    sub = f"Average hourly error on {days:,} days kept out of the design"
    title = "Average hourly error: " + ", ".join(f"{n.lower()} {err[k]:.1f}%" for n, k, _ in bars)
    if not wide:
        return card(c, kicker, head, sub, tags, b, title)
    W, H = 1220, 272
    b = [f'<rect x="1" y="1" width="{W-2}" height="{H-2}" rx="14" fill="{c["panel"]}" stroke="{c["grid"]}" stroke-width="1.5"/>',
         text(30, 46, kicker, 19, c["ink2"], 500), text(30, 92, head[0], 29, c["ink"], 700, extra='letter-spacing="-.4"'),
         text(30, 127, head[1], 29, c["ink"], 700, extra='letter-spacing="-.4"'), text(30, 164, sub, 18, c["ink2"]),
         text(30, H - 26, tags, 18, c["ink2"])] + b
    return svg(W, H, title, b, pad=7)


def genai(c):
    r = {int(x["year"]): (float(x["coef"]), float(x["se"])) for x in rows("genai-firm-performance/results/event_study.csv")
         if x["outcome"] == "revenue_growth" and x["measure"] == "chatterji" and x["year"].isdigit()}
    r[2022] = (0.0, 0.0)
    k = EXPOSURE_SD * 100
    X = lambda y: 100 + (y - 2019) * 88
    Y = lambda pp: 316 - pp * 9.5
    b = []
    for g in (0, 5, 10):
        b.append(line(66, Y(g), 570, Y(g), c["axis"] if g == 0 else c["grid"]))
        b.append(text(56, Y(g) + 6, f"+{g}" if g else "0", 17, c["ink2"], anchor="end"))
    b.append(line(X(2022) + 44, 172, X(2022) + 44, 352, c["ink2"], 1.2, 'stroke-dasharray="4 4"'))
    b.append(text(X(2022) + 54, 186, "After ChatGPT", 17, c["ink"], 600))
    for i, y in enumerate(sorted(r)):
        m, se = r[y]
        d = delay(0.25 + i * 0.15)
        b.append(f'<g class="fade" {d}>')
        if se:
            b.append(line(X(y), Y((m - 1.96 * se) * k), X(y), Y((m + 1.96 * se) * k), c["a"], 2.5, 'stroke-linecap="round"'))
            b.append(f'<circle cx="{X(y)}" cy="{Y(m*k):.1f}" r="7.5" fill="{c["a"]}" stroke="{c["panel"]}" stroke-width="2"/>')
        else:
            b.append(f'<circle cx="{X(y)}" cy="{Y(0)}" r="6.5" fill="{c["panel"]}" stroke="{c["a"]}" stroke-width="2.5"/>')
        b.append("</g>")
        b.append(text(X(y), 385, str(y), 17, c["ink2"], anchor="middle"))
    return card(c, "Generative AI and firm performance", ["ChatGPT looked like it hurt growth.", "The slowdown came first."],
                "Growth gap per SD of AI exposure vs. 2022, points, 95% CI", "BigQuery · difference-in-differences · 4,558 firms", b,
                "Event study: exposed firms' growth gap closed before ChatGPT and stayed near zero after")


def momentum(c):
    r = [x for x in rows("industry-momentum/results/performance_by_period.csv") if x["strategy"].startswith("Best")]
    labels = ["1928–63", "1963–95", "1995–99", "2000–26"]
    notes = ["", "discovery", "", "after publication"]
    b = [line(30, 350, 570, 350, c["axis"])]
    for i, x in enumerate(r):
        s = float(x["net_sharpe"])
        cx, h = 100 + i * 133, s * 138
        hot = i in (1, 3)
        b.append(f'<path class="up" {delay(.2 + i*.15)} d="M{cx-32} 350V{350-h+4:.1f}q0 -4 4 -4h56q4 0 4 4V350z" fill="{c["a"] if hot else c["mute"]}"/>')
        b.append(text(cx, 350 - h - 10, f"{s:.2f}", 22 if hot else 18, c["ink"] if hot else c["ink2"], 700 if hot else 400, "middle"))
        b.append(text(cx, 373, labels[i], 17, c["ink"] if hot else c["ink2"], 600 if hot else 400, "middle"))
        b.append(text(cx, 393, notes[i], 16, c["ink2"], anchor="middle"))
    return card(c, "Industry momentum backtest", ["A 0.83 Sharpe ratio fell to 0.21", "once the strategy was published."],
                "Net Sharpe ratio by period, after 10 bp trading costs", "Python · walk-forward · deflated Sharpe ratio", b,
                "Net Sharpe ratio by period: 0.26, 0.83, 1.11, 0.21")


def software(c):
    r = rows("software-growth-quality/metrics.csv")
    X = lambda i: 90 + i * 170
    Y = lambda m: 376 - (m - 10) * 6.3
    b = []
    for g in (10, 20, 30, 40):
        b.append(line(76, Y(g), 450, Y(g), c["axis"] if g == 10 else c["grid"]))
        b.append(text(66, Y(g) + 6, f"{g}%", 17, c["ink2"], anchor="end"))
    for t, name, col in (("ADBE", "Adobe", c["a"]), ("ADSK", "Autodesk", c["b"])):
        m = [float(x["operating_margin_pct"]) for x in r if x["ticker"] == t]
        p = " ".join(f"{X(i)},{Y(v):.1f}" for i, v in enumerate(m))
        b.append(f'<polyline class="draw" pathLength="1" fill="none" stroke="{col}" stroke-width="3" stroke-linejoin="round" points="{p}"/>')
        for i, v in enumerate(m):
            b.append(f'<circle class="fade" {delay(.3+i*.5)} cx="{X(i)}" cy="{Y(v):.1f}" r="6.5" fill="{col}" stroke="{c["panel"]}" stroke-width="2"/>')
        b.append(text(X(2) + 18, Y(m[-1]) - 2, name, 19, c["ink"], 600))
        b.append(text(X(2) + 18, Y(m[-1]) + 20, f"{m[-1]:.1f}%", 18, c["ink2"]))
    for i, s in enumerate(("Year 1", "Year 2", "Year 3")):
        b.append(text(X(i), 399, s, 17, c["ink2"], anchor="middle"))
    return card(c, "Software growth quality", ["Autodesk grew faster.", "Adobe kept more of each dollar."],
                "Operating margin, three matched fiscal years", "SEC filings · Python · 18 of 18 figures reconciled", b,
                "Operating margin: Adobe above Autodesk in all three fiscal years")


def funnel(c):
    # Step-to-step rates from ecommerce-funnel/README.md, multiplied down the funnel.
    steps = ["Viewed product", "Added to cart", "Began checkout", "Purchased"]
    desk = [100, 18.53, 18.53 * .3583, 3.50]
    mob = [100, 18.93, 18.93 * .3639, 3.77]
    b = []
    for col, name, x in ((c["a"], "Desktop", 190), (c["b"], "Mobile", 300)):
        b.append(f'<rect x="{x}" y="174" width="14" height="14" rx="3" fill="{col}"/>' + text(x + 21, 187, name, 17, c["ink2"]))
    for i, s in enumerate(steps):
        y = 206 + i * 48
        b.append(text(176, y + 23, s, 18, c["ink"], anchor="end"))
        for j, (v, col) in enumerate(((desk[i], c["a"]), (mob[i], c["b"]))):
            w = v / 100 * 310
            b.append(f'<path class="grow" {delay(.2+i*.15)} d="M190 {y+j*17}h{w-3:.1f}q3 0 3 3v9q0 3 -3 3h{-(w-3):.1f}z" fill="{col}"/>')
        lab = "100%" if i == 0 else f"{desk[i]:.1f}% / {mob[i]:.1f}%"
        b.append(text(190 + desk[i] / 100 * 310 + 12, y + 23, lab, 18, c["ink"], 600))
    return card(c, "Google Merchandise Store funnel", ["About 4 in 5 sessions that view", "a product never add it to the cart."],
                "Share of product-view sessions reaching each step", "BigQuery · SQL · GA4 event data", b,
                "Purchase funnel: about 19% of product-view sessions reach the cart and under 4% purchase, similar on desktop and mobile")


if __name__ == "__main__":
    OUT.mkdir(exist_ok=True)
    wealth = momentum_wealth()
    print("final wealth", wealth.iloc[-1], "min", wealth.min(), wealth.idxmin(), "max", wealth.max(), wealth.idxmax())
    for name, c in THEMES.items():
        for file, art in (("banner", banner(c, wealth)), ("forecast", forecast(c, True)), ("forecast-phone", forecast(c, False)),
                          ("genai", genai(c)), ("momentum", momentum(c)),
                          ("software", software(c)), ("funnel", funnel(c))):
            (OUT / f"{file}-{name}.svg").write_text(art, encoding="utf-8")
