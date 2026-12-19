# ByteCommons — Status
Updated 2026-12-19.

## Live state
- https://bytecommons.com/ LIVE since 2026-12-12 (Cloudflare Pages, repo dazzlitco/ByteCommons, output `site`; pages.dev no-indexed).
- Catalogue: **1,933 tools, 33 categories, 1,501 proprietary products, 3,498 pages** (sitemap = builder pages).
- Zero "License Unknown"; every licence verified from the tool's own repo; unverifiable held, never guessed.
- GA4 G-4Z0V8WSFQ1 site-wide; GSC + Bing submitted (Ahrefs pending, owner's side).
- Homepage: 240 cards inline + JSON shards (cards-N.json) streamed by JS — search/filter/sort over all tools.
- Blog: 24 articles (Wave 1 KD<=20 + Wave 2 KD 21-35). Wave 3 PARKED until Search Console impressions (user).
- Daily listing sync cron ~07:17 PT (openalternative.co diff, auto-import worthy new, report here).
- Weekly source screening cron Mondays ~08:19 PT (.fyi + Vendrato + ossalt diff, import worthy, report; quiet no-change) (R-094).

## Source imports (tracker: SOURCE_IMPORT_TRACKER.md)
- Done: openalternative.co base+top-ups+daily sync; AlternativeTo pilot 173; opensourcealternative.to 158; opensourcealternatives.to 160; ossalt.com 5; awesome-selfhosted 463 (Wave 1 200 + Wave 2 263, parked 0, reconciled 276=263+8+5); european-alternatives.eu 6 (R-089); europealternative.com 4 (R-091, verified live 2026-12-18); opensourcealternatives.fyi 8 net + Vendrato 12 (R-093 + fix).
- Held (licence unverifiable): Adminer, FreeSWITCH, Lyrion, DebOps, FusionPBX, Drop, Red Eclipse 2.
- Parking: AlternativeTo deep screening (ranks 1,001+).
- Queue: Open Source Builders, selfhost.directory, talos.tools, opensaas.directory, btw.so/Runa, LibHunt/SaaSHub.
- Closed sources: openalternatives.online, alternative.me, selfh.st/apps.

## Records
- RECORD_REGISTER.md entries R-001..R-098 (mirrored to repo root each push).
- Build: ~/workspace/openalternative-site/build.py; data data/tools.json + data/github_stats.json; blog blog_posts.py.

## Rules
- Permission first; high-standard listings only; screen/import sources one by one; exact counts; verify live by <title> (unknown paths return homepage 200).
