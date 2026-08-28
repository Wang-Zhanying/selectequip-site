#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Generate an anonymized "Supplier Network" page from manufacturers.csv.
Shows the 150 suppliers by category, coverage, certifications and export regions —
without exposing individual factory names (kept as internal asset)."""
import csv, re
from collections import Counter

SRC = "manufacturers.csv"
OUT = "manufacturers.html"

CAT_META = {
    "开关柜 / 配电盘": {
        "en": "Switchgear & Distribution Panels",
        "icon": "⚡",
        "blurb": "MV/LV switchgear, GIS and distribution panels — engineered for utility, industrial and commercial projects.",
    },
    "变压器": {
        "en": "Power & Distribution Transformers",
        "icon": "🔌",
        "blurb": "Oil-immersed, dry-type, pad-mount and power transformers across voltage classes.",
    },
    "电力线缆": {
        "en": "Power Cables & Wires",
        "icon": "🧵",
        "blurb": "MV/HV cables, LV wiring, armored and solar DC cables with full certification.",
    },
    "光伏组件 / 逆变器": {
        "en": "PV Modules & Inverters",
        "icon": "☀️",
        "blurb": "Monocrystalline modules and grid-tie / hybrid inverters for utility and C&I solar.",
    },
    "断路器 / 低压元器件": {
        "en": "Circuit Breakers & LV Components",
        "icon": "🛡️",
        "blurb": "MCCB, MCB, ACB and protection devices from flagship and verified brands.",
    },
}

REGION_EN = {
    "欧洲": "Europe", "中东GCC": "Middle East (GCC)", "东南亚": "Southeast Asia",
    "非洲": "Africa", "南美": "South America", "澳新": "Australia / NZ",
    "北美": "North America", "中东": "Middle East",
}
MOQ_EN = {"套": "set", "台": "unit", "托": "pallet", "片": "panels", "只": "pcs", "个": "pc", "米": "m"}
CERT_EN = {"特高压认证": "UHV certified", "型式试验": "Type-test"}

def tr_region(s):
    return REGION_EN.get(s, s)

def tr_moq(s):
    for k, v in MOQ_EN.items():
        s = s.replace(k, v)
    return s

def tr_cert(s):
    return CERT_EN.get(s, s)

def split_multi(s, seps="，,；;"):
    for sep in seps:
        s = s.replace(sep, "|")
    return [x.strip() for x in s.split("|") if x.strip()]

def province_of(loc):
    # "河南·平顶山" -> "河南"
    return loc.split("·")[0].strip()

def parse_price(s):
    nums = re.findall(r"[\d,]+(?:\.\d+)?", s)
    if not nums:
        return None, None
    vals = [float(n.replace(",", "")) for n in nums[:2]]
    return vals[0], (vals[1] if len(vals) > 1 else vals[0])

def fmt_money(v):
    if v == int(v):
        return f"¥{int(v):,}"
    return f"¥{v:,.2f}"

def fmt_price(lo, hi):
    if lo is None:
        return "Contact for pricing"
    if lo == hi:
        return fmt_money(lo)
    return f"{fmt_money(lo)} – {fmt_money(hi)}"

rows = list(csv.reader(open(SRC, encoding="utf-8-sig")))
data = rows[1:]

agg = {}
all_prov = Counter()
all_cert = Counter()
all_reg = Counter()

for r in data:
    cat = r[1]
    a = agg.setdefault(cat, {
        "count": 0, "prov": Counter(), "cert": Counter(), "reg": Counter(),
        "pmin": None, "pmax": None, "moq": Counter(),
    })
    a["count"] += 1
    a["prov"][province_of(r[3])] += 1
    all_prov[province_of(r[3])] += 1
    for c in split_multi(r[5]):
        a["cert"][c] += 1
        all_cert[c] += 1
    for rg in split_multi(r[10], "·；;"):
        a["reg"][rg] += 1
        all_reg[rg] += 1
    lo, hi = parse_price(r[9])
    if lo is not None:
        a["pmin"] = lo if a["pmin"] is None else min(a["pmin"], lo)
        a["pmax"] = hi if a["pmax"] is None else max(a["pmax"], hi)
    a["moq"][r[8].strip()] += 1

TOTAL = len(data)
TOTAL_PROV = len(all_prov)
TOTAL_CERT = len(all_cert)
TOTAL_REG = len(all_reg)

def top(items, n=None):
    seq = sorted(items.items(), key=lambda x: -x[1])
    return seq[:n] if n else seq

province_rows = top(all_prov, 14)
max_prov = max(all_prov.values())

def chip(text, cls=""):
    if cls:
        return f'<span class="rpill {cls}">{text}</span>'
    return f'<span class="rpill r-na">{text}</span>'

def reg_class(rg_en):
    for k, v in (("Europe", "r-eu"), ("North America", "r-na"), ("Middle East", "r-me"),
                 ("Southeast Asia", "r-asia"), ("India", "r-asia"), ("Australia", "r-asia"),
                 ("Africa", "r-af"), ("Central Asia", "r-asia")):
        if k in rg_en:
            return v
    return "r-na"

cards = []
for cat, meta in CAT_META.items():
    a = agg[cat]
    cert_chips = "".join(chip(f"{tr_cert(k)} ({v})") for k, v in top(a["cert"], 5))
    reg_chips = "".join(chip(tr_region(rg), reg_class(tr_region(rg))) for rg, _ in top(a["reg"]))
    moq_chips = "".join(chip(tr_moq(m), "r-asia") for m, _ in top(a["moq"], 4))
    cards.append(f"""
    <div class="scard">
      <div class="scard-top">
        <span class="scard-ic">{meta['icon']}</span>
        <div>
          <h3>{meta['en']}</h3>
        </div>
        <div class="scard-count"><b>{a['count']}</b><small>verified suppliers</small></div>
      </div>
      <p class="scard-blurb">{meta['blurb']}</p>
      <div class="scard-row"><span class="scard-label">Coverage</span><span class="scard-val">{len(a['prov'])} provinces / municipalities</span></div>
      <div class="scard-row"><span class="scard-label">Price band</span><span class="scard-val">{fmt_price(a['pmin'], a['pmax'])}</span></div>
      <div class="scard-section"><span class="scard-label">Certifications</span><div class="region-line">{cert_chips}</div></div>
      <div class="scard-section"><span class="scard-label">Export regions</span><div class="region-line">{reg_chips}</div></div>
      <div class="scard-section"><span class="scard-label">Typical MOQ</span><div class="region-line">{moq_chips}</div></div>
      <a class="btn sm" href="https://wa.me/8615000266287" target="_blank" rel="noopener">Request quotes →</a>
    </div>""")

prov_bars = "".join(
    f'<div class="pbar"><div class="pbar-name">{p}</div><div class="pbar-track"><div class="pbar-fill" style="width:{int(v/max_prov*100)}%"></div></div><div class="pbar-val">{v}</div></div>'
    for p, v in province_rows
)

cert_rows = "".join(
    f'<div class="cbar"><div class="pbar-name">{c}</div><div class="pbar-track"><div class="pbar-fill alt" style="width:{int(v/TOTAL*100)}%"></div></div><div class="pbar-val">{v}</div></div>'
    for c, v in top(all_cert, 10)
)

reg_chips_all = "".join(chip(tr_region(rg), reg_class(tr_region(rg))) for rg, _ in top(all_reg))

HTML = f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<title>Supplier Network — SelectEquip Electrical</title>
<meta name="description" content="SelectEquip's verified supplier network: 150+ Chinese electrical manufacturers across 5 categories, certified for global markets.">
<link rel="icon" type="image/svg+xml" href="assets/logo.svg">
<link rel="stylesheet" href="assets/site.css">
<style>
.scard{{background:#fff;border:1px solid var(--line);border-radius:var(--radius);padding:24px;display:flex;flex-direction:column;gap:14px;transition:.22s}}
.scard:hover{{transform:translateY(-5px);box-shadow:0 16px 38px rgba(19,41,75,.12);border-color:#cfd9e6}}
.scard-top{{display:flex;align-items:flex-start;gap:14px}}
.scard-ic{{font-size:30px;line-height:1}}
.scard-top h3{{font-size:17px;color:var(--navy);font-weight:800}}
.scard-cn{{font-size:12.5px;color:var(--muted);font-weight:600}}
.scard-count{{margin-left:auto;text-align:right;color:var(--navy)}}
.scard-count b{{display:block;font-size:28px;font-weight:800;color:var(--orange);line-height:1}}
.scard-count small{{font-size:12px;color:var(--muted)}}
.scard-blurb{{color:var(--muted);font-size:14px;margin:-4px 0 2px}}
.scard-row{{display:flex;justify-content:space-between;font-size:14px;border-bottom:1px dashed var(--line);padding-bottom:8px}}
.scard-label{{color:var(--navy);font-weight:700;font-size:13px;text-transform:uppercase;letter-spacing:.5px}}
.scard-val{{color:var(--ink);font-weight:600;text-align:right}}
.scard-section{{display:flex;flex-direction:column;gap:8px}}
.scard-section .scard-label{{margin-bottom:2px}}
.pbar{{display:grid;grid-template-columns:120px 1fr 36px;align-items:center;gap:12px;margin-bottom:10px}}
.pbar-name{{font-size:13.5px;color:var(--ink);font-weight:600}}
.pbar-track{{background:#eef2f7;border-radius:8px;height:14px;overflow:hidden}}
.pbar-fill{{background:var(--navy);height:100%;border-radius:8px}}
.pbar-fill.alt{{background:var(--orange)}}
.pbar-val{{font-size:13px;color:var(--muted);font-weight:700;text-align:right}}
.stat-grid{{display:grid;grid-template-columns:repeat(4,1fr);gap:18px;text-align:center}}
.stat-box{{background:rgba(255,255,255,.06);border:1px solid rgba(255,255,255,.1);border-radius:14px;padding:22px 16px}}
.stat-box b{{display:block;font-size:34px;font-weight:800;color:var(--orange)}}
.stat-box small{{color:#cdd7e6;font-size:13px}}
@media(max-width:780px){{.stat-grid{{grid-template-columns:repeat(2,1fr)}}.pbar{{grid-template-columns:90px 1fr 30px}}}}
</style>
</head>
<body>

<header>
  <div class="wrap nav">
    <a class="brand" href="index.html">
      <img src="assets/logo.svg" alt="SelectEquip Electrical">
      SelectEquip<em>ELECTRICAL</em>
    </a>
    <nav class="nav-links">
      <a href="products/index.html">Products</a>
      <a href="manufacturers.html">Suppliers</a>
      <a href="about.html">About</a>
      <a href="contact.html">Contact</a>
      <a class="fb" href="https://www.facebook.com/profile.php?id=61587850351971" target="_blank" rel="noopener">Facebook</a>
    </nav>
    <a class="btn" href="https://wa.me/8615000266287" target="_blank" rel="noopener">Get a Quote</a>
  </div>
</header>

<section class="subhero">
  <div class="wrap">
    <span class="kicker">Supplier Network</span>
    <h1>150+ Verified Chinese Suppliers, <span>Pre-Screened by Engineers</span></h1>
    <p class="lead">We don't just quote a catalog — we maintain a vetted network of {TOTAL} manufacturers across five equipment families. Every supplier is checked for certifications, export history and build quality before it reaches your shortlist.</p>
  </div>
</section>

<section class="cta-band" style="padding:42px 0">
  <div class="wrap">
    <div class="stat-grid">
      <div class="stat-box"><b>{TOTAL}</b><small>Verified suppliers</small></div>
      <div class="stat-box"><b>5</b><small>Equipment categories</small></div>
      <div class="stat-box"><b>{TOTAL_PROV}</b><small>Provinces covered</small></div>
      <div class="stat-box"><b>{TOTAL_REG}</b><small>Export regions</small></div>
    </div>
  </div>
</section>

<section class="sec">
  <div class="wrap">
    <div class="sec-head">
      <div class="kicker" style="color:var(--orange);font-weight:800;font-size:13px;letter-spacing:1.4px;text-transform:uppercase">Category coverage</div>
      <h2>What our network covers</h2>
      <p>Each category below represents a pool of {int(TOTAL/5)} qualified factories. We match you to the right ones based on your spec, standard and destination market.</p>
    </div>
    <div class="cards5">
      {''.join(cards)}
    </div>
  </div>
</section>

<section class="sec alt">
  <div class="wrap">
    <div class="sec-head l">
      <div class="kicker" style="color:var(--orange);font-weight:800;font-size:13px;letter-spacing:1.4px;text-transform:uppercase">Global reach</div>
      <h2>Built for export markets</h2>
      <p>Our supplier pool is certified and exported to {TOTAL_REG} regions worldwide. We match the right approvals to your destination — CE/IEC, UL, GCC-SABER, BIS, AS-NZS and more.</p>
    </div>
    <div style="text-align:center">
      <div class="region-line" style="justify-content:center">{reg_chips_all}</div>
    </div>
  </div>
</section>

<section class="cta-band">
  <div class="wrap">
    <h2>Need the full named directory?</h2>
    <p>Individual factory names, contacts and the complete comparison sheet are shared after we scope your project — so you always get matched to the best fit, not a generic list. Tell us your spec and target market on WhatsApp.</p>
    <a class="btn" href="https://wa.me/8615000266287" target="_blank" rel="noopener">Request supplier shortlist on WhatsApp</a>
    <a class="btn ghost" href="contact.html">Or send a brief</a>
  </div>
</section>

<footer>
  <div class="wrap foot">
    <a class="brand" href="index.html">
      <img src="assets/logo.svg" alt="SelectEquip Electrical" style="width:32px;height:32px;border-radius:8px">
      SelectEquip<em style="color:var(--orange);font-style:normal;font-weight:600;font-size:12px">ELECTRICAL</em>
    </a>
    <div class="foot-social">
      <a href="https://www.facebook.com/profile.php?id=61587850351971" target="_blank" rel="noopener">Facebook</a>
      <a href="https://wa.me/8615000266287" target="_blank" rel="noopener">WhatsApp</a>
    </div>
    <div>Zhanying.W's Advice — Electrical Engineer · Free Electrical Equipment Consulting</div>
    <div>© 2026 SelectEquip Electrical</div>
  </div>
</footer>

</body>
</html>
"""

with open(OUT, "w", encoding="utf-8") as f:
    f.write(HTML)

print("OK ->", OUT)
print("categories:", {k: agg[k]["count"] for k in CAT_META})
print("provinces:", TOTAL_PROV, "certs:", TOTAL_CERT, "regions:", TOTAL_REG)
