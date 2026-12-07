# ByteCommons — open source alternatives directory (clean build)

A static-generated directory of open source alternatives to proprietary
software, built from scratch for this project. It does **not** use the
OpenAlternative / Dirstarter codebase.

## Brand config — rename in ONE place

All brand values live in **`config.json`** in this folder:

| Key | Meaning |
|---|---|
| `SITE_NAME` | Site name (`ByteCommons`) |
| `TAGLINE` | Tagline shown in the hero and footer |
| `SITE_URL` | Canonical base URL (`https://bytecommons.com`) |
| `SITE_EMAIL` | Contact / form-fallback email |
| `FORM_ENDPOINT` | Form endpoint for `/submit/`. Empty = the form falls back to a `mailto:` action to `SITE_EMAIL` (same placeholder pattern as the Leadexon site). Paste a Web3Forms / Formspree endpoint here to go live. |
| `DESCRIPTION` | Default meta / hero description |

Change a value, re-run the builder, and every generated page updates.

## Build

```bash
python3 create_data.py   # regenerates data/tools.json from the curated seed list
python3 build.py         # generates the static site into site/
```

`site/` is the deploy root (Cloudflare Pages pattern: plain HTML/CSS/JS,
no build step at deploy). Do not edit files in `site/` by hand — edit
`data/tools.json` / `build.py` / `config.json` and rebuild.

## Data

- `data/tools.json` — seed listings. Data collected **2026-11-22** from
  public pages (openalternative.co homepage and category pages, and the
  projects' own public sites/repositories).
- Descriptions are short original summaries written for this project.
- A `stars` field is only present on a tool if the count was verified on
  a public page at fetch time; it is omitted rather than invented.
  (In v1 most listings omit it — add verified counts to `tools.json`
  and rebuild to display them.)
- Monetisation pages use the market model reviewed from the original
  site's live pages: ads $147/$297/$597 per month; paid submissions
  $97 / $137 / $197-per-month. No traffic claims are made for this site.

## Pages generated

Homepage with client-side search + category/license filters, one page
per tool, a categories index + one page per category, an alternatives
index + one page per proprietary product, `/submit/`, `/advertise/`,
`/about/`, plus `sitemap.xml`, `robots.txt` and `favicon.svg`.

## Status

Brand locked: **ByteCommons** (2026-12-06), design approved and applied
site-wide. Remaining owner steps: register bytecommons.com, set a form
endpoint, deploy to Cloudflare Pages and attach the custom domain.
