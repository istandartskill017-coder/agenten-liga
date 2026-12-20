"""Statische SVG-Diagramme (laufen ohne Bibliotheken, GitHub zeigt sie in der README an).

Kleine Vielfache: pro Agent ein Feld, Agent (blau) gegen seinen Vergleich "Halten" (grau),
logarithmische y-Achse, gemeinsamer Massstab, Startkapital als gestrichelte Nulllinie.
"""
import calendar
import math
import time
from xml.sax.saxutils import escape

STYLE = """<style>
.surface{fill:#ffffff}.ink{fill:#191919}.ink2{fill:#666666}.grid{stroke:#e7e7e7}.axis{stroke:#c2c2c2}
.agent{stroke:#257de0}.bench{stroke:#9c9c9c}.zero{stroke:#c2c2c2}.dot{fill:#257de0}
@media (prefers-color-scheme: dark){.surface{fill:#191919}.ink{fill:#efefef}.ink2{fill:#9c9c9c}
.grid{stroke:#303030}.axis{stroke:#474747}.agent{stroke:#338ced}.bench{stroke:#7a7a7a}.zero{stroke:#474747}.dot{fill:#338ced}}
text{font-family:system-ui,-apple-system,'Segoe UI',sans-serif}
</style>"""


def _nice_log_ticks(lo, hi):
    ticks = []
    for e in range(int(math.floor(math.log10(lo))) - 1, int(math.ceil(math.log10(hi))) + 1):
        for m in (1, 2, 5):
            v = m * 10 ** e
            if lo <= v <= hi:
                ticks.append(v)
    return ticks


def _fmt_money(v):
    if v >= 10000:
        return f"{v / 1000:.0f}k"
    if v >= 1000:
        return f"{v / 1000:.1f}k".replace(".0k", "k")
    return f"{v:.0f}"


def _pct(x):
    return f"{x * 100:+.0f} %"


def small_multiples(panels, title, subtitle, cols=2, panel_w=390, panel_h=190, start_value=1000.0):
    """panels: [{"name", "curve": [(t,v)], "bench": [(t,v)] | None, "bench_name"}]"""
    pad_l, pad_r, pad_t, pad_b = 46, 14, 44, 24
    gap = 20
    head = 64
    rows = math.ceil(len(panels) / cols)
    width = cols * panel_w + (cols - 1) * gap
    height = head + rows * (panel_h + gap)
    allv = [v for p in panels for _, v in p["curve"] + (p.get("bench") or []) if v > 0]
    lo, hi = min(allv + [start_value]) * 0.9, max(allv + [start_value]) * 1.1
    t0 = min(p["curve"][0][0] for p in panels)
    t1 = max(p["curve"][-1][0] for p in panels)
    yticks = _nice_log_ticks(lo, hi)
    if len(yticks) > 6:
        yticks = yticks[:: math.ceil(len(yticks) / 6)]
    years = [y for y in range(time.gmtime(t0 / 1000).tm_year + 1, time.gmtime(t1 / 1000).tm_year + 1)]

    out = [f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {width} {height}" width="{width}" height="{height}" '
           f'role="img" aria-label="{escape(title)}">', STYLE,
           f'<rect class="surface" x="0" y="0" width="{width}" height="{height}" rx="8"/>',
           f'<text class="ink" x="4" y="22" font-size="16" font-weight="600">{escape(title)}</text>',
           f'<text class="ink2" x="4" y="42" font-size="12">{escape(subtitle)}</text>',
           # Legende
           f'<line class="agent" x1="{width - 250}" y1="38" x2="{width - 228}" y2="38" stroke-width="2"/>',
           f'<text class="ink2" x="{width - 222}" y="42" font-size="12">Agent</text>',
           f'<line class="bench" x1="{width - 170}" y1="38" x2="{width - 148}" y2="38" stroke-width="1.5"/>',
           f'<text class="ink2" x="{width - 142}" y="42" font-size="12">Vergleich: Halten</text>']

    for k, p in enumerate(panels):
        cx = (k % cols) * (panel_w + gap)
        cy = head + (k // cols) * (panel_h + gap)
        x0, x1 = cx + pad_l, cx + panel_w - pad_r
        y0, y1 = cy + pad_t, cy + panel_h - pad_b

        def X(t):
            return x0 + (x1 - x0) * (t - t0) / max(t1 - t0, 1)

        def Y(v):
            v = min(max(v, lo), hi)
            return y1 - (y1 - y0) * (math.log(v) - math.log(lo)) / (math.log(hi) - math.log(lo))

        end = p["curve"][-1][1]
        out.append(f'<text class="ink" x="{cx + 4}" y="{cy + 16}" font-size="13" font-weight="600">{escape(p["name"])}</text>')
        sub = f'{_pct(end / start_value - 1)}'
        if p.get("bench"):
            sub += f'  ·  {p.get("bench_name", "Halten")}: {_pct(p["bench"][-1][1] / start_value - 1)}'
        out.append(f'<text class="ink2" x="{cx + 4}" y="{cy + 33}" font-size="12">{escape(sub)}</text>')
        for v in yticks:
            out.append(f'<line class="grid" x1="{x0}" y1="{Y(v):.1f}" x2="{x1}" y2="{Y(v):.1f}" stroke-width="1"/>')
            out.append(f'<text class="ink2" x="{x0 - 6}" y="{Y(v) + 4:.1f}" font-size="10" text-anchor="end">{_fmt_money(v)}</text>')
        for y in years:
            ty = calendar.timegm((y, 1, 1, 0, 0, 0)) * 1000
            tx = X(ty)
            if x0 < tx < x1:
                out.append(f'<line class="grid" x1="{tx:.1f}" y1="{y0}" x2="{tx:.1f}" y2="{y1}" stroke-width="1"/>')
                out.append(f'<text class="ink2" x="{tx:.1f}" y="{y1 + 15}" font-size="10" text-anchor="middle">{y}</text>')
        out.append(f'<line class="axis" x1="{x0}" y1="{y1}" x2="{x1}" y2="{y1}" stroke-width="1"/>')
        out.append(f'<line class="zero" x1="{x0}" y1="{Y(start_value):.1f}" x2="{x1}" y2="{Y(start_value):.1f}" '
                   f'stroke-width="1" stroke-dasharray="4 3"/>')
        for series, cls, w in ((p.get("bench"), "bench", 1.5), (p["curve"], "agent", 2)):
            if not series:
                continue
            step = max(1, len(series) // 400)
            pts = series[::step] + ([series[-1]] if (len(series) - 1) % step else [])
            d = " ".join(f"{'M' if i == 0 else 'L'}{X(t):.1f},{Y(v):.1f}" for i, (t, v) in enumerate(pts))
            out.append(f'<path class="{cls}" d="{d}" fill="none" stroke-width="{w}" stroke-linejoin="round" stroke-linecap="round"/>')
        out.append(f'<circle class="dot" cx="{X(p["curve"][-1][0]):.1f}" cy="{Y(end):.1f}" r="3"/>')
    out.append("</svg>")
    return "\n".join(out)
