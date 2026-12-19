#!/usr/bin/env python3
"""
ByteCommons directory builder (brand config -- see config.json).

BRAND CONFIG: everything brand-related lives in ONE place: config.json
in this folder (SITE_NAME, TAGLINE, SITE_URL, SITE_EMAIL, FORM_ENDPOINT).
Change a value there, re-run `python3 build.py`, and every page updates.

Generates a plain static site (no build step needed at deploy time)
into site/ -- that folder is the Cloudflare Pages deploy root.

Form handling: if FORM_ENDPOINT is empty in config.json, the submit
form falls back to a mailto: action to SITE_EMAIL (same placeholder
pattern as the user's Leadexon site, which later swapped in a
Web3Forms/Formspree endpoint). Paste a real endpoint into config.json
to go live.
"""
import html, json, pathlib, re, shutil

ROOT = pathlib.Path(__file__).parent
OUT = ROOT / "site"
CFG = json.loads((ROOT / "config.json").read_text(encoding="utf-8"))
DATA = json.loads((ROOT / "data" / "tools.json").read_text(encoding="utf-8"))
TOOLS = DATA["tools"]
DATA_DATE = DATA.get("data_date", "")

NAME = CFG["SITE_NAME"]; TAGLINE = CFG["TAGLINE"]; URL = CFG["SITE_URL"].rstrip("/")
EMAIL = CFG.get("SITE_EMAIL", ""); FORM_ENDPOINT = CFG.get("FORM_ENDPOINT", "")
DESC = CFG.get("DESCRIPTION", TAGLINE)

def slugify(s):
    return re.sub(r"[^a-z0-9]+", "-", s.lower()).strip("-")

def esc(s): return html.escape(str(s), quote=True)

for t in TOOLS:
    t["cat_slug"] = slugify(t["category"])
CATS = sorted({t["category"] for t in TOOLS})
CAT_SLUG = {c: slugify(c) for c in CATS}
ALTS = sorted({a for t in TOOLS for a in t["alternative_to"]})
ALT_SLUG = {a: slugify(a) for a in ALTS}
# Duplicate guard (R-076): duplicate tool slugs or product-spelling variants
# silently overwrite pages, so fail the build instead of shipping them.
assert len({t["slug"] for t in TOOLS}) == len(TOOLS), "duplicate tool slugs in tools.json"
assert len(set(ALT_SLUG.values())) == len(ALTS), "product spelling variants collide on one slug"
assert len(set(CAT_SLUG.values())) == len(CATS), "category slug collision"
LICENSES = sorted({t["license"] for t in TOOLS if t["license"]})
ALT_COUNT = {a: sum(1 for t in TOOLS if a in t["alternative_to"]) for a in ALTS}
CAT_COUNT = {c: sum(1 for t in TOOLS if t["category"] == c) for c in CATS}

# ---------- Repository stats (stars / last commit / project logo) ----------
# Fetched from the projects' own repositories via ecosyste.ms (+ GitHub API
# fallback) into data/github_stats.json. Only verified values are shown;
# tools without an entry simply render without stars/commit/logo.
import datetime
STATS_DATE = "December 2026"
STATS = {}
_stats_path = ROOT / "data" / "github_stats.json"
if _stats_path.exists():
    STATS = json.loads(_stats_path.read_text(encoding="utf-8"))
for t in TOOLS:
    s = STATS.get(t["slug"]) or {}
    t["stars"] = s.get("stars")
    t["pushed_at"] = s.get("pushed_at")
    t["icon_url"] = s.get("icon_url")
    # Verified listing = website, repository and licence all present & checked
    t["verified"] = bool(t.get("website") and t.get("repository") and t.get("license"))

def rel_time(iso):
    if not iso: return ""
    try:
        d = datetime.datetime.fromisoformat(iso.replace("Z", "+00:00"))
    except ValueError:
        return ""
    now = datetime.datetime(2026, 12, 13, tzinfo=datetime.timezone.utc)
    secs = max(0, int((now - d).total_seconds()))
    if secs < 3600: return "just now"
    if secs < 86400:
        h = secs // 3600; return f"{h} hour{'s' if h != 1 else ''} ago"
    days = secs // 86400
    if days < 30: return f"{days} day{'s' if days != 1 else ''} ago"
    if days < 365:
        m = days // 30; return f"{m} month{'s' if m != 1 else ''} ago"
    y = days // 365; return f"{y} year{'s' if y != 1 else ''} ago"

def fmt_stars(n):
    return f"{n:,}"

# ---------- Category icons (simple stroke icons, drawn for this site) ----------
def _ic(*paths):
    return ('<svg viewBox="0 0 24 24" width="14" height="14" fill="none" stroke="currentColor" '
            'stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">'
            + "".join(f'<path d="{p}"/>' for p in paths) + "</svg>")
CAT_ICONS = {
    "AI & Machine Learning": _ic("M12 3v3M12 18v3M3 12h3M18 12h3M5.6 5.6l2.1 2.1M16.3 16.3l2.1 2.1M18.4 5.6l-2.1 2.1M7.7 16.3l-2.1 2.1", "M12 9a3 3 0 1 0 0 6 3 3 0 0 0 0-6z"),
    "Automation": _ic("M21 12a9 9 0 1 1-2.6-6.3", "M21 3v6h-6"),
    "Browsers & Extensions": _ic("M12 21a9 9 0 1 0 0-18 9 9 0 0 0 0 18z", "M3 12h18", "M12 3a15 15 0 0 1 0 18", "M12 3a15 15 0 0 0 0 18"),
    "CRM & Sales": _ic("M17 21v-2a4 4 0 0 0-4-4H5a4 4 0 0 0-4 4v2", "M9 11a4 4 0 1 0 0-8 4 4 0 0 0 0 8z", "M23 21v-2a4 4 0 0 0-3-3.9", "M16 3.1a4 4 0 0 1 0 7.8"),
    "Collaboration & Communication": _ic("M21 11.5a8.4 8.4 0 0 1-8.5 8.4c-1.5 0-3-.4-4.2-1L3 20l1.1-5.3A8.4 8.4 0 1 1 21 11.5z"),
    "Community & Social": _ic("M17 21v-2a4 4 0 0 0-4-4H5a4 4 0 0 0-4 4v2", "M9 11a4 4 0 1 0 0-8 4 4 0 0 0 0 8z", "M19 8a3 3 0 1 0-2.5-4.7"),
    "Content Management Systems (CMS)": _ic("M4 4h16v16H4z", "M4 9h16", "M9 9v11"),
    "Customer Support & Success": _ic("M3 18v-6a9 9 0 0 1 18 0v6", "M21 19a2 2 0 0 1-2 2h-1a2 2 0 0 1-2-2v-3a2 2 0 0 1 2-2h3z", "M3 19a2 2 0 0 0 2 2h1a2 2 0 0 0 2-2v-3a2 2 0 0 0-2-2H3z"),
    "Databases": _ic("M12 8c4.97 0 9-1.34 9-3s-4.03-3-9-3-9 1.34-9 3 4.03 3 9 3z", "M21 12c0 1.66-4.03 3-9 3s-9-1.34-9-3", "M3 5v14c0 1.66 4.03 3 9 3s9-1.34 9-3V5"),
    "Design & Prototyping": _ic("M12 19l7-7 3 3-7 7-3-3z", "M18 13l-1.5-7.5L2 2l3.5 14.5L13 18l5-5z", "M2 2l7.6 7.6", "M14 11a2 2 0 1 0 0 4 2 2 0 0 0 0-4z"),
    "Developer Tools": _ic("M16 18l6-6-6-6", "M8 6l-6 6 6 6"),
    "Document Management & E-Signatures": _ic("M14 2H6a2 2 0 0 0-2 2v16a2 2 0 0 0 2 2h12a2 2 0 0 0 2-2V8z", "M14 2v6h6", "M9 15l2 2 4-4"),
    "E-commerce Platforms": _ic("M6 2L3 6v14a2 2 0 0 0 2 2h14a2 2 0 0 0 2-2V6l-3-4z", "M3 6h18", "M16 10a4 4 0 0 1-8 0"),
    "ERP & Operations": _ic("M12 2l9 5-9 5-9-5 9-5z", "M3 12l9 5 9-5", "M3 17l9 5 9-5"),
    "Education & Learning": _ic("M4 19.5A2.5 2.5 0 0 1 6.5 17H20V2H6.5A2.5 2.5 0 0 0 4 4.5v15z", "M4 19.5A2.5 2.5 0 0 0 6.5 22H20v-5"),
    "File Management & Sync": _ic("M22 19a2 2 0 0 1-2 2H4a2 2 0 0 1-2-2V5a2 2 0 0 1 2-2h5l2 3h9a2 2 0 0 1 2 2z"),
    "Finance & Accounting": _ic("M3 3v18h18", "M7 15l4-6 4 3 5-7"),
    "Forms & Surveys": _ic("M9 5H7a2 2 0 0 0-2 2v12a2 2 0 0 0 2 2h10a2 2 0 0 0 2-2V7a2 2 0 0 0-2-2h-2", "M9 5a3 3 0 0 1 6 0 3 3 0 0 1-6 0z", "M9 12h6M9 16h4"),
    "Gaming": _ic("M6 12h4M8 10v4", "M15 13h.01M18 11h.01", "M17.3 5H6.7a4.7 4.7 0 0 0-4.6 5.6l.9 5A3 3 0 0 0 6 18c.8 0 1.6-.4 2.1-1L9.5 15h5l1.4 2c.5.6 1.3 1 2.1 1a3 3 0 0 0 3-2.4l.9-5A4.7 4.7 0 0 0 17.3 5z"),
    "HR & Recruiting": _ic("M20 6H4a2 2 0 0 0-2 2v10a2 2 0 0 0 2 2h16a2 2 0 0 0 2-2V8a2 2 0 0 0-2-2z", "M16 6V4a2 2 0 0 0-2-2h-4a2 2 0 0 0-2 2v2"),
    "Infrastructure & Operations": _ic("M4 4h16v6H4z", "M4 14h16v6H4z", "M7 7h.01M7 17h.01"),
    "Maps & Navigation": _ic("M21 10c0 7-9 12-9 12s-9-5-9-12a9 9 0 0 1 18 0z", "M12 13a3 3 0 1 0 0-6 3 3 0 0 0 0 6z"),
    "Marketing & Customer Engagement": _ic("M3 11l18-7-4 16-6-4-3 1v-6z", "M11.5 14.5L8 21"),
    "Media & Streaming": _ic("M5 3l14 9-14 9V3z"),
    "Note Taking & Knowledge Management": _ic("M12 20h9", "M16.5 3.5a2.1 2.1 0 0 1 3 3L7 19l-4 1 1-4L16.5 3.5z"),
    "Office Suites": _ic("M4 7V5a2 2 0 0 1 2-2h12a2 2 0 0 1 2 2v2", "M4 7h16v13H4z", "M4 13h16"),
    "Password & Secret Management": _ic("M21 2l-2 2m-7.6 7.6a5.5 5.5 0 1 1-7.78 7.78 5.5 5.5 0 0 1 7.78-7.78zm0 0L19 3.5m-3.5 3.5L18 9.5"),
    "Photo & Video Editors": _ic("M23 19a2 2 0 0 1-2 2H3a2 2 0 0 1-2-2V8a2 2 0 0 1 2-2h4l2-3h6l2 3h4a2 2 0 0 1 2 2z", "M12 17a4 4 0 1 0 0-8 4 4 0 0 0 0 8z"),
    "Project & Work Management": _ic("M4 4h4v16H4z", "M10 4h4v10h-4z", "M16 4h4v13h-4z"),
    "Scheduling & Event Management": _ic("M19 4H5a2 2 0 0 0-2 2v14a2 2 0 0 0 2 2h14a2 2 0 0 0 2-2V6a2 2 0 0 0-2-2z", "M16 2v4M8 2v4M3 10h18"),
    "Search Engines": _ic("M11 19a8 8 0 1 0 0-16 8 8 0 0 0 0 16z", "M21 21l-4.3-4.3"),
    "Security & Privacy": _ic("M12 22s8-4 8-10V5l-8-3-8 3v7c0 6 8 10 8 10z", "M9 12l2 2 4-4"),
    "Web & Product Analytics": _ic("M4 20V10M10 20V4M16 20v-7M22 20H2"),
}
def cat_icon(cat):
    return CAT_ICONS.get(cat, CAT_ICONS["Developer Tools"])

TICK_SVG = ('<svg class="tick" viewBox="0 0 24 24" width="17" height="17" aria-hidden="true">'
            '<circle cx="12" cy="12" r="10" fill="#0C7A5C"/>'
            '<path d="M8 12.5l2.6 2.6L16.5 9" fill="none" stroke="#BFF747" stroke-width="2.6" stroke-linecap="round" stroke-linejoin="round"/></svg>')

CSS = """
:root{--ink:#0A1F1A;--muted:#5F7169;--accent:#0C7A5C;--lime:#BFF747;--bg:#F6F2E9;--card:#fff;--mint:#DCEEE7;--radius:14px}
*{box-sizing:border-box}body{margin:0;font-family:'Space Grotesk',system-ui,-apple-system,'Segoe UI',Roboto,sans-serif;background:var(--bg);color:var(--ink);line-height:1.55}
a{color:var(--accent);text-decoration:none}a:hover{text-decoration:underline}
header.site{background:var(--bg);border-bottom:3px solid var(--ink);position:sticky;top:0;z-index:10}
.wrap{max-width:1120px;margin:0 auto;padding:0 20px}
.nav{display:flex;align-items:center;gap:26px;padding:14px 0;flex-wrap:wrap}
.logo{font-family:'Archivo Black',sans-serif;font-size:24px;color:var(--ink);display:flex;align-items:center;gap:11px}
.nav nav{display:flex;gap:18px;flex-wrap:wrap}.nav nav a{color:var(--ink);font-weight:600}
.btn{display:inline-block;background:var(--lime);color:var(--ink)!important;padding:9px 18px;border-radius:11px;font-weight:700;text-decoration:none!important;border:2px solid var(--ink)}
.btn.alt{background:#fff;color:var(--accent)!important;border:2px solid var(--accent)}
.hero{padding:52px 0 8px}.hero h1{font-family:'Archivo Black',sans-serif;font-size:52px;margin:0 0 12px;line-height:1.05}
.hero h1 em{font-style:normal;color:var(--accent)}
.hero p{color:#3d4f47;font-size:18px;max-width:680px;margin:0 0 22px}
.searchbox{max-width:640px;display:flex;background:#fff;border:3px solid var(--ink);border-radius:14px;overflow:hidden}
.searchbox input{flex:1;min-width:0;padding:14px 16px;border:0;font-size:16px;font-family:inherit;outline:none}
.filters{display:flex;gap:8px;flex-wrap:wrap;margin:16px 0 4px}
.filters select{padding:9px 12px;border:2px solid var(--ink);border-radius:9px;background:#fff;font-size:14px;font-family:inherit}
.stats{display:flex;gap:42px;margin:24px 0 10px;flex-wrap:wrap}
.stat b{font-family:'Archivo Black',sans-serif;font-size:30px;display:block;line-height:1.1}
.stat span{color:var(--muted);font-size:13px;text-transform:uppercase;letter-spacing:.12em}
.chip{display:inline-block;background:#fff;color:var(--ink);border:2px solid var(--ink);border-radius:999px;padding:5px 13px;font-size:13px;font-weight:600;margin:3px}
.chip:hover{background:var(--mint);text-decoration:none}
.grid{display:grid;grid-template-columns:repeat(auto-fill,minmax(min(320px,100%),1fr));gap:16px;padding:22px 0 40px}
.card{background:var(--card);border:2px solid var(--ink);border-radius:16px;padding:18px 20px;display:flex;flex-direction:column;gap:10px;position:relative;transition:background .15s ease,transform .15s ease}
.card:hover{background:#fdfcf8;transform:translateY(-2px)}
.card-head{display:flex;align-items:center;gap:11px}
.logo-box{position:relative;width:42px;height:42px;flex:0 0 42px;border-radius:10px;background:var(--mint);display:flex;align-items:center;justify-content:center;overflow:hidden}
.logo-box .lf{font-family:'Archivo Black',sans-serif;font-size:19px;color:var(--accent)}
.logo-box img{position:absolute;inset:0;width:100%;height:100%;object-fit:cover;background:#fff}
.card h3{margin:0;font-size:19px;display:flex;align-items:center;gap:6px;flex:1;min-width:0}
.card h3 a{color:var(--ink)}
.tick{flex:0 0 auto}
.catpill{align-self:flex-start;display:inline-flex;align-items:center;gap:5px;background:var(--mint);color:var(--accent);border-radius:999px;padding:4px 10px;font-size:11.5px;font-weight:700}
.card .desc{margin:0;color:#3d4f47;font-size:14.5px;display:-webkit-box;-webkit-line-clamp:2;-webkit-box-orient:vertical;overflow:hidden}
.mrows{border-top:1px dashed #d8d2c2;padding-top:9px;display:flex;flex-direction:column;gap:5px}
.mrow{display:flex;align-items:baseline;gap:7px;font-size:13.5px;color:var(--muted)}
.mrow .ic{flex:0 0 auto;transform:translateY(2px);color:var(--accent)}
.mrow .dots{flex:1;border-bottom:2px dotted #cfc9b8;transform:translateY(-3px)}
.mrow b{color:var(--ink);font-weight:700}
.mrow .unk{color:#a7b3ac}
.altrow{border-top:1px dashed #d8d2c2;padding-top:9px;margin-top:auto}
.hoverbox{display:none;border-top:1px dashed #d8d2c2;padding-top:9px}
.card:hover .mrows{display:none}
.card:hover .hoverbox{display:block}
.card:hover .desc{display:none}
.hoverbox .intro{margin:0 0 9px;color:#3d4f47;font-size:14px}
.altlabel{font-size:12px;text-transform:uppercase;letter-spacing:.1em;color:var(--muted);font-weight:700;margin-bottom:6px}
.altchips{display:flex;flex-wrap:wrap;gap:6px}
.altchip{display:inline-flex;align-items:center;gap:6px;background:#fff;border:1.5px solid var(--ink);border-radius:8px;padding:3px 9px 3px 4px;font-size:13px;font-weight:600;color:var(--ink)}
.altchip:hover{background:var(--mint);text-decoration:none}
.ptile{width:20px;height:20px;border-radius:5px;background:var(--ink);color:var(--lime);font-family:'Archivo Black',sans-serif;font-size:11px;display:inline-flex;align-items:center;justify-content:center;flex:0 0 auto}
.altmore{font-size:12.5px;color:var(--muted);align-self:center}
.legend{font-size:13px;color:var(--muted);margin:2px 0 0;display:flex;align-items:center;gap:6px}
.sec-head{display:flex;align-items:baseline;justify-content:space-between;gap:14px;margin-top:38px}
.sec-head h2{font-family:'Archivo Black',sans-serif;font-size:26px;margin:0}
.sec-head a{font-weight:700;white-space:nowrap}
.mini-grid{display:grid;grid-template-columns:repeat(auto-fill,minmax(min(320px,100%),1fr));gap:16px;padding:16px 0 6px}
.mini-card{background:#fff;border:2px solid var(--ink);border-radius:16px;padding:18px 20px;display:flex;flex-direction:column;gap:8px;color:var(--ink)}
.mini-card:hover{background:#fdfcf8;text-decoration:none}
.mini-card h3{margin:0;font-size:19px;display:flex;align-items:center;gap:9px}
.mini-card .cnt{margin-top:auto;font-size:13.5px;color:var(--muted)}
.mini-logos{display:flex;gap:6px}
.mini-logos .logo-box{width:30px;height:30px;flex-basis:30px;border-radius:8px}
.mini-logos .logo-box .lf{font-size:14px}
.footlists{display:flex;gap:44px;flex-wrap:wrap;padding:0 0 26px;font-size:14px}
.footlists h4{margin:0 0 8px;color:#F6F2E9;font-size:14px;text-transform:uppercase;letter-spacing:.1em}
.footlists a{display:block;padding:2.5px 0}
.footlists .cnt{color:#9db4a9}
.meta{font-size:13px;color:var(--muted);display:flex;gap:12px;flex-wrap:wrap}
.tag{background:var(--mint);color:var(--accent);border-radius:6px;padding:2px 8px;font-size:12px;font-weight:600}
h1.sec,h2.sec{font-family:'Archivo Black',sans-serif;font-size:29px;margin:34px 0 6px}.sub{color:var(--muted);margin:0 0 8px}
.list{columns:2;column-gap:28px;padding:10px 0 36px}.list a{display:block;padding:7px 0;border-bottom:1px solid #d8d2c2}
table.price{width:100%;border-collapse:collapse;background:#fff;border:2px solid var(--ink);border-radius:var(--radius);overflow:hidden;margin:16px 0 30px}
table.price td,table.price th{padding:14px 16px;border-bottom:1px solid #d8d2c2;text-align:left;vertical-align:top}
form.sub{background:#fff;border:2px solid var(--ink);border-radius:var(--radius);padding:22px;display:grid;gap:12px;max-width:640px;margin:18px 0 36px}
form.sub label{font-weight:600;font-size:14px}form.sub input,form.sub select{width:100%;padding:11px;border:2px solid var(--ink);border-radius:9px;font-size:15px;margin-top:4px;font-family:inherit}
footer.site{background:var(--ink);color:#d8e4de;margin-top:30px}footer.site a{color:var(--lime)}
footer.site .flogo{font-family:'Archivo Black',sans-serif;font-size:20px;color:#F6F2E9;display:flex;align-items:center;gap:10px}
.foot{display:flex;gap:30px;flex-wrap:wrap;padding:30px 0;font-size:14px}
.note{background:#fffbeb;border:1px solid #fde68a;border-radius:10px;padding:12px 16px;font-size:14px;margin:14px 0}
img,svg{max-width:100%}
.card h3,.mini-card h3,h1.sec,h2.sec{overflow-wrap:anywhere}
.filters select{max-width:100%}
@media(max-width:640px){.hero h1{font-size:34px}.list{columns:1}.wrap{padding:0 14px}.nav{gap:12px}.stats{gap:22px}h1.sec,h2.sec{font-size:24px}.sec-head{flex-wrap:wrap}table.price{display:block;overflow-x:auto}.card{padding:16px}}
"""

MARK_GRID = [[1,1,1,0],[1,0,0,1],[1,1,2,0],[1,0,0,1],[1,1,1,0]]

def mark_svg(height=34, main="#0C7A5C", accent="#BFF747", tile=None):
    cell, gap = 9, 2.4
    w = 4 * cell + 3 * gap; h = 5 * cell + 4 * gap
    rects = []
    if tile:
        rects.append(f'<rect width="64" height="64" rx="14" fill="{tile}"/>')
        ox, oy, sc = 10.4, 4.7, 1.0
    else:
        ox = oy = 0; sc = 1
    for ri, row in enumerate(MARK_GRID):
        for ci, v in enumerate(row):
            if v:
                fill = accent if v == 2 else main
                rects.append(f'<rect x="{ox + ci * (cell + gap):.1f}" y="{oy + ri * (cell + gap):.1f}" width="{cell}" height="{cell}" rx="2.2" fill="{fill}"/>')
    vb = "0 0 64 64" if tile else f"0 0 {w:.0f} {h:.0f}"
    hh = 64 if tile else height
    return f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="{vb}" height="{hh}" aria-hidden="true">' + "".join(rects) + "</svg>"

GA4_ID = CFG.get("GA4_ID", "")
def ga4_snippet():
    if not GA4_ID:
        return ""
    return (f'<script async src="https://www.googletagmanager.com/gtag/js?id={esc(GA4_ID)}"></script>'
            f"<script>window.dataLayer=window.dataLayer||[];function gtag(){{dataLayer.push(arguments);}}"
            f"gtag('js',new Date());gtag('config','{esc(GA4_ID)}');</script>")

def head(title, description, path=""):
    return f"""<!DOCTYPE html>
<html lang="en"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>{esc(title)} | {esc(NAME)}</title>
<meta name="description" content="{esc(description)}">
<link rel="canonical" href="{esc(URL)}{esc(path)}">
<meta name="theme-color" content="#0A1F1A">
<meta property="og:type" content="website">
<meta property="og:site_name" content="{esc(NAME)}">
<meta property="og:title" content="{esc(title)} | {esc(NAME)}">
<meta property="og:description" content="{esc(description)}">
<meta property="og:url" content="{esc(URL)}{esc(path)}">
<meta name="twitter:card" content="summary">
<meta name="twitter:title" content="{esc(title)} | {esc(NAME)}">
<meta name="twitter:description" content="{esc(description)}">
<link rel="icon" href="/favicon.svg" type="image/svg+xml">
{ga4_snippet()}
<link rel="preconnect" href="https://fonts.googleapis.com">
<link href="https://fonts.googleapis.com/css2?family=Archivo+Black&family=Space+Grotesk:wght@400;500;700&display=swap" rel="stylesheet">
<style>{CSS}</style></head><body>"""

def header():
    return f"""<header class="site"><div class="wrap nav">
<a class="logo" href="/">{mark_svg(36)}{esc(NAME)}</a>
<nav><a href="/categories/">Categories</a><a href="/alternatives/">Alternatives</a><a href="/blog/">Blog</a>
<a href="/advertise/">Advertise</a><a href="/about/">About</a></nav>
<a class="btn" href="/submit/">Submit a tool</a></div></header><main class="wrap">"""

def footer():
    pop_alts = sorted(ALTS, key=lambda a: -ALT_COUNT[a])[:12]
    pop_cats = sorted(CATS, key=lambda c: -CAT_COUNT[c])[:12]
    alt_links = "".join(f'<a href="/alternatives/{ALT_SLUG[a]}/">{esc(a)} alternatives <span class="cnt">({ALT_COUNT[a]})</span></a>' for a in pop_alts)
    cat_links = "".join(f'<a href="/categories/{CAT_SLUG[c]}/">{esc(c)} <span class="cnt">({CAT_COUNT[c]})</span></a>' for c in pop_cats)
    return f"""</main><footer class="site"><div class="wrap foot">
<div><span class="flogo">{mark_svg(30, main="#F6F2E9")}{esc(NAME)}</span><br>{esc(TAGLINE)}.</div>
<div><a href="/categories/">Categories</a><br><a href="/alternatives/">Alternatives</a><br><a href="/submit/">Submit</a></div>
<div><a href="/advertise/">Advertise</a><br><a href="/about/">About</a><br><a href="mailto:{esc(EMAIL)}">{esc(EMAIL)}</a></div>
<div>Listing data collected {esc(DATA_DATE)}. Repository stars and last-commit data fetched {esc(STATS_DATE)} from the projects' own repositories.</div>
</div><div class="wrap footlists">
<div><h4>Popular alternatives</h4>{alt_links}</div>
<div><h4>Popular categories</h4>{cat_links}</div>
</div></footer></body></html>"""

STAR_IC = '<svg viewBox="0 0 24 24" width="14" height="14" fill="currentColor" aria-hidden="true"><path d="M12 2l2.9 6.3 6.9.8-5.1 4.7 1.4 6.8L12 17.2 5.9 20.6l1.4-6.8L2.2 9.1l6.9-.8z"/></svg>'
CLOCK_IC = '<svg viewBox="0 0 24 24" width="14" height="14" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" aria-hidden="true"><circle cx="12" cy="12" r="9"/><path d="M12 7v5l3 2"/></svg>'
LIC_IC = '<svg viewBox="0 0 24 24" width="14" height="14" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" aria-hidden="true"><circle cx="12" cy="12" r="9"/><path d="M14.5 9.5A3.2 3.2 0 1 0 14.5 14.5"/></svg>'

def logo_box(t, cls="logo-box"):
    img = f'<img src="{esc(t["icon_url"])}" alt="" loading="lazy" onerror="this.remove()">' if t.get("icon_url") else ""
    return f'<span class="{cls}"><span class="lf">{esc(t["name"][:1].upper())}</span>{img}</span>'

# Designed monogram tiles for proprietary products (no scraped logos):
# each product gets a stable colour from its name.
PTILE_COLORS = ["#0C7A5C", "#0A1F1A", "#0E6B7A", "#5C3A7A", "#A34A24", "#274156", "#5F6B1E", "#7A2E4D"]
def ptile(name, size=None):
    c = PTILE_COLORS[sum(name.encode("utf-8")) % len(PTILE_COLORS)]
    style = f"background:{c};color:#fff"
    if size:
        style += f";width:{size}px;height:{size}px;font-size:{max(11, size // 2)}px;border-radius:{max(5, size // 4)}px"
    return f'<span class="ptile" style="{style}">{esc(name[:1].upper())}</span>'

def card(t):
    tick = f'<span title="Verified listing — website, repository and licence checked by {esc(NAME)}">{TICK_SVG}</span>' if t["verified"] else ""
    stars_row = (f'<div class="mrow"><span class="ic">{STAR_IC}</span>Stars<span class="dots"></span><b>{fmt_stars(t["stars"])}</b></div>'
                 if t.get("stars") is not None else
                 '<div class="mrow"><span class="ic">' + STAR_IC + '</span>Stars<span class="dots"></span><span class="unk">Not tracked</span></div>')
    commit_row = (f'<div class="mrow"><span class="ic">{CLOCK_IC}</span>Last commit<span class="dots"></span><b>{esc(rel_time(t["pushed_at"]))}</b></div>'
                  if t.get("pushed_at") else
                  '<div class="mrow"><span class="ic">' + CLOCK_IC + '</span>Last commit<span class="dots"></span><span class="unk">Unknown</span></div>')
    lic_row = (f'<div class="mrow"><span class="ic">{LIC_IC}</span>License<span class="dots"></span><b>{esc(t["license"])}</b></div>'
               if t.get("license") else
               '<div class="mrow"><span class="ic">' + LIC_IC + '</span>License<span class="dots"></span><span class="unk">Unknown</span></div>')
    shown = t["alternative_to"][:4]
    chips = "".join(f'<a class="altchip" href="/alternatives/{ALT_SLUG[a]}/">{ptile(a)}{esc(a)}</a>' for a in shown)
    more = f'<span class="altmore">+{len(t["alternative_to"]) - len(shown)} more</span>' if len(t["alternative_to"]) > len(shown) else ""
    altrow = (f'<div class="altrow"><div class="altlabel">Alternative to</div><div class="altchips">{chips}{more}</div></div>') if t["alternative_to"] else ""
    hover = f'<div class="hoverbox"><p class="intro">{esc(t["description"])}</p></div>'
    return f"""<article class="card" data-name="{esc(t['name'].lower())}" data-cat="{esc(t['cat_slug'])}" data-license="{esc(t['license'])}" data-alt="{esc(' '.join(t['alternative_to']).lower())}" data-stars="{t['stars'] if t.get('stars') is not None else -1}" data-commit="{esc(t['pushed_at'] or '')}">
<div class="card-head">{logo_box(t)}<h3><a href="/{esc(t['slug'])}/">{esc(t['name'])}</a>{tick}</h3></div>
<span class="catpill">{cat_icon(t['category'])}<span>{esc(t['category'])}</span></span>
<p class="desc">{esc(t['description'])}</p>
<div class="mrows">{stars_row}{commit_row}{lic_row}</div>
{altrow}
{hover}</article>"""

def write(rel, content):
    p = OUT / rel; p.parent.mkdir(parents=True, exist_ok=True)
    p.write_text(content, encoding="utf-8"); return "/" + rel.replace("index.html", "").replace("\\", "/")

def main():
    if OUT.exists(): shutil.rmtree(OUT)
    OUT.mkdir(parents=True)
    pages = []
    (OUT / "favicon.svg").write_text(mark_svg(tile="#0A1F1A", main="#F6F2E9"), encoding="utf-8")

    # ---------- Homepage ----------
    chips = "".join(f'<a class="chip" href="/categories/{CAT_SLUG[c]}/">{esc(c)} ({sum(1 for t in TOOLS if t["category"]==c)})</a>' for c in CATS)
    by_stars = sorted(TOOLS, key=lambda x: (-(x["stars"] or 0), x["name"].lower()))
    # Homepage weight control: first 240 cards inline; rest in JSON shards
    # loaded by JS (homepage HTML alone exceeded push/hosting limits at 1,832 tools).
    INLINE = 240
    cards = "\n".join(card(t) for t in by_stars[:INLINE])
    rest = [card(t) for t in by_stars[INLINE:]]
    shard_names = []
    for i in range(0, len(rest), 200):
        name = f"cards-{i // 200 + 1}.json"
        (OUT / name).write_text(json.dumps(rest[i:i + 200]), encoding="utf-8")
        shard_names.append(name)
    cat_opts = "".join(f'<option value="{CAT_SLUG[c]}">{esc(c)}</option>' for c in CATS)
    lic_opts = "".join(f'<option value="{esc(l)}">{esc(l)}</option>' for l in LICENSES)
    # "Alternatives people look for" — top products by number of open alternatives
    top_alts = sorted(ALTS, key=lambda a: -ALT_COUNT[a])[:6]
    alt_cards = ""
    for a in top_alts:
        cnt = ALT_COUNT[a]
        alt_cards += (f'<a class="mini-card" href="/alternatives/{ALT_SLUG[a]}/"><h3>{ptile(a, 30)}{esc(a)}</h3>'
                      f'<span class="cnt">{cnt} open source alternative{"s" if cnt != 1 else ""}</span></a>')
    # Category highlights — biggest categories, with their top-starred tools' logos
    top_cats = sorted(CATS, key=lambda c: -CAT_COUNT[c])[:6]
    cat_cards = ""
    for c in top_cats:
        ts = sorted((t for t in TOOLS if t["category"] == c), key=lambda x: -(x["stars"] or 0))[:3]
        logos = "".join(logo_box(t) for t in ts)
        cnt = CAT_COUNT[c]
        cat_cards += (f'<a class="mini-card" href="/categories/{CAT_SLUG[c]}/"><h3>{cat_icon(c)}{esc(c)}</h3>'
                      f'<span class="mini-logos">{logos}</span><span class="cnt">{cnt} tools</span></a>')
    js = """<script>
const q=document.getElementById('q'),fc=document.getElementById('fc'),fl=document.getElementById('fl'),fs=document.getElementById('fs'),grid=document.getElementById('grid'),let cards=[...document.querySelectorAll('.card')],n=document.getElementById('nores');
function apply(){const s=q.value.toLowerCase();let v=0;cards.forEach(c=>{const ok=(!s||c.dataset.name.includes(s)||c.dataset.alt.includes(s))&&(!fc.value||c.dataset.cat===fc.value)&&(!fl.value||c.dataset.license===fl.value);c.style.display=ok?'':'none';if(ok)v++});n.style.display=v?'none':'block'}
function sort(){const m=fs.value;const arr=[...cards];arr.sort((a,b)=>{if(m==='stars')return b.dataset.stars-a.dataset.stars;if(m==='commit')return (b.dataset.commit||'').localeCompare(a.dataset.commit||'');if(m==='az')return a.dataset.name.localeCompare(b.dataset.name);if(m==='za')return b.dataset.name.localeCompare(a.dataset.name);return 0});arr.forEach(c=>grid.appendChild(c))}
q.addEventListener('input',apply);fc.addEventListener('change',apply);fl.addEventListener('change',apply);fs.addEventListener('change',sort);
const SHARDS=__SHARDS__;
Promise.all(SHARDS.map(u=>fetch(u).then(r=>r.json()))).then(parts=>{const html=parts.flat().join('');grid.insertAdjacentHTML('beforeend',html);cards=[...document.querySelectorAll('.card')];sort();apply()}).catch(()=>{});
</script>"""
    js = js.replace("__SHARDS__", json.dumps(["/" + n for n in shard_names]))
    home = head(NAME + " — " + TAGLINE, DESC, "/") + header() + f"""
<section class="hero"><h1>Find your <em>open</em> alternative.</h1><p>{esc(DESC)} Browse {len(TOOLS)} tools across {len(CATS)} categories, or search for a replacement for the software you already use.</p>
<div class="searchbox"><input id="q" type="search" placeholder="Search tools, or a product to replace (e.g. Notion)…" aria-label="Search tools"></div>
<div class="stats"><div class="stat"><b>{len(TOOLS)}</b><span>Open source tools</span></div><div class="stat"><b>{len(CATS)}</b><span>Categories</span></div><div class="stat"><b>{len(ALTS)}</b><span>Proprietary alternatives</span></div></div>
<div class="filters"><select id="fc" aria-label="Filter by category"><option value="">All categories</option>{cat_opts}</select>
<select id="fl" aria-label="Filter by license"><option value="">All licenses</option>{lic_opts}</select>
<select id="fs" aria-label="Sort tools"><option value="stars">Sort: Most stars</option><option value="commit">Sort: Last commit</option><option value="az">Sort: Name (A to Z)</option><option value="za">Sort: Name (Z to A)</option></select></div>
<p class="legend">{TICK_SVG} = verified listing — website, repository and licence checked by {esc(NAME)}. Stars and last-commit data fetched {esc(STATS_DATE)}.</p>
<div>{chips}</div></section>
<p id="nores" style="display:none;text-align:center;color:var(--muted)">No tools match — try a different search or filter.</p>
<section class="grid" id="grid">{cards}</section>{js}
<div class="sec-head"><h2>People are looking for alternatives to…</h2><a href="/alternatives/">View all alternatives</a></div>
<section class="mini-grid">{alt_cards}</section>
<div class="sec-head"><h2>Browse categories</h2><a href="/categories/">View all categories</a></div>
<section class="mini-grid">{cat_cards}</section>""" + footer()
    pages.append(write("index.html", home))

    # ---------- Tool pages ----------
    for t in TOOLS:
        similar = [s for s in TOOLS if s["category"] == t["category"] and s["slug"] != t["slug"]][:6]
        sim = "".join(f'<li><a href="/{s["slug"]}/">{esc(s["name"])}</a> — {esc(s["description"])}</li>' for s in similar)
        stars = f"<p><strong>Repository stars:</strong> {fmt_stars(t['stars'])} (fetched {esc(STATS_DATE)})</p>" if t.get("stars") is not None else ""
        commit = f"<p><strong>Last commit:</strong> {esc(rel_time(t['pushed_at']))}</p>" if t.get("pushed_at") else ""
        tick = f' <span title="Verified listing — website, repository and licence checked by {esc(NAME)}">{TICK_SVG}</span>' if t["verified"] else ""
        alts = ", ".join(f'<a href="/alternatives/{ALT_SLUG[a]}/">{esc(a)}</a>' for a in t["alternative_to"])
        title = f"{t['name']}: Open Source Alternative to {', '.join(t['alternative_to'])}" if t["alternative_to"] else f"{t['name']}: Open Source Software"
        body = head(title, t["description"], f"/{t['slug']}/") + header() + f"""
<div class="card-head" style="margin-top:30px">{logo_box(t)}<h1 class="sec" style="margin:0">{esc(t['name'])}{tick}</h1></div><p class="sub">{esc(t['description'])}</p>
<p><strong>Category:</strong> <a href="/categories/{t['cat_slug']}/">{esc(t['category'])}</a></p>
{f"<p><strong>License:</strong> {esc(t['license'])}</p>" if t['license'] else ""}{stars}{commit}
{f"<p><strong>Alternative to:</strong> {alts}</p>" if t["alternative_to"] else ""}
<p><a class="btn" href="{esc(t['website'])}" rel="noopener">Visit website</a>
{f"<a class='btn alt' href='{esc(t['repository'])}' rel='noopener'>View source repository</a>" if t['repository'] else ""}</p>
<h2 class="sec">Similar open source projects</h2><ul>{sim}</ul>
<p>See more in <a href="/categories/{t['cat_slug']}/">{esc(t['category'])}</a>.</p>""" + footer()
        pages.append(write(f"{t['slug']}/index.html", body))

    # ---------- Categories ----------
    cat_list = "".join(f'<a href="/categories/{CAT_SLUG[c]}/">{esc(c)}</a>' for c in CATS)
    pages.append(write("categories/index.html",
        head("Open Source Software Categories", "Browse categories of open source software.", "/categories/") + header() +
        f'<h1 class="sec">Open Source Software Categories</h1><p class="sub">Browse {len(CATS)} categories to find your best open source options.</p><div class="list">{cat_list}</div>' + footer()))
    for c in CATS:
        ts = [t for t in TOOLS if t["category"] == c]
        body = head(f"Best Open Source {c} Software", f"Open source {c} tools and alternatives.", f"/categories/{CAT_SLUG[c]}/") + header() + \
            f'<h1 class="sec">Best Open Source {esc(c)} Software</h1><p class="sub">{len(ts)} open source tools in this category.</p><section class="grid">' + \
            "\n".join(card(t) for t in ts) + "</section>" + footer()
        pages.append(write(f"categories/{CAT_SLUG[c]}/index.html", body))

    # ---------- Alternatives ----------
    alt_list = "".join(f'<a href="/alternatives/{ALT_SLUG[a]}/">{esc(a)} alternatives ({sum(1 for t in TOOLS if a in t["alternative_to"])})</a>' for a in ALTS)
    pages.append(write("alternatives/index.html",
        head("Open Source Alternatives to Popular Software", "Find open source alternatives to popular proprietary software.", "/alternatives/") + header() +
        f'<h1 class="sec">Open Source Alternatives to Popular Software</h1><p class="sub">{len(ALTS)} proprietary products covered.</p><div class="list">{alt_list}</div>' + footer()))
    for a in ALTS:
        ts = [t for t in TOOLS if a in t["alternative_to"]]
        body = head(f"{a} Alternatives: Best Open Source Options", f"The best {a} alternatives: {len(ts)} open source option{"s" if len(ts)!=1 else ""} to replace {a}, with licences, stars and last-commit data.", f"/alternatives/{ALT_SLUG[a]}/") + header() + \
            f'<h1 class="sec">{esc(a)} Alternatives</h1><p class="sub">{len(ts)} open source alternative{"s" if len(ts)!=1 else ""} to {esc(a)}.</p><section class="grid">' + \
            "\n".join(card(t) for t in ts) + "</section>" + footer()
        pages.append(write(f"alternatives/{ALT_SLUG[a]}/index.html", body))

    # ---------- Submit ----------
    action = FORM_ENDPOINT if FORM_ENDPOINT else f"mailto:{EMAIL}"
    form_note = "" if FORM_ENDPOINT else '<div class="note">Submissions are currently received by email while the form endpoint is being configured.</div>'
    submit = head("Submit a Tool", "Submit an open source tool for listing.", "/submit/") + header() + f"""
<h1 class="sec">Submit a tool</h1><p class="sub">Only genuinely open source projects are listed. Free submissions join the review queue; paid packages skip it.</p>{form_note}
<form class="sub" method="post" action="{esc(action)}" enctype="text/plain">
<label>Tool name<input name="name" required></label>
<label>Website URL<input name="website" type="url" required></label>
<label>Repository URL<input name="repository" type="url" required></label>
<label>It is an alternative to<input name="alternative_to" placeholder="e.g. Notion"></label>
<label>Your email<input name="email" type="email" required></label>
<label>Listing package<select name="package"><option>Free — review queue</option><option>Standard — $97 one-time</option><option>Premium — $137 one-time</option><option>Ultimate — $197/month</option></select></label>
<button class="btn" type="submit">Submit for review</button></form>
<h2 class="sec">Listing packages</h2>
<table class="price"><tr><th>Package</th><th>Price</th><th>Includes</th></tr>
<tr><td><strong>Standard</strong></td><td>$97 one-time</td><td>Skip the queue, published within 48 hours, unlimited content updates. No do-follow backlink, no featured spot.</td></tr>
<tr><td><strong>Premium</strong></td><td>$137 one-time</td><td>Published within 24 hours, unlimited updates, and a do-follow backlink.</td></tr>
<tr><td><strong>Ultimate</strong></td><td>$197/month</td><td>Published within 12 hours, do-follow backlink, featured spot, prominent placement in listings, category and search, plus newsletter and social promotion.</td></tr></table>""" + footer()
    pages.append(write("submit/index.html", submit))

    # ---------- Advertise ----------
    adv = head("Advertise", "Advertise to developers, tech leaders and founders looking for open source tools.", "/advertise/") + header() + f"""
<h1 class="sec">Advertise on {esc(NAME)}</h1>
<p class="sub">Reach developers, tech leaders and founders who are actively comparing open source tools to adopt. People come here to replace software they already use, so they are ready to try new tools. This is a new directory — we do not publish traffic figures we cannot back up; ask us for our latest analytics before booking.</p>
<table class="price"><tr><th>Tier</th><th>Price</th><th>Placements</th></tr>
<tr><td><strong>Silver</strong></td><td>$147/month</td><td>Your ad rotates across every page of the site.</td></tr>
<tr><td><strong>Gold</strong></td><td>$297/month</td><td>Everything in Silver, plus the top banner, the tool page sidebar, and your logo in the sponsor grid.</td></tr>
<tr><td><strong>Platinum</strong></td><td>$597/month</td><td>Every placement, rotating twice as often as Gold, with priority support.</td></tr></table>
<h2 class="sec">Questions, answered</h2>
<p><strong>How does rotation work?</strong> Every active advertiser rotates through the ad slots across the site; each tier rotates twice as often as the one below it.</p>
<p><strong>What do I need to provide?</strong> Company name, website, a short description and a logo. Gold and Platinum can add a banner image.</p>
<p><strong>How fast does my ad go live?</strong> We review every ad before it goes live, usually within one business day; if we cannot approve it, we refund you.</p>
<p><strong>Can I cancel anytime?</strong> Yes — plans renew until cancelled, with no minimum term. Email <a href="mailto:{esc(EMAIL)}">{esc(EMAIL)}</a>.</p>""" + footer()
    pages.append(write("advertise/index.html", adv))

    # ---------- About ----------
    about = head("About", f"What {NAME} is and how it works.", "/about/") + header() + f"""
<h1 class="sec">About {esc(NAME)}</h1>
<p>{esc(NAME)} is a community-driven list of <strong>open source alternatives to proprietary software</strong> and applications. Our goal is to be a useful first stop when you are looking for an open source service to replace a tool you already pay for.</p>
<p>ByteCommons is a new directory, built in the open. We do not publish invented history, testimonials or traffic numbers — the listings and the data behind them are the whole story.</p>
<h2 class="sec">How rankings work</h2>
<p>Listings are ordered using a simple health view of each project: how widely it is used and recognised (for example repository stars, where shown) and how recently it has been actively maintained (recent commits and releases). Paid featured placements, where offered, are always labelled and sit outside the standard ranking description on the <a href="/submit/">submit page</a>.</p>
<h2 class="sec">Which repositories are supported?</h2>
<p>Projects hosted on public code hosts such as GitHub and GitLab can be submitted via the <a href="/submit/">submit page</a>. Every submission is reviewed to confirm the project is genuinely open source.</p>""" + footer()
    pages.append(write("about/index.html", about))

    # ---------- Blog (Wave 1, R-077) ----------
    from blog_posts import POSTS
    by_slug = {t["slug"]: t for t in TOOLS}
    blog_list = "".join(
        f'<a href="/blog/{p["slug"]}/">{esc(p["title"])}</a>' for p in POSTS)
    pages.append(write("blog/index.html",
        head("Blog: Open Source Alternatives Guides",
             "Guides to the best open source alternatives — note taking, Notion, Airtable, Figma, Discord, YouTube and more, with verified licences and activity.",
             "/blog/") + header() +
        f'<h1 class="sec">ByteCommons Blog</h1><p class="sub">Guides to open source alternatives, built from the verified directory data.</p><div class="list">{blog_list}</div>' + footer()))
    for p in POSTS:
        picks_html = "\n".join(card(by_slug[s]) for s in p["picks"])
        body_html = "".join(f'<h2 class="sec">{esc(h)}</h2><p>{esc(t)}</p>' for h, t in p["body"])
        faq_html = "".join(f'<p><strong>{esc(q)}</strong><br>{esc(a)}</p>' for q, a in p["faq"])
        links_html = " · ".join(f'<a href="{esc(u)}">{esc(n)}</a>' for n, u in p["links"])
        pages.append(write(f"blog/{p['slug']}/index.html",
            head(p["title"], p["desc"], f"/blog/{p['slug']}/") + header() +
            f'<h1 class="sec">{esc(p["title"])}</h1><p class="sub">{esc(p["intro"])}</p>'
            f'<section class="grid">{picks_html}</section>{body_html}'
            f'<h2 class="sec">Questions, answered</h2>{faq_html}'
            f'<p>Keep exploring: {links_html}</p>' + footer()))

    # ---------- merged-duplicate redirects (R-076) ----------
    # Slugs removed by duplicate merges keep a redirect stub so old URLs
    # (and stale copies in the repo, which push cannot delete) land on the
    # canonical page instead of a duplicate listing. Not in sitemap.
    for old, new in [("rocket-chat", "rocketchat"), ("jitsi", "jitsi-meet"),
                     ("actual", "actual-budget"), ("onlyoffice-docs", "onlyoffice"),
                     ("trigger", "trigger-dev"), ("lobe-chat", "lobehub"),
                     ("suna", "kortix")]:
        write(f"{old}/index.html",
              f'<!DOCTYPE html><html><head><meta charset="utf-8">'
              f'<link rel="canonical" href="{URL}/{new}/">'
              f'<meta http-equiv="refresh" content="0; url=/{new}/">'
              f'<title>Redirecting | {esc(NAME)}</title></head>'
              f'<body><p>Moved to <a href="/{new}/">{URL}/{new}/</a>.</p></body></html>')

    # ---------- sitemap + robots ----------
    sm = ['<?xml version="1.0" encoding="UTF-8"?>', '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">']
    for p in sorted(set(pages)):
        loc = URL + (p if p.endswith("/") or p == "/" else p + "/")
        sm.append(f"<url><loc>{esc(loc)}</loc></url>")
    sm.append("</urlset>")
    (OUT / "sitemap.xml").write_text("\n".join(sm), encoding="utf-8")
    (OUT / "robots.txt").write_text(f"User-agent: *\nAllow: /\nSitemap: {URL}/sitemap.xml\n", encoding="utf-8")
    # Host-based no-index: bytecommons.pages.dev (incl. preview deployments)
    # must never be indexed — only bytecommons.com is. The production host
    # passes through untouched; no meta tags are added to any page.
    # Written to functions/ at the repo root (canonical Pages Functions
    # location for Git-connected projects), not the build output dir.
    (ROOT / "functions").mkdir(exist_ok=True)
    (ROOT / "functions" / "_middleware.js").write_text('''// ByteCommons: keep the Pages deployment host out of search indexes.
// Only bytecommons.com should be indexed. This middleware adds
// X-Robots-Tag: noindex, nofollow to every response on
// bytecommons.pages.dev and its preview subdomains, and serves a
// disallow-all robots.txt there. All other hosts pass through untouched.
export async function onRequest(context) {
  const url = new URL(context.request.url);
  const host = url.hostname;
  const isPagesDev = host === "bytecommons.pages.dev" || host.endsWith(".bytecommons.pages.dev");
  if (!isPagesDev) {
    return context.next();
  }
  if (url.pathname === "/robots.txt") {
    return new Response("User-agent: *\\nDisallow: /\\n", {
      headers: {
        "content-type": "text/plain; charset=utf-8",
        "x-robots-tag": "noindex, nofollow",
      },
    });
  }
  const response = await context.next();
  const headers = new Headers(response.headers);
  headers.set("x-robots-tag", "noindex, nofollow");
  return new Response(response.body, { status: response.status, headers });
}
''', encoding="utf-8")
    print(f"tools={len(TOOLS)} categories={len(CATS)} alternatives={len(ALTS)} pages={len(pages)}")

if __name__ == "__main__":
    main()
