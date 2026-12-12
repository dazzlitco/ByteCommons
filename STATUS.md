# OpenAlternative Clone — STATUS

Last updated: 2026-12-06

## Current state (2026-12-06)
- CATALOGUE: **890 tools** / 33 categories / **1,940 pages** / 1,011 proprietary products (862 from the import + 28 from the R-062 top-up pass, 2026-12-12; upstream sitemap listed 875 at the diff, 20 of 48 candidates were slug variants already carried, nothing deleted). Import history (R-055 + R-056 + R-057): 862 tools / 33 categories / 1,888 pages; 754 of 769 imported tools carry "alternative to" mappings (15 had none on their source pages); distinct proprietary products 80 → **987**. All pushed to GitHub and verified live on bytecommons.pages.dev.
- HOMEPAGE + CARD REDESIGN DONE (R-058): cards now carry project logos, verified ticks (website+repo+licence checked; all 862 tools since the R-060 licence merge), category icons, and Stars / Last commit / License rows from the projects' own repositories (850/862 verified, fetched 2026-12-07); hover reveals the intro; the "Alternative to" chips row is ALWAYS visible on the card (R-059 fix after the user could not see it — it was hover-only), with designed colour monogram tiles per product; homepage sorts by stars by default with a Sort control, plus alternatives/categories highlight sections. Pushed and verified live.
- IMPORTED LINK FIX DONE (R-056): all 769 imported tools now carry their real project website + repository URLs (extracted from the source pages; utm params stripped; 25 affiliate-redirect cases use the repository URL). Rebuilt, pushed and verified live.
- FINAL NAME LOCKED: **ByteCommons** — bytecommons.com (locked by user 2026-12-06, R-048; AltSift was reopened and dropped the same day, R-033). Brand kit built and delivered (R-048); homepage design approved (R-050).
- Site rebranded (AltSift → ByteCommons) and rebuilt, verified: 205 pages, 0 old-brand traces, 0 dead links (3,568 checked), screenshot QA passed (R-051).
- GitHub repo renamed by user to https://github.com/dazzlitco/ByteCommons; rebrand PUSHED and read-back verified 2026-12-06 (R-053): main head 9dc90c7dde2703db108bfd55e105890b2265edde. STATUS.md + RECORD_REGISTER.md mirrored at repo root.
- LIVE ON THE REAL DOMAIN (R-061, 2026-12-12): https://bytecommons.com/ — registered and attached by the user, verified live by Muse; www/http 301 to the https apex. Cloudflare Pages deployment also at https://bytecommons.pages.dev/ (since 2026-12-06, R-054) — set to NO-INDEX via host-based middleware (R-063): X-Robots-Tag noindex/nofollow + disallow-all robots.txt on the pages.dev host and previews; bytecommons.com untouched and the only indexable host. LAUNCH SEO PACK DONE (R-064, 2026-12-12): GSC property + sitemap submitted, Bing Webmaster Tools added (both by the user; Ahrefs Webmaster Tools next on the user's side); GA4 G-4Z0V8WSFQ1 injected site-wide by the builder — verified on all 1,940 pages and live.
- PENDING: user registers bytecommons.com on Spaceship and attaches it as the Pages custom domain (canonical URLs already point at bytecommons.com — no rebuild needed).
- The 22-tool OSSAlt draft is largely superseded by the R-055 import (overlapping tools already imported); draft retained for the record.

## What this is
A fork/rebrand launch of a directory like openalternative.co — a community-driven directory of open source alternatives to proprietary software, monetised by site-wide ads and paid submissions.

## Decision made
- 2026-11-22: User chose "Fork it and rebrand it for launch" over a clean rebuild or a scope-only plan.
- Monetisation model reviewed (from OpenAlternative's live pages): ads Silver $147/mo, Gold $297/mo, Platinum $597/mo (claimed 220k monthly visitors); paid submissions Standard $97 one-time, Premium $137, Ultimate $197/mo.

## Blocker discovered 2026-11-22 (changes the fork plan)
- The upstream GitHub repo `piotrkulpinski/openalternative` no longer contains the Next.js platform code. Its README (read as plain text) states the repo has been repurposed as a curated awesome-list, and the original directory boilerplate is now sold as Dirstarter.
- Current repo content: an awesome-list — 865 projects, 85 categories, CC0 license for the list. That list is usable as seed data.
- The full clone pulled locally failed an execution-risk check. No code was run, built, installed, or executed from it, and no git commands will be run inside it without the user's explicit plain-words approval.
- Therefore "fork + rebrand" cannot proceed from that repo as originally assumed.

## Route decision — LOCKED 2026-11-22
User chose route 3: **build clean from scratch using the list data.** No Dirstarter purchase, no Mkdirs boilerplate.

## Build plan (v1 MVP) — BUILT + VERIFIED LOCALLY 2026-11-22 (R-007)
- DONE: Clean static-generated directory site built from scratch in ~/workspace/openalternative-site/ (builder build.py + config.json + data/tools.json; generated deploy root is ~/workspace/openalternative-site/site/). Cloudflare Pages pattern.
- DONE: Brand held in a single config (~/workspace/openalternative-site/config.json, placeholder "Altora" / https://example.com) — one-place rename, documented in that project's README.md.
- DONE: Pages — homepage with search + category/license filters and tool grid, 93 tool detail pages, categories index + 26 category pages, alternatives index + 80 alternative pages, submit page, advertise page (ads $147/$297/$597/mo, submissions $97/$137/$197/mo), about page, sitemap.xml, robots.txt, favicon.svg. 205 HTML pages total. (Newsletter signup from the original plan was not included in v1; submit form uses FORM_ENDPOINT="" with a mailto fallback.)
- DONE: Seed data — 93 real open source projects sourced from public web pages (openalternative.co public pages), data date 2026-11-22; descriptions are short original summaries; star counts omitted where not verified rather than invented. The locally cloned repos were NOT used (see blocker above).
- DONE: Verification — builder ran clean; sampled pages all returned HTTP 200 locally; internal-link check found 0 dead links; homepage search JS confirmed present.
- Push to GitHub: initial AltSift push 2026-11-23 (R-029); ByteCommons rebrand pushed 2026-12-06 (R-053). Deployment (Cloudflare Pages + bytecommons.com) is the next step once the domain is registered.
- v2 (later, not v1): database/auth, live GitHub sync, Stripe checkout for paid submissions/ads, newsletter signup.

## Also awaiting user
- The 22-tool OSSAlt draft decision (apply all / apply with flagged exclusions).
- Niche is general open-source alternatives by default (matches the list data); user can narrow later

## Next step
User registers bytecommons.com on Spaceship → deploy the ByteCommons repo to Cloudflare Pages (output dir `site`) → attach bytecommons.com → verify live end-to-end.
