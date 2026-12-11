# Backup before the coming-soon launch, 2026-11-30 (runbook Step 1, F-03)

Read-only export of the store state that the coming-soon launch changes, taken on 2026-11-30 between 15:00 and 15:07 UTC, before any launch step ran. Source: Shopify Admin GraphQL API through the Shopify connector (queries only, no mutation), the Shopify CLI theme list (Theme Access), and one headless-browser read of the live homepage `<head>`. Nothing in the store was changed.

The runbook names this folder `backup/coming-soon-YYYY-MM-DD/`; the launch session asked for `backup/launch-2026-11-30/`. It is the "Step 1 file" that the rollback table (`coming-soon-runbook.md` §4) works from.

## Files and counts

| File | What | Count | Runbook expects |
| --- | --- | --- | --- |
| `themes.json`, `themes-cli.json` | Theme list with IDs and roles (API and CLI) | 18 themes: 1 MAIN (`168071168322` Craft), 1 DEMO, 16 unpublished incl. `196453663042`. The CLI omits the DEMO theme, so it lists 17 | 18 |
| `products.json`, `products.csv` | Every product: status, `templateSuffix`, every app publication (with publish dates) and market catalog | 16 products: 12 ACTIVE, 3 DRAFT, 1 ARCHIVED. The 12 active are the 12 E-08 rows, all on the Online Store | 12 active |
| `collections.json` | Every collection: state, SEO fields, `seo.hidden` (ID and value), publications | 18: 14 legacy (4 publications each, 56 rows) and 4 jewelry (Online Store only, `seo.hidden` = 1) | 18 |
| `redirects.json`, `redirects.csv` | Every redirect: ID, path, target | 21: 16 to `/`, `/blogs/news/blog-post`, 4 Brockton | 21 |
| `menus.json` | All menus, nested, with item IDs, types and resource IDs | 10 menus. `footer-help` has 4 items; `main-menu` (9 items) and `footer` (3) are identical to the 2026-11-27 backup | 4 items in `footer-help` |
| `policies/` | The four current policy bodies (2019 text), redacted, with `index.json` | 4, each identical to the 2026-11-27 backup (whitespace aside) | 4 |
| `articles.json` | State of every article: ID, handle, `isPublished`, `publishedAt`, tags, `hideAtStep5` | 133: 108 published (30 tagged `journal`, 78 to hide), 25 hidden | 133 / 108 / 25 |
| `articles-to-hide/` | The 78 articles Step 5 hides: `index.json` (state, SEO title and description with metafield IDs, excerpt, body hash) and one `<handle>.html` body each | 78 | 78 |
| `pages.json`, `pages/` | State of every page (SEO metafields, `seo.hidden` ID and value, `templateSuffix`); body HTML for the 6 pages the launch touches | 20 pages, 6 published; 6 bodies | 6 pages |
| `markets.json` | Each market: ID, name, status, regions | 3, all ACTIVE (Canada; US; International with 177 countries) | 3 |
| `homepage-seo.json` | `shop.description`, the two shop SEO metafields (both null), and the live homepage title, description, canonical and `og:image` | Title "Parkdale Brass"; smoking-pipes description; no `og:image` | same |

## What differs from the runbook's §0 table or the earlier backups

- **Article bodies.** The earlier backups held only 2 of the 78 bodies (`the-parkdale-brass-story` and `the-bright-history-of-brass` in `../2026-11-27/content/articles/`). All 78 are saved here now.
- **Publications.** Only four app publications exist: Online Store, Facebook & Instagram, Inbox, Whatnot. The Concierge publication listed in `changes/E-08-unpublish.csv` and the 2026-11-27 backup is gone (E-18, G-06). Step 5 works from `products.json` and `collections.json` here, not from the channel column of E-08. Each active product is also on the three market catalogs (Canada, US, International).
- **Archive theme name.** `196453663042` is named "Parkdale Brass · Archive · Phase 2 7a09819" (it was "… main 9661912" on 2026-11-27). Gate 5 renames it.
- Everything else matches §0: counts, IDs, `seo.hidden` values, menu items, redirect paths and targets.

## Personal data

- Policies: a person's name, a named personal mailbox and a street address with postal code are replaced by `[REDACTED: ...]` markers, as in `../2026-11-27/config/policies/`.
- Articles: a staff name (2 articles) and a guest writer's name (1 article) are replaced by `[REDACTED: ...]` markers; `index.json` lists them. Names of public figures, brands and businesses the published articles mention are left as published. Author names are not exported.
- The store holds every original; no launch step edits or deletes an article. **Never restore a redacted body from this folder.** `bodySha256Original` in each index is the hash of the unredacted body.
- No customer, order or staff data was queried.

## Not in this folder (owner, in Admin)

1. The duplicate of the live Craft theme, named `Backup pre-jewelry 2026-11-30`. The agent re-reads the theme list afterwards and logs its ID.
2. The products CSV export (Products → Export → All products) and the redirects CSV export. Kept outside the repo if they hold anything personal.
3. Screenshots of Online Store → Preferences (title, description, social sharing image) and Settings → Markets.
4. An unredacted copy of the four policies (copy each from Settings → Policies before anything is pasted over it).
