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
LICENSES = sorted({t["license"] for t in TOOLS if t["license"]})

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
.searchbox input{flex:1;padding:14px 16px;border:0;font-size:16px;font-family:inherit;outline:none}
.filters{display:flex;gap:8px;flex-wrap:wrap;margin:16px 0 4px}
.filters select{padding:9px 12px;border:2px solid var(--ink);border-radius:9px;background:#fff;font-size:14px;font-family:inherit}
.stats{display:flex;gap:42px;margin:24px 0 10px;flex-wrap:wrap}
.stat b{font-family:'Archivo Black',sans-serif;font-size:30px;display:block;line-height:1.1}
.stat span{color:var(--muted);font-size:13px;text-transform:uppercase;letter-spacing:.12em}
.chip{display:inline-block;background:#fff;color:var(--ink);border:2px solid var(--ink);border-radius:999px;padding:5px 13px;font-size:13px;font-weight:600;margin:3px}
.chip:hover{background:var(--mint);text-decoration:none}
.grid{display:grid;grid-template-columns:repeat(auto-fill,minmax(300px,1fr));gap:16px;padding:22px 0 40px}
.card{background:var(--card);border:2px solid var(--ink);border-radius:16px;padding:20px;display:flex;flex-direction:column;gap:8px}
.card h3{margin:0;font-size:19px}.card h3 a{color:var(--ink)}
.card p{margin:0;color:#3d4f47;font-size:14.5px;flex:1}
.meta{font-size:13px;color:var(--muted);display:flex;gap:12px;flex-wrap:wrap}
.tag{background:var(--mint);color:var(--accent);border-radius:6px;padding:2px 8px;font-size:12px;font-weight:600}
h2.sec{font-family:'Archivo Black',sans-serif;font-size:29px;margin:34px 0 6px}.sub{color:var(--muted);margin:0 0 8px}
.list{columns:2;column-gap:28px;padding:10px 0 36px}.list a{display:block;padding:7px 0;border-bottom:1px solid #d8d2c2}
table.price{width:100%;border-collapse:collapse;background:#fff;border:2px solid var(--ink);border-radius:var(--radius);overflow:hidden;margin:16px 0 30px}
table.price td,table.price th{padding:14px 16px;border-bottom:1px solid #d8d2c2;text-align:left;vertical-align:top}
form.sub{background:#fff;border:2px solid var(--ink);border-radius:var(--radius);padding:22px;display:grid;gap:12px;max-width:640px;margin:18px 0 36px}
form.sub label{font-weight:600;font-size:14px}form.sub input,form.sub select{width:100%;padding:11px;border:2px solid var(--ink);border-radius:9px;font-size:15px;margin-top:4px;font-family:inherit}
footer.site{background:var(--ink);color:#d8e4de;margin-top:30px}footer.site a{color:var(--lime)}
footer.site .flogo{font-family:'Archivo Black',sans-serif;font-size:20px;color:#F6F2E9;display:flex;align-items:center;gap:10px}
.foot{display:flex;gap:30px;flex-wrap:wrap;padding:30px 0;font-size:14px}
.note{background:#fffbeb;border:1px solid #fde68a;border-radius:10px;padding:12px 16px;font-size:14px;margin:14px 0}
@media(max-width:640px){.hero h1{font-size:34px}.list{columns:1}}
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

def head(title, description, path=""):
    return f"""<!DOCTYPE html>
<html lang="en"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>{esc(title)} | {esc(NAME)}</title>
<meta name="description" content="{esc(description)}">
<link rel="canonical" href="{esc(URL)}{esc(path)}">
<link rel="icon" href="/favicon.svg" type="image/svg+xml">
<link rel="preconnect" href="https://fonts.googleapis.com">
<link href="https://fonts.googleapis.com/css2?family=Archivo+Black&family=Space+Grotesk:wght@400;500;700&display=swap" rel="stylesheet">
<style>{CSS}</style></head><body>"""

def header():
    return f"""<header class="site"><div class="wrap nav">
<a class="logo" href="/">{mark_svg(36)}{esc(NAME)}</a>
<nav><a href="/categories/">Categories</a><a href="/alternatives/">Alternatives</a>
<a href="/advertise/">Advertise</a><a href="/about/">About</a></nav>
<a class="btn" href="/submit/">Submit a tool</a></div></header><main class="wrap">"""

def footer():
    return f"""</main><footer class="site"><div class="wrap foot">
<div><span class="flogo">{mark_svg(30, main="#F6F2E9")}{esc(NAME)}</span><br>{esc(TAGLINE)}.</div>
<div><a href="/categories/">Categories</a><br><a href="/alternatives/">Alternatives</a><br><a href="/submit/">Submit</a></div>
<div><a href="/advertise/">Advertise</a><br><a href="/about/">About</a><br><a href="mailto:{esc(EMAIL)}">{esc(EMAIL)}</a></div>
<div>Listing data collected {esc(DATA_DATE)}. Star counts, where shown, are as listed publicly on that date.</div>
</div></footer></body></html>"""

def card(t):
    stars = f"<span>★ {t['stars']:,}</span>" if t.get("stars") else ""
    alts = "".join(f'<span class="tag">Alt to {esc(a)}</span>' for a in t["alternative_to"])
    return f"""<article class="card" data-name="{esc(t['name'].lower())}" data-cat="{esc(t['cat_slug'])}" data-license="{esc(t['license'])}" data-alt="{esc(' '.join(t['alternative_to']).lower())}">
<h3><a href="/{esc(t['slug'])}/">{esc(t['name'])}</a></h3><p>{esc(t['description'])}</p>
<div class="meta">{stars}{f"<span>License: {esc(t['license'])}</span>" if t['license'] else ""}<span>{esc(t['category'])}</span></div>
<div>{alts}</div></article>"""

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
    cards = "\n".join(card(t) for t in sorted(TOOLS, key=lambda x: x["name"].lower()))
    cat_opts = "".join(f'<option value="{CAT_SLUG[c]}">{esc(c)}</option>' for c in CATS)
    lic_opts = "".join(f'<option value="{esc(l)}">{esc(l)}</option>' for l in LICENSES)
    js = """<script>
const q=document.getElementById('q'),fc=document.getElementById('fc'),fl=document.getElementById('fl'),cards=[...document.querySelectorAll('.card')],n=document.getElementById('nores');
function apply(){const s=q.value.toLowerCase();let v=0;cards.forEach(c=>{const ok=(!s||c.dataset.name.includes(s)||c.dataset.alt.includes(s))&&(!fc.value||c.dataset.cat===fc.value)&&(!fl.value||c.dataset.license===fl.value);c.style.display=ok?'':'none';if(ok)v++});n.style.display=v?'none':'block'}
q.addEventListener('input',apply);fc.addEventListener('change',apply);fl.addEventListener('change',apply);
</script>"""
    home = head(NAME + " — " + TAGLINE, DESC, "/") + header() + f"""
<section class="hero"><h1>Find your <em>open</em> alternative.</h1><p>{esc(DESC)} Browse {len(TOOLS)} tools across {len(CATS)} categories, or search for a replacement for the software you already use.</p>
<div class="searchbox"><input id="q" type="search" placeholder="Search tools, or a product to replace (e.g. Notion)…" aria-label="Search tools"></div>
<div class="stats"><div class="stat"><b>{len(TOOLS)}</b><span>Open source tools</span></div><div class="stat"><b>{len(CATS)}</b><span>Categories</span></div><div class="stat"><b>{len(ALTS)}</b><span>Proprietary alternatives</span></div></div>
<div class="filters"><select id="fc" aria-label="Filter by category"><option value="">All categories</option>{cat_opts}</select>
<select id="fl" aria-label="Filter by license"><option value="">All licenses</option>{lic_opts}</select></div>
<div>{chips}</div></section>
<p id="nores" style="display:none;text-align:center;color:var(--muted)">No tools match — try a different search or filter.</p>
<section class="grid">{cards}</section>{js}""" + footer()
    pages.append(write("index.html", home))

    # ---------- Tool pages ----------
    for t in TOOLS:
        similar = [s for s in TOOLS if s["category"] == t["category"] and s["slug"] != t["slug"]][:6]
        sim = "".join(f'<li><a href="/{s["slug"]}/">{esc(s["name"])}</a> — {esc(s["description"])}</li>' for s in similar)
        stars = f"<p><strong>GitHub stars:</strong> {t['stars']:,} (as listed on {esc(DATA_DATE)})</p>" if t.get("stars") else ""
        alts = ", ".join(f'<a href="/alternatives/{ALT_SLUG[a]}/">{esc(a)}</a>' for a in t["alternative_to"])
        title = f"{t['name']}: Open Source Alternative to {', '.join(t['alternative_to'])}" if t["alternative_to"] else f"{t['name']}: Open Source Software"
        body = head(title, t["description"], f"/{t['slug']}/") + header() + f"""
<h2 class="sec">{esc(t['name'])}</h2><p class="sub">{esc(t['description'])}</p>
<p><strong>Category:</strong> <a href="/categories/{t['cat_slug']}/">{esc(t['category'])}</a></p>
{f"<p><strong>License:</strong> {esc(t['license'])}</p>" if t['license'] else ""}{stars}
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
        f'<h2 class="sec">Categories</h2><p class="sub">Browse {len(CATS)} categories to find your best open source options.</p><div class="list">{cat_list}</div>' + footer()))
    for c in CATS:
        ts = [t for t in TOOLS if t["category"] == c]
        body = head(f"Best Open Source {c} Software", f"Open source {c} tools and alternatives.", f"/categories/{CAT_SLUG[c]}/") + header() + \
            f'<h2 class="sec">{esc(c)}</h2><p class="sub">{len(ts)} open source tools in this category.</p><section class="grid">' + \
            "\n".join(card(t) for t in ts) + "</section>" + footer()
        pages.append(write(f"categories/{CAT_SLUG[c]}/index.html", body))

    # ---------- Alternatives ----------
    alt_list = "".join(f'<a href="/alternatives/{ALT_SLUG[a]}/">{esc(a)} alternatives ({sum(1 for t in TOOLS if a in t["alternative_to"])})</a>' for a in ALTS)
    pages.append(write("alternatives/index.html",
        head("Open Source Software Alternatives", "Find open source alternatives to popular proprietary software.", "/alternatives/") + header() +
        f'<h2 class="sec">Alternatives to popular software</h2><p class="sub">{len(ALTS)} proprietary products covered.</p><div class="list">{alt_list}</div>' + footer()))
    for a in ALTS:
        ts = [t for t in TOOLS if a in t["alternative_to"]]
        body = head(f"Open Source Alternatives to {a}", f"The best open source alternatives to {a}.", f"/alternatives/{ALT_SLUG[a]}/") + header() + \
            f'<h2 class="sec">Open source alternatives to {esc(a)}</h2><p class="sub">{len(ts)} open source alternative{"s" if len(ts)!=1 else ""} to {esc(a)}.</p><section class="grid">' + \
            "\n".join(card(t) for t in ts) + "</section>" + footer()
        pages.append(write(f"alternatives/{ALT_SLUG[a]}/index.html", body))

    # ---------- Submit ----------
    action = FORM_ENDPOINT if FORM_ENDPOINT else f"mailto:{EMAIL}"
    form_note = "" if FORM_ENDPOINT else '<div class="note">Submissions are currently received by email while the form endpoint is being configured.</div>'
    submit = head("Submit a Tool", "Submit an open source tool for listing.", "/submit/") + header() + f"""
<h2 class="sec">Submit a tool</h2><p class="sub">Only genuinely open source projects are listed. Free submissions join the review queue; paid packages skip it.</p>{form_note}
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
<h2 class="sec">Advertise on {esc(NAME)}</h2>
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
<h2 class="sec">About {esc(NAME)}</h2>
<p>{esc(NAME)} is a community-driven list of <strong>open source alternatives to proprietary software</strong> and applications. Our goal is to be a useful first stop when you are looking for an open source service to replace a tool you already pay for.</p>
<p>ByteCommons is a new directory, built in the open. We do not publish invented history, testimonials or traffic numbers — the listings and the data behind them are the whole story.</p>
<h2 class="sec">How rankings work</h2>
<p>Listings are ordered using a simple health view of each project: how widely it is used and recognised (for example repository stars, where shown) and how recently it has been actively maintained (recent commits and releases). Paid featured placements, where offered, are always labelled and sit outside the standard ranking description on the <a href="/submit/">submit page</a>.</p>
<h2 class="sec">Which repositories are supported?</h2>
<p>Projects hosted on public code hosts such as GitHub and GitLab can be submitted via the <a href="/submit/">submit page</a>. Every submission is reviewed to confirm the project is genuinely open source.</p>""" + footer()
    pages.append(write("about/index.html", about))

    # ---------- sitemap + robots ----------
    sm = ['<?xml version="1.0" encoding="UTF-8"?>', '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">']
    for p in sorted(set(pages)):
        loc = URL + (p if p.endswith("/") or p == "/" else p + "/")
        sm.append(f"<url><loc>{esc(loc)}</loc></url>")
    sm.append("</urlset>")
    (OUT / "sitemap.xml").write_text("\n".join(sm), encoding="utf-8")
    (OUT / "robots.txt").write_text(f"User-agent: *\nAllow: /\nSitemap: {URL}/sitemap.xml\n", encoding="utf-8")
    print(f"tools={len(TOOLS)} categories={len(CATS)} alternatives={len(ALTS)} pages={len(pages)}")

if __name__ == "__main__":
    main()
