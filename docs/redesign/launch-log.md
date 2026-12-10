# Launch log

One section per launch session. Each row: time (UTC), who, action, result, evidence. The rollback table in [`coming-soon-runbook.md`](coming-soon-runbook.md) §4 works from this log and from the Step 1 backup.

## Coming-soon launch 2026-11-30

Owner present in chat. Owner's words today: "Lets publish now". Decided today by the owner (recorded by the lead in `owner-inputs.md` and `decisions.md`): the Admin clean-up is deferred ("Launch first, clean up after"), so the **new privacy policy is held** and the 2019 privacy policy stays until the clean-up is verified; **Step 5 row 5 (the CCPA link and page) stays deferred** with it. The owner clicks Publish in Admin; the agent never publishes.

### Step 1 · Back up (F-03)

Backup folder: [`backup/launch-2026-11-30/`](backup/launch-2026-11-30/) (manifest: [`README.md`](backup/launch-2026-11-30/README.md)). Read-only: no mutation was sent, and nothing in the store changed.

| Time (UTC) | Who | Action | Result | Evidence |
| --- | --- | --- | --- | --- |
| 15:00 | Agent | Access check (gate 10): connector `get-shop-info`; CLI `theme list` | Pass. Store "Parkdale Brass", plan "Pause and Build", domain parkdalebrass.com. CLI lists themes | `themes-cli.json` |
| 15:01 | Agent | Theme list, API and CLI | 18 themes: `168071168322` Craft 14.0.0 is MAIN (CLI: live); `196453663042` "Parkdale Brass · Archive · Phase 2 7a09819" is unpublished; 1 DEMO (not in the CLI list, which shows 17); 2 free slots of 20. API and CLI agree on every ID, name and role | `themes.json`, `themes-cli.json` |
| 15:02 | Agent | Products: status, `templateSuffix`, every app publication and market catalog | 16 products: 12 ACTIVE (the 12 E-08 rows, all with an Online Store URL), 3 DRAFT (`the-brockton-signet`, `the-bellwoods-pendant`, `organic-hemp-wicks`; none published anywhere), 1 ARCHIVED (`the-brockton`). Channels of the 12: Online Store 12, Whatnot 12, Inbox 6, Facebook & Instagram 4 (34 app-publication rows), plus the 3 market catalogs each: 5 to 7 publications per product | `products.json`, `products.csv` |
| 15:02 | Agent | Collections: state, `seo.hidden`, publications | 18: 14 legacy, each on the same 4 publications (56 rows); 4 jewelry on the Online Store only, each with `seo.hidden` = 1 (metafield IDs saved) | `collections.json` |
| 15:03 | Agent | Redirects | 21, matching the 21 `delete-redirect` rows of E-08 path for path: 16 to `/`, `/blogs/news/blog-post` → `/blogs/news/fathers-day-24`, and the 4 Brockton redirects with the paths and targets the runbook lists | `redirects.json`, `redirects.csv` |
| 15:03 | Agent | Menus | 10 menus. `footer-help`: 4 items in order, the fourth is `MenuItem/833639645506` "Do not sell or share my personal information" (PAGE `ccpa-opt-out`). `jewelry-main-menu` 3 top items (7 in all), `shop-categories` 4, `footer-shop` 4, `footer-learn` 5. `main-menu` (9 items) and `footer` (3) are identical to the 2026-11-27 backup | `menus.json` |
| 15:04 | Agent | Pages: state, SEO metafields, `seo.hidden`, bodies of the 6 launch pages | 20 pages, 6 published: `our-story`, `why-brass`, `jewelry-care`, `size-guide` (each `templateSuffix` = handle, `seo.hidden` = 1: `Metafield/195247266070850`, `…103618`, `…136386`, `…169154`), `contact-us` (suffix `contact`) and `ccpa-opt-out` (no `seo.hidden` on either). No bracket in any of the 6 bodies | `pages.json`, `pages/` |
| 15:04 | Agent | Articles: state of all 133; bodies of the 78 that Step 5 hides | 133 in `news`: 108 published, 25 hidden. Of the 108: 30 tagged `journal`, and the 78 E-08 rows (all published, none tagged `journal`, none changed since 2026-11-27). Expected after Step 5: 30 published. **The earlier backups held only 2 of the 78 bodies, so all 78 bodies were saved now** (438,100 characters; 3 files redacted) | `articles.json`, `articles-to-hide/` |
| 15:04 | Agent | Policies: the four current bodies, redacted | 4 (privacy, refund, shipping, terms), all still the 2019 text and identical to the 2026-11-27 backup. Personal data replaced by `[REDACTED: ...]`; hashes of the originals in the index | `policies/` |
| 15:05 | Agent | Markets | 3, all ACTIVE: Canada `Market/1393885246`, International `Market/1393918014` (177 countries, same set as 2026-11-27), US `Market/1451753534` | `markets.json` |
| 15:06 | Agent | Homepage SEO: API and the live `<head>` | Title "Parkdale Brass"; description is still the smoking-pipes text; no `og:image`; canonical `https://parkdalebrass.com/`; the live theme reports ID `168071168322`. API and live page agree | `homepage-seo.json` |
| 15:07 | Agent | Verify the files | Every JSON file opens. Counts: 12 active products, 21 redirects, 78 articles, 18 collections, 6 launch pages (20 in all), 4 policies, 3 markets, 4 items in `footer-help`: all as the runbook's Step 1 expects. A scan of the folder finds no staff name, no personal mailbox and no personal address | `README.md` |

Differences from the runbook's §0 table, none of them a stop:

- The Concierge publication is gone (E-18, G-06). `changes/E-08-unpublish.csv` still names it in its channel column, so Step 5 unpublishes from the publications in `products.json` and `collections.json`, not from that column.
- The Archive theme's name still ends "Phase 2 7a09819"; gate 5 renames it once the launch commit is on it.

**Open for Step 1, owner in Admin** (the agent can't do these; F-03 is signed once they are done):

| # | Owner action | Status |
| --- | --- | --- |
| 1 | Online Store → Themes → `Craft 14.0.0 \| 24 - 05 - 13` → ⋯ → Duplicate. Rename the copy `Backup pre-jewelry 2026-11-30`. Tell the agent, who re-reads the theme list and logs the new ID here (expected: 19 themes, the copy unpublished) | **Done 16:37 UTC.** Theme `196658889026`, verified at 16:44 (gate re-check below) |
| 2 | Products → Export → All products (CSV). Keep the file; don't put it in the repo if it holds anything personal | Waiting on the owner |
| 3 | Online Store → Navigation → URL redirects → Export (CSV) | Waiting on the owner |
| 4 | Screenshot Online Store → Preferences (title, meta description, social sharing image) | Waiting on the owner |
| 5 | Screenshot Settings → Markets (the three markets and their status). Step 8 doesn't deactivate a market until this exists | Waiting on the owner |
| 6 | Keep an unredacted copy of the policies that will be replaced today (Settings → Policies: copy the refund, shipping and terms text into a private file). The privacy policy isn't replaced today | Waiting on the owner |
| 7 | Sign F-03: "Backups taken" | Owner: step 1 "done" (in chat). Recorded for the theme duplicate; actions 2 to 6 were not confirmed (gate re-check below) |

**Checkpoint A.** Nothing customer-facing has changed. Safe to stop.

### Step 2 · Final check of the unpublished theme (gates 5 and 6)

Read-only. Nothing was pushed to theme `196453663042`, nothing in the store changed, and no repo file other than this log was written. Evidence is in the session scratchpad, folder `launch/` (`pull/`, `theme-check.txt`, `out/results.json`, screenshots `out/<page>-<width>.png`). Browser checks ran logged out on `https://parkdalebrass.com<path>?preview_theme_id=196453663042`, at 1440 and 390, with third-party trackers blocked.

| Time (UTC) | Who | Action | Result | Evidence |
| --- | --- | --- | --- | --- |
| 15:04 | Agent | Gate 5: `theme pull` of `196453663042` into the scratchpad; compare with the repo at HEAD `b0a6acf` (the working tree has no change under `assets`, `config`, `layout`, `locales`, `sections`, `snippets`, `templates`) | **Pass: the theme holds HEAD.** 410 of 410 repo files are on the theme and equal. 4 templates (`404`, `article`, `password`, `product`) differ only by an empty `"settings": {}` that Shopify adds on save. The theme has 12 more files, the `assets/pb-standin-*.jpg` the runbook says to leave. No push was needed | `launch/pull/`, `regress-3/cmp.cjs` output |
| 15:07 | Agent | `shopify theme check`; `node --test tests/*.test.cjs` | Pass. Theme check exit 0, 216 files, 8 warnings (the baseline). 11 of 11 tests pass | `launch/theme-check.txt` |
| 15:08 | Agent | Step 2 "Verify" on the pulled files | Pass. `templates/index.json`: `pb_featured.mode` = `concepts`, `badge_label` = "Concept"; all 11 image settings carry `image_label` "Concept render" (hero, 3 category tiles, 4 concept cards, material, editorial, story); the `consent` setting equals `policies/newsletter-consent.md` character for character, with the relative `href="/policies/privacy-policy"`. `header-group.json` names `jewelry-main-menu`; `footer-group.json` names `footer-shop`, `footer-learn`, `footer-help`, with `enable_country_selector` true, `payment_enable` true, `show_policy` true. No `pb-standin` in `templates/product.json` | `launch/pull/` |
| 15:10 to 15:22 | Agent | Gate 6 pages at 1440 and 390: `/`, `/collections/jewelry` (and `bracelets`, `necklaces`, `rings`), `/pages/our-story`, `/pages/why-brass`, `/pages/jewelry-care`, `/pages/size-guide`, `/pages/contact-us`, `/blogs/news/tagged/journal`, `/search?q=brass`, `/cart`, a 404, the four `/policies/*` | **Pass on every page for:** HTTP status (200; 404 for the missing page), 0 Liquid errors, 0 missing translations, 0 theme console errors, axe: 0 serious or critical violations on every page (0 of any impact on the ten gate pages and Contact; the policy and other collection pages were read for serious and critical only; axe's "needs review" contrast items on home and search weren't hand-checked), no price, no "Add to bag", no cart form, no bracket, no "Placeholder ·" note, no Product JSON-LD (search aside, next row). One visible H1 per page (`/cart` also has Dawn's "Your bag" H1 inside a `display: none` wrapper while the bag is empty). No horizontal overflow, except the 2019 privacy policy at 390 (see findings) | `launch/out/results.json` |
| 15:10 | Agent | "Concept render" chips and alt text | Pass. Home: 8 of 8 renders show a visible chip at both widths (hero, 4 concept cards, material, editorial, story; the category tiles don't render, as designed). Our Story 1 of 1, Why Brass? 2 of 2. Jewelry Care and Size Guide have no image. Every render's alt starts "Stand-in render:" | `launch/out/results.json` |
| 15:10 | Agent | Consent line | Pass. Visible under the signup field at both widths, HTML identical to the setting; the link is `/policies/privacy-policy` (200; it shows the 2019 text until the new privacy policy is pasted) | `launch/out/results.json` |
| 15:16 | Agent | Header, drawer and footer links, each fetched on the preview theme | All 200, all rendered by theme `196453663042`, no Liquid error: `/`, the 4 collections, `/pages/our-story`, `/pages/why-brass`, `/pages/jewelry-care`, `/pages/size-guide`, `/blogs/news/tagged/journal`, `/cart`, `/policies/shipping-policy`, `/pages/contact-us`, `/pages/ccpa-opt-out` (still linked: Step 5 row 5 is deferred), and the 4 policy links. `/account` redirects to `shopify.com/9975070782/account` (Shopify's sign-in), which the session's network can't open: not tested further. **`/pages/contact-us#previous-orders` returns 200 but the anchor isn't on the page** (finding 1) | `launch/links.cjs` output |
| 15:16 | Agent | Footer payment icons | **None show.** `payment_enable` is on, but the store reports no enabled payment type (paused plan), so the list is empty at both widths; only the visually hidden words "Payment methods" are in the markup. Nothing to switch off for §9 item 6 | `launch/links.cjs` output |
| 15:16 | Agent | Country selector | Shows in the footer at both widths: "Canada (CAD $)" selected, **179 countries** listed, all in CAD. It shrinks to Canada only, or disappears, when Step 8 deactivates the two markets | `launch/out/results.json` |
| 15:16 | Agent | Favicon | Pass. `pb-favicon.png` (192, 3,700 bytes), `pb-favicon.svg` and `pb-favicon-180.png` are linked in `<head>` and each returns 200 with the right content type | `launch/links.cjs` output |
| 15:12 | Agent | Empty states and SEO tags | `/cart`: "Your bag is empty", button "Continue shopping" → `/`. 404: "Page not found", button → `/`. The 4 collections: "Nothing here yet. This collection has no pieces right now.", `noindex,nofollow`. The 4 content pages: still `noindex,nofollow` (Step 6). Home: JSON-LD Organization and WebSite, no `og:image`, `<title>` "Parkdale Brass", meta description still the smoking-pipes text (Step 6, owner in Preferences) | `launch/out/results.json` |
| 15:12 | Agent | Legacy URLs on the **new** theme, as they will look between Step 4 and Step 5 | See "Between publish and Step 5" below | `launch/out/legacy-*.png` |

**Findings, in order of weight**

1. **Fix before the owner clicks Publish: the Contact page's "Support for previous orders" note doesn't render.** `templates/page.contact.json` block `previous_orders` still reads "Questions about an order placed before [launch date]? …". `pb-page` hides any block that contains `[` on the storefront, so the note and its `id="previous-orders"` are missing at both widths, and the footer link "Support for previous orders" lands on the top of the Contact page. No bracket is visible to a visitor. The launch date is known (D-08: 2026-11-30). The fix is one key in one file, pushed to the unpublished theme with `--only templates/page.contact.json --nodelete`, then re-checked; after Step 4 nobody pushes to this theme. The wording of the date needs the lead's or the owner's word (for example "before November 30, 2026"). Not done in this step, which is read-only.
2. **Gate 5, not done:** the theme is still named "Parkdale Brass · Archive · Phase 2 7a09819". The rename to "… coming soon `<sha>`" waits for the final launch commit (finding 1 changes it).
3. **Step 1, still open:** the theme list has no backup copy of Craft yet (18 themes by API, 17 by CLI, as in Step 1).
4. **The 2019 privacy policy scrolls sideways on phones** (about 32 px at 390): six long plain-text URLs in the old body don't wrap. It is the page the consent link opens while the new privacy policy is held. The other three policy pages and every other page fit. Not a blocker; it goes away when the new privacy policy is pasted, or with a one-line `overflow-wrap` rule on the policy body if the hold lasts.
5. The Contact page body (store content, not theme) reads "Email Us : info@parkdalebrass.com", while the consent line and the policies give `shawns@parkdalebrass.com`. For the owner to confirm; nothing changed.
6. `/search?q=brass` lists the legacy products with prices today (mug $14.50, T-shirts, the Bellwoods One-Hitter from $30.00, and others; 14 results). This ends with Step 5, and Step 5's verify covers it.

**Between publish and Step 5** (what a visitor who knows an old URL gets on the Archive theme; no link on the new site leads there, but search does, finding 6):

| URL | On the new theme now |
| --- | --- |
| `/products/brockton-mk2` | 200, on the jewelry product page: eyebrow "Pipe", "The Brockton Mk2", "$120.00", **Sold out** (button disabled), the full pipe description, 9 pipe photos, a "Size guide" link, a "you may also like" row of legacy products with prices, Product JSON-LD, pipe `og:image` |
| `/products/the-bellwoods-one-hitter` | 200, same page, "$30.00", and a **working "Add to bag" button** (125 in stock). Checkout is off on the paused plan, so no order can be placed, but the bag would fill |
| `/collections/metal-smoking-pipes` | 200, on the Archive collection page: the pipe collection description ("we craft metal smoking pipes…"), 3 products with prices ($120, $30, $140), indexable |
| `/blogs/news/how-cannabis-makes-your-life-happier` | 200, on the Archive article page with its image and full text, indexable, Article JSON-LD |

This matches the runbook's Checkpoint C warning. Step 5 has to start the minute the owner confirms the publish. The lead may prefer to run Step 5 rows 1 and 2 (the 12 products) just before the owner clicks Publish instead: that closes the "Add to bag" window, at the cost of Craft showing empty product links for those minutes. That is a change to the runbook's order, so it is the lead's and the owner's call.

**Not tested in this step:** the signup submission and the keyboard and screen-reader pass on the form (gate 6(h)); the contact form send; the sign-in page behind `/account`; the cookie banner; the owner's own look at the preview (Step 2 action 3); real devices. Screenshots were saved for every page and width but compared by DOM checks, not by eye.

### Step 3 · Policies (E-10)

**Not applied. No policy changed.** The Shopify connector can't write policies: `shopPolicyUpdate` needs the `write_legal_policies` scope, which the connector doesn't have. The runbook's first route applies: the owner pastes in Admin (Settings → Policies), then the agent reads back. Steps, files and rollback: [`changes/E-10.md`](changes/E-10.md).

| Time (UTC) | Who | Action | Result | Evidence |
| --- | --- | --- | --- | --- |
| 15:20 | Agent | Confirm the Step 1 backup of the four policy bodies | Pass. `backup/launch-2026-11-30/policies/` holds all four (redacted) with `index.json`. Re-read of `shop.shopPolicies`: all four still the 2019 text, `updatedAt` unchanged. Putting the four redacted values back into the backup files reproduces each `bodySha256Original` exactly, so the backup restores the originals character for character | `backup/launch-2026-11-30/policies/index.json` |
| 15:21 | Agent | Re-read `policies/html/shipping-policy.html`, `refund-policy.html`, `terms-of-service.html` in full | Pass. No `[` in any of the three; no "Legal points resolved" section; each starts "Effective November 30, 2026."; contact block "Parkdale Brass Inc., operating as Parkdale Brass", "76 Cheever St, Hamilton, Ontario L8L 5R7", "Phone: 647-360-9034"; Terms say "based in Ontario". `privacy-policy.html` still has brackets and is held (D-73) | sha256: shipping `0225bc85…`, refund `f4572f22…`, terms `4a7be20a…` |
| 15:22 | Agent | Schema lookup: `shopPolicyUpdate(shopPolicy: ShopPolicyInput!)`, fields `type` and `body`; enum has `SHIPPING_POLICY`, `REFUND_POLICY`, `TERMS_OF_SERVICE` | Found | Connector `graphql_schema` |
| 15:23 | Agent | `shopPolicyUpdate` with `SHIPPING_POLICY` and the file's body | **Refused: "Access denied for shopPolicyUpdate field. Required access: `write_legal_policies` access scope."** Nothing was written. Refund and Terms were not attempted (same scope) | Connector response |
| 15:24 | Agent | Read back `shop.shopPolicies` | Unchanged: privacy, refund and shipping `updatedAt` 2019-10-04, terms 2019-07-18 | Connector `graphql_query` |
| 15:25 | Agent | Fetch `/policies/shipping-policy`, `/policies/refund-policy`, `/policies/terms-of-service`, `/policies/privacy-policy` on the live site | All 200, all still the 2019 text (the old Toronto address shows on shipping, refund and privacy) | Session scratchpad, `launch/live-*.html` |

**Open for Step 3, owner in Admin:**

| # | Owner action | Status |
| --- | --- | --- |
| 1 | Settings → Policies. For **Shipping policy**, **Refund policy** and **Terms of service**: open the editor's HTML view (`<>`), select all, paste the whole of the matching file from `policies/html/`, Save. **Leave the Privacy policy as it is** | Waiting on the owner |
| 2 | Tell the agent. The agent reads the three bodies back, compares them with the files, fetches the three pages and logs the result here | Waiting on the owner |

**Checkpoint B is not reached.** Step 4 (Publish) waits for these three policies: the live shipping and refund policies still give the old address, and the refund policy a personal name.

**Update, 16:56 UTC: the owner pasted the three policies, and the read-back passes.** Read-only; no mutation was sent. Full result: [`changes/E-10.md`](changes/E-10.md) §4.

| Time (UTC) | Who | Action | Result | Evidence |
| --- | --- | --- | --- | --- |
| 16:46 to 16:47 | Owner | Settings → Policies: pasted Shipping, Refund and Terms. Privacy left alone | Done (owner, in chat: "1, 2 done") | API `updatedAt`: shipping 16:46:51, refund 16:46:59, terms 16:47:13 |
| 16:47 | Agent | Read `shop.shopPolicies` with bodies | Pass. Four policies. The three bodies are the new text, read in full: "Effective November 30, 2026.", every section present and in order, contact block at the end, no `[`, no "Legal points resolved" section, no 2019 text. Privacy `updatedAt` 2019-10-04T23:15:26Z, body still the 2019 text | Connector `graphql_query` |
| 16:50 to 16:54 | Agent | Open `/policies/shipping-policy`, `/policies/refund-policy`, `/policies/terms-of-service` and `/policies/privacy-policy` on live Craft and on the preview (`?preview_theme_id=196453663042`), 1440 and 390 px, headless Chromium, paced. A plain `curl` gets Cloudflare's 403 challenge page, so the browser was used | **Pass.** All 200. Craft pages report theme `168071168322`, preview pages `196453663042`. The three new pages show "Parkdale Brass Inc.", "76 Cheever St", "647-360-9034" and "Effective November 30, 2026"; none shows the old address, a personal name, a `[`, a Liquid error or a missing translation; one `h1`; no horizontal scroll; lists, headings and links styled by each theme | Session scratchpad, `step3/out/results.json` and screenshots |
| 16:55 | Agent | Compare the body served on each page with `policies/html/<file>`, whitespace normalised, as HTML and as text | **Pass: identical** for all three, on all four fetches each. Text lengths: shipping 8,728, refund 9,593, terms 17,324 characters. Files: sha256 shipping `0225bc85…`, refund `f4572f22…`, terms `4a7be20a…`, the same as at 15:21 | `step3/cmp3.py` output |
| 16:55 | Agent | Privacy unchanged against `backup/launch-2026-11-30/policies/` | **Pass.** `updatedAt` equals `index.json` (2019-10-04T23:15:26Z). The served body equals the unredacted Step 1 original, whose SHA-256 is `bodySha256Original` (`0c6ac158…`), whitespace aside | `index.json`; scratchpad `launch/policies-original-unredacted/` |
| 16:56 | Agent | Read `shop.shopPolicies` again | The four `updatedAt` values are the same as at 16:47, so the pages checked hold the saved text. A fifth policy is now listed: "Contact information", created 16:49:38 (gate re-check, finding 1) | Connector `graphql_query` |

Both owner actions in the table above are done. **Step 3 passes for the three policies; Checkpoint B is reached as far as Step 3 goes.** What is left before Publish is finding 1 of the gate re-check below (the new "Contact information" policy shows a Toronto address), which isn't one of the three policies and is the owner's call.

Smaller notes, in E-10 §4: Shopify heads the Returns page "Refund policy"; on the preview the `h2` headings inside a policy are 53 px at 1440; the policy that checkout shows wasn't looked at (Paused plan); a plain-text API hash wasn't possible, so the exact comparison used the served body.

### Gate re-check before Step 4 (16:44 to 16:55 UTC)

Read-only. No mutation was sent, nothing was pushed, published or deleted, and no git state changed. Owner's words in chat today, after the three owner steps were listed: **"1, 2 done, 3 No changes made in admin and I accept"**. Read as: (1) the live Craft theme is duplicated as the backup; (2) the Shipping, Refund and Terms policies are pasted in Settings → Policies and the privacy policy is untouched; (3) no other Admin change was made, and the owner accepts launching with the signup form's keyboard and screen-reader pass untested. Evidence is in the session scratchpad, folder `gate-recheck/` (`out/results*.json`, screenshots, `out/theme-check.txt`, the e-Laws API responses) and `pull/`.

| Time (UTC) | Who | Check | Result | Evidence |
| --- | --- | --- | --- | --- |
| 16:44 | Agent | Gate 10, access: connector shop read; CLI `theme list` | Pass. Store "Parkdale Brass", plan "Paused". The CLI lists 18 themes, the API 19 (the DEMO theme isn't in the CLI list) | CLI JSON, connector |
| 16:44 | Agent | **F-03, theme backup:** theme list, API and CLI | **Pass.** New theme **`196658889026` "Backup pre-jewelry 2026-11-30"**, unpublished, created 16:37:48. It is a copy of Craft: 29 of 29 files compared (`config/*`, `layout/*`, every `templates/*.json`) have the same MD5 and size as on `168071168322`. `168071168322` "Craft 14.0.0 \| 24 - 05 - 13" is still MAIN (CLI: live); the live homepage reports theme ID `168071168322`. `196453663042` is unpublished and is now named **"Parkdale Brass · Archive · coming soon 268bf70"**. 19 themes, 1 free slot of 20 | Connector `themes`, CLI JSON |
| 16:48 | Agent | **Gate 5:** `theme pull` of `196453663042` into the scratchpad; compare every file with git HEAD `268bf70` (working tree clean) | **Pass: the theme holds HEAD.** 410 of 410 repo theme files are on the theme: 340 byte-identical, 66 JSON files equal once parsed (Shopify adds a comment header and reformats), and 4 templates (`404`, `article`, `password`, `product`) differ only by the empty `"settings": {}` Shopify adds, as at 15:04. `templates/page.contact.json`: the Admin API MD5 `9984ac0d…` equals the MD5 of the file at HEAD, byte for byte; the block reads "before November 30, 2026" with anchor `previous-orders`. Sample checked by hash as well: `templates/index.json`, `sections/pb-page.liquid`, `sections/pb-featured.liquid`, `sections/header-group.json`, `sections/footer-group.json`, `config/settings_data.json`, `layout/theme.liquid`, `locales/en.default.json`. The theme has 13 more files: the 12 `assets/pb-standin-*.jpg` (left, as the runbook says) and a root `AGENTS.md`, identical to the repo's (see findings). The rename is done | `pull/`, `cmp.py` output |
| 16:54 | Agent | Gate 5: `shopify theme check`; `node --test tests/*.test.cjs` at HEAD `268bf70` | Pass. Exit 0, 223 files, 8 warnings (the baseline), no error. 11 of 11 tests pass | `gate-recheck/out/theme-check.txt` |
| 16:51 | Agent | Step 2 finding 1 re-checked on the preview, logged out, 1440 and 390: `/pages/contact-us?preview_theme_id=196453663042#previous-orders` | **Fixed.** 200, rendered by theme `196453663042`. One element with `id="previous-orders"`, visible, text "Support for previous orders / Questions about an order placed before November 30, 2026? Include your order number and we'll help." The browser scrolls to it. No bracket in `<main>`, no Liquid error, no missing translation, no console error from the theme, no horizontal overflow, the contact form is present. The footer link is `/pages/contact-us#previous-orders` | `gate-recheck/out/results2.json`, `contact-1440.png`, `contact-390.png` |
| 16:52 | Agent | Step 1 agent backups re-opened: `backup/launch-2026-11-30/` | **Complete.** 103 files, all tracked in git, every JSON opens. 16 products (12 active, each with its publications), 21 redirects (JSON and CSV), 10 menus with 4 items in `footer-help` (the fourth is `MenuItem/833639645506`), 133 article states with 78 marked for Step 5, 78 article bodies and their index, 18 collections, 20 pages with 6 bodies, 3 markets, 4 policy bodies with `index.json`, homepage SEO, both theme lists | `backup/launch-2026-11-30/README.md` |
| 16:52 | Agent | Gate 9, store state against the Step 1 backup | No difference outside Settings → Policies. Products 16 (12 active, 3 draft, 1 archived); redirects 21; collections 18; pages 20, the same 6 published, none updated today; 133 articles, 108 published, none updated since 2026-11-28; 3 markets, all ACTIVE; 10 menus with the same items (`footer-help` still 4). In Policies: Shipping, Refund and Terms were saved at 16:46 to 16:47 and the privacy policy is untouched (2019-10-04), as the owner says. **One thing more: a fifth policy, "Contact information", was created at 16:49:38** (finding 1) | Connector reads |
| 16:53 | Agent | **Gate 11, law re-check** | **Pass.** (1) Ontario e-Laws, `www.ontario.ca/laws/statute/23c23`, currency date November 25, 2026: the Consumer Protection Act, 2023 still carries the note "THIS ACT IS NOT YET IN FORCE. It comes into force on a day to be named by proclamation of the Lieutenant Governor." No amendments; consolidation period from December 6, 2023. The Consumer Protection Act, 2002 (`/laws/statute/02c30`) is current, with the note that it is repealed on a day to be named by proclamation. (2) Justice Laws: PIPEDA is "current to 2026-11-12 and last amended on 2025-03-04"; Part 1, "Protection of Personal Information", is still there. Nothing in the policies needs redoing | `gate-recheck/out/doc-search_statute_23c23.json`, `…02c30.json`, `pipeda.txt` |
| 16:54 | Agent | Gate 6(h), what a script can check without submitting: the signup form on the preview at 1440 and 390, keyboard only | Pass for this much. The email field has a visible `<label>` "Email address", `required`, `aria-required`, `autocomplete="email"` and `aria-describedby` pointing at the consent line. Tab order: field → "Notify me" → the "Privacy policy" link. Each shows a 2 px solid focus outline (`rgb(230, 207, 156)`) and is in view. An invalid address is stopped by the browser's own message. No checkbox, nothing ticked in advance. **Not done:** a submit (success and server-error states, where focus goes afterwards), and any screen reader | `gate-recheck/out/results4.json` |

**Gates, as they stand at 16:55 UTC**

| # | Gate | Status |
| --- | --- | --- |
| 1 | Owner present | Pass (owner answering in chat) |
| 2, 3, 4 | Policies, confirmations, clean-up | **Pending policies check** (another agent reads the three bodies back). D-73 stands: privacy held, clean-up deferred by name. See finding 1, which belongs to this gate |
| 5 | Theme matches the repo | **Pass** (HEAD `268bf70`, renamed) |
| 6 | QA on the preview (F-01) | (a) to (g) pass per Step 2 and the contact fix above. **(h) accepted untested by the owner** ("I accept"), apart from the scripted keyboard check above. The runbook marks gate 6 Hard, so this is the owner's override of the runbook for this launch; the lead records it in `decisions.md` |
| 7 | Owner decisions | Pass (D-72, D-73) |
| 8 | Runbook read (F-02) | As recorded on 2026-11-30 under F-02 (go-ahead, D-73); not asked again |
| 9 | Change freeze | Pass on the owner's word ("No changes made in admin") and the agent's read, **except finding 1** |
| 10 | Access | Pass |
| 11 | Law re-check | **Pass** |
| F-03 | Backups | Theme duplicate confirmed by the owner and verified. **The owner's own exports and screenshots were not confirmed** (Step 1 owner actions 2 to 6); the agent's API backups stand in for them. Two things follow: Step 8 doesn't deactivate a market until the owner has the Settings → Markets screenshot or waives it; and an exact rollback of the three replaced policies needs the owner's unredacted copy, because the repo copy is redacted (hashes of the originals are in `policies/index.json`) |
| F-04 | Publish authorization | Signed (D-73); the owner clicks Publish |

**Findings**

1. **For the owner before Publish: a new "Contact information" policy shows the old Toronto address.** `ShopPolicy/59523105090`, type `CONTACT_INFORMATION`, created 2026-11-30 16:49:38 UTC, after the three pastes. It wasn't in the Step 1 backup (four policies) and isn't in the runbook. Its body is Shopify's generated block: merchant name, `info@parkdalebrass.com`, a business address on Dundas Street West in **Toronto**, and the phone number. `/policies/contact-information` returns 200 now, on Craft and on the Archive preview, and **both footers link to it** (the Archive footer lists "Contact information" beside the four policies). It contradicts the three policies pasted minutes earlier (76 Cheever St, Hamilton; `shawns@parkdalebrass.com`), and the runbook's Step 3 check is that no policy page shows the old address. The agent can't change it (no `write_legal_policies` scope) and changed nothing. The owner either corrects it in Settings → Policies → Contact information (the address comes from the store's business address in Settings → General, which is the owner's to change), or removes that policy's text, or says it stays. The agent then re-reads it.
2. The theme holds a root file `AGENTS.md`, the same as the repo's (MD5 equal). Theme root files aren't served to visitors, and Craft has an `AGENTS.md` of its own, so it isn't a blocker. It names the private canvas link and the theme IDs; nothing secret. No one pushes to this theme after Step 4, so leave it; keep it out of the next theme with `.shopifyignore`.
3. Still open from Step 2: the Contact page body says `info@parkdalebrass.com` while the consent line and the policies say `shawns@parkdalebrass.com` (finding 5 there).

**Nothing was published or deleted.** `168071168322` is MAIN, `196453663042` unpublished, 19 themes, 21 redirects, 16 products, 133 articles, 20 pages, 10 menus.

**Order from here**

1. Owner: settle finding 1. The policies agent's read-back of the three policies passes.
2. Owner: Admin → Online Store → Themes → "Parkdale Brass · Archive · coming soon 268bf70" (`196453663042`) → **Publish**, then tells the agent. The agent never publishes.
3. Agent, at once: read the theme list (`196453663042` MAIN, `168071168322` unpublished), then **Step 5** without a pause: rows 1 to 4 (3 pipes archived; 9 products and 14 collections off every publication in the Step 1 files; 78 articles hidden). Row 5 stays deferred (D-73). Step 5 verify.
4. Agent, same session: **Step 7.2**, the 4 Brockton redirects (tell the owner first, by path), then 7.1 (the 17) and 7.3 (create 23).
5. **Step 6:** `seo.hidden` removed from the four content pages (tell the owner first, by page); the owner sets the Preferences title and description.
6. **Step 8:** the owner deactivates the US and International markets, once the Markets screenshot exists or is waived.
7. **Step 9** smoke test, with the D-73 exceptions; **Step 10** Search Console; **Step 11** close.
8. If anything in the rollback triggers shows: the owner publishes `168071168322` again (spare: `196658889026`), then the §4 rows that apply.

## Launch clean-up 2026-12-09

Agent session, with the owner in chat. Owner's words today, after being told the list by name: **"Go on the clean-up, drop Yoast"**. It covers runbook Steps 5.3, 5.4, 6.2, 7.1, 7.2 and 7.3 ([`launch-status-2026-12-08.md`](launch-status-2026-12-08.md) §5 rows 1 to 5 and 7). Not run here: the owner-only steps (Preferences, the Contact information policy, markets, the Admin app clean-up, the privacy policy), Step 5.5 (deferred, D-73), the legacy products (already Draft, left as they are) and the four D-74 products (stay Draft). Change record: [`changes/launch-cleanup-2026-12-09.md`](changes/launch-cleanup-2026-12-09.md). Nothing was published, pushed or uninstalled; no theme was touched; no git state changed.

| Time (UTC) | Who | Action | Result | Evidence |
| --- | --- | --- | --- | --- |
| 16:36 to 16:38 | Agent | **Step 0, backup.** Fresh read of all 21 redirects, all 133 articles (by `updatedAt` and published state), all 18 collections with publications, all 20 pages with `seo.hidden` | Every value equals the 2026-11-30 backup: 21 redirects with the same IDs; no article changed since 2026-11-28; 108 published (78 legacy, 30 `journal`); the 14 legacy collections on 4 publications each; the four pages with `seo.hidden` = 1. All 78 article bodies are in `backup/launch-2026-11-30/articles-to-hide/`; none missing | [`backup/2026-12-09/`](backup/2026-12-09/README.md) |
| 16:38 | Agent | **Step 5.3, 14 legacy collections:** `publishableUnpublish` on `Collection/158879023166` (`metal-smoking-pipes`) for its 4 publications | **Refused by the Shopify connector before it reached the store** ("Unpublishing is blocked to prevent accidental storefront catalog removal"). Nothing changed. Not retried and not worked around. **All 14 are still published on 4 publications each: the owner's step in Admin** (change record §4) | Read-back at 16:48: 14 × 4 publications, all published |
| 16:38 to 16:40 | Agent | **Step 5.4, 78 articles hidden:** `articleUpdate` with `isPublished: false`, three batches of 26. Nothing else sent: no body, title, handle or tag | 78 of 78 returned `isPublished: false`, no user error. Read-back: 30 articles published, each tagged exactly `journal`; 103 hidden (25 from before and these 78). `the-bright-history-of-brass` and `the-parkdale-brass-story` are among the 78. None deleted | IDs below |
| 16:40 | Agent | **Step 7.2, the 4 old Brockton redirects deleted** (`urlRedirectDelete`). Owner told by path beforehand | 4 of 4 deleted, no user error | IDs, paths and targets below |
| 16:41 | Agent | **Step 7.1, the 17 legacy redirects deleted** (16 to `/`, and `/blogs/news/blog-post`). Owner told by path beforehand | 17 of 17 deleted, no user error. Redirect count 0 | IDs, paths and targets below |
| 16:41 | Agent | **Step 6.2, `seo.hidden` deleted on the four content pages** (`metafieldsDelete`, owner ID, namespace `seo`, key `hidden`). Owner told by page beforehand. Run before the redirects so `/pages/our-story` was indexable when `/about` started pointing at it | 4 of 4 deleted, no user error. Read-back: `metafield` null on `our-story`, `why-brass`, `jewelry-care`, `size-guide`; `templateSuffix` unchanged; the four jewelry collections still have `seo.hidden` = 1 | Old metafield IDs below |
| 16:42 to 16:47 | Agent | **Step 7.3, pre-check on the live site**, logged out, paced: the 23 source paths and the 10 targets | 23 of 23 sources returned 404 (nothing published there); 10 of 10 targets returned 200 with no `noindex` | `scratchpad/cleanup/pre.json` |
| 16:47 | Agent | **Step 7.3, 23 redirects created** (`urlRedirectCreate`): the 19 dead or misspelt paths and the 4 Our Story rows | 23 of 23 created, no user error. Read-back: redirect count **23** | [`backup/2026-12-09/E-09-coming-soon.csv`](backup/2026-12-09/E-09-coming-soon.csv); IDs below |
| 16:47 | Agent | **Step 7.4, 22 E-09 rows held back** | Not created: the 7 D-39 rows (targets `/products/the-brockton-signet` and `/products/the-bellwoods-pendant` are Draft, so 404: D-16, OD-1) and the 15 rows whose source is a published `journal` article (10 E-07 consolidations, 5 cleaning merges) | [`search-traffic.md`](search-traffic.md) §6 |
| 16:47 to 16:59 | Agent | **Verification on the live site** (theme `196453663042`), logged out, paced, and an Admin read-back at 16:48 | 23 of 23 new redirects: one 301, then 200. 21 of 21 deleted paths: 404 directly, none to the homepage. 5 hidden articles requested: 4 return 404, `the-parkdale-brass-story` 301s to `/pages/our-story`. Search for "pipe" and "cannabis": no results; "brockton": the four content pages only. The four content pages: 200, no `noindex`, canonical to itself, now in the sitemap. The four jewelry collections: still `noindex,nofollow`. Articles sitemap: 30 (was 108). **Still wrong: the collections sitemap lists the 14 legacy collections, and `/collections/metal-smoking-pipes`, `/collections/apparel` and `/collections` return 200** | Change record §5 |
| 16:59 | Agent | **"Drop Yoast" (G-05)** | Not done: uninstalling an app is the owner's step in Admin. Recorded as decided, with the steps | Change record §4.2 |
| 17:00 | Agent | Stop | **Left for the owner:** unpublish the 14 collections (Admin steps in the change record §4.1), uninstall Yoast (§4.2), and the owner-only steps of the status audit (Preferences, Contact information policy, markets, Admin clean-up, privacy policy, Search Console) | n/a |

**Collections not unpublished (owner's step).** `metal-smoking-pipes` (`158879023166`), `shop` (`158888558654`), `coming-soon` (`181557461054`), `accessories` (`260616519742`), `cleaning` (`261273354302`), `grinders` (`261273387070`), `vaporizers` (`261273452606`), `lighters-and-matches` (`261273583678`), `trays` (`261273747518`), `containers` (`261287936062`), `pipe-accessories` (`261361926206`), `apparel` (`261373624382`), `etsy` (`261430411326`), `featured-products` (`266174103614`). Publications on each: Online Store `31212404798`, Facebook & Instagram `42672619582`, Inbox `44203671614`, Whatnot `329615475010`.

**Articles hidden (78), `gid://shopify/Article/…`.** `5-essential-smoking-accessories-everyone-needs` 383558516798; `a-review-of-the-brockton-by-alyssa-yeoman` 384240255038; `how-to-clean-a-metal-smoking-pipe` 386155839550; `stretch-your-cannabis-stash-in-lockdown` 386703884350; `best-smoke-shops-in-toronto` 386766274622; `how-to-smoke-a-pipe` 386828959806; `lockdown-cannabis-strains-for-2020` 387040346174; `redesigning-home-grow-grass-and-grain-co` 387607953470; `powerful-people-and-smoking-pipes` 389418811454; `how-to-use-hemp-wick` 389530419262; `how-cannabis-makes-your-life-happier` 390029672510; `canada-and-the-cannabis-stigma` 390193840190; `a-beginners-guide-to-hash` 390461456446; `does-coughing-get-you-higher` 390533677118; `does-legalization-affect-youth-cannabis-use` 390689783870; `the-best-cannabis-strains-for-autumn` 390882656318; `what-you-need-to-know-about-coffee-and-cannabis` 390950355006; `how-to-manage-your-weed-tolerance` 391025164350; `do-genetics-influence-your-cannabis-response` 391095255102; `history-of-cannabis-persecutions-in-canada` 391132086334; `the-origins-of-the-metal-smoking-pipe` 555570528318; `the-pros-and-cons-of-metal-smoking-pipes` 555671552062; `how-to-choose-the-best-rolling-tray` 555709530174; `a-beginners-guide-to-pipes` 555759042622; `the-brockton-versus-the-proto-pipe` 555787485246; `celebrating-craft-cannabis-with-lowell-farms-origin-collection` 555822841918; `why-metal-pipes-are-better-than-glass-pipes` 555916591166; `4-reasons-to-love-clippers-lighters` 555935399998; `how-to-clean-a-weed-pipe` 555980128318; `what-is-grasscity` 556011061310; `5-tips-to-find-the-perfect-pot-pipe` 556024660030; `why-you-should-try-king-palm` 556070043710; `10-classic-smoking-pipe-types` 556097503294; `the-pot-leaf-in-history` 556123291710; `how-to-clean-a-metal-one-hitter` 556181946430; `does-smoking-more-get-you-higher` 556204392510; `recreational-cannabis-and-canna-provisions` 556232900670; `how-to-choose-the-best-pipe-tobacco` 556247744574; `cannabis-myths-does-thc-indicate-the-strength-of-a-cannabis-strain` 556274876478; `whats-to-come-for-canadian-cannabis` 556301156414; `why-you-should-try-metal-weed-pipes` 556330516542; `five-cannabis-cookbooks-to-try-this-fall` 556370133054; `3-benefits-of-a-smoking-pipe-with-a-lid` 556395823166; `room-to-grow-in-the-canadian-cannabis-industry` 556423118910; `4-easy-holiday-gifts-for-the-stoner-in-your-life` 556444483646; `the-bright-history-of-brass` 556481904702; `what-made-cannabis-essential-in-2020` 556510675006; `cannabis-in-film-history` 556535119934; `how-to-pick-the-best-pipe-for-you` 556675366974; `the-parkdale-brass-story` 556704071742; `how-to-roll-a-joint` 556722421822; `how-to-roll-a-blunt` 556751880254; `the-ancient-history-of-hemp` 556791660606; `cannabis-and-sustainability` 556812402750; `smoking-legends-who-invented-the-proto-pipe` 556869713982; `how-to-clean-a-santa-cruz-shredder` 556914737214; `what-are-the-parts-of-a-pipe` 556932792382; `how-to-use-pipe-screens` 557085163582; `indulge-in-cannabis-vodka-this-summer` 557137657918; `will-cannabis-lounges-come-to-canada` 557285179454; `national-cannabis-festivals-in-2022` 557329907774; `does-weed-have-calories` 557338558526; `what-is-weed-aesthetic` 557381877822; `how-long-does-weed-stay-good` 557381943358; `pipe-vs-bong-for-smoking-weed` 557382074430; `how-to-inhale-weed` 557389676606; `how-to-recover-from-edibles` 557475790910; `best-things-to-do-when-high` 557475823678; `how-to-roll-a-rose-blunt` 557476151358; `all-you-need-to-know-about-taking-a-tolerance-break-from-weed` 557492011070; `the-science-behind-why-weed-makes-you-hungry` 557492043838; `how-to-smoke-shatter` 557507444798; `how-to-come-down-from-a-high` 604615246146; `how-long-does-cannabis-stay-good` 605670375746; `why-is-a-proto-pipe-so-expensive-a-deep-dive-into-the-cannabis-accessories-industry` 605898178882; `the-rise-and-fall-of-the-proto-pipe-a-cannabis-legend` 607094276418; `slow-smoking-on-the-go-with-the-bellwoods` 608697352514; `revive-your-smoking-ritual` 608903135554. Each one's `publishedAt` before the change is in [`backup/2026-12-09/articles-to-hide-state.json`](backup/2026-12-09/articles-to-hide-state.json).

**Redirects deleted (21), for re-creation.**

| ID (`UrlRedirect/…`) | Path | Target | Set |
| --- | --- | --- | --- |
| 163826073662 | `/collections/shop/products/the-brockton` | `/collections/shop/products/brockton-mk2` | Brockton (D-72) |
| 163826106430 | `/products/brockton` | `/products/brockton-mk2` | Brockton (D-72) |
| 164128325694 | `/products/the-brockton` | `/products/brockton-mk2` | Brockton (D-72) |
| 251188641854 | `/products/copy-of-the-brockton-mk2-special-edition` | `/products/brockton-mk2-special-edition` | Brockton (D-72) |
| 254614110270 | `/collections/coming-soon/products/dark-fire-cigar-spills` | `/` | Legacy (OD-3) |
| 254614143038 | `/products/dark-fire-cigar-spills` | `/` | Legacy (OD-3) |
| 261592252478 | `/pages/stocklist` | `/` | Legacy (OD-3) |
| 262445432894 | `/en-us/pages/stocklist` | `/` | Legacy (OD-3) |
| 441243042114 | `/products/aerospaced-by-higher-standards-4-piece-grinder-2-5` | `/` | Legacy (OD-3) |
| 441243074882 | `/collections/grinders/products/santa-cruz-shredder-2-piece-grinder-2` | `/` | Legacy (OD-3) |
| 441243107650 | `/products/santa-cruz-shredder-2-piece-grinder-2` | `/` | Legacy (OD-3) |
| 441243140418 | `/pages/follow-us-on-instagram-parkdale_brass` | `/` | Legacy (OD-3) |
| 441243205954 | `/pages/contests` | `/` | Legacy (OD-3) |
| 441243238722 | `/pages/the-brockton-in-action` | `/` | Legacy (OD-3) |
| 441243271490 | `/pages/smokes-from-the-bottom` | `/` | Legacy (OD-3) |
| 441243337026 | `/pages/store-locator` | `/` | Legacy (OD-3) |
| 441243369794 | `/pages/sca-affiliate-empty-page` | `/` | Legacy (OD-3) |
| 441243402562 | `/pages/parkdale` | `/` | Legacy (OD-3) |
| 441243435330 | `/pages/sitemap` | `/` | Legacy (OD-3) |
| 441243468098 | `/pages/protective-magnetic-lid` | `/` | Legacy (OD-3) |
| 491969675586 | `/blogs/news/blog-post` | `/blogs/news/fathers-day-24` | Legacy (OD-3) |

The 4 Brockton sources come back with the D-39 rows, pointing at `/products/the-brockton-signet`, once both jewelry products are published.

**`seo.hidden` values deleted (4).** Each was `number_integer`, value `1`: `our-story` (`Page/171437818178`, `Metafield/195247266070850`); `why-brass` (`Page/171437883714`, `Metafield/195247266103618`); `jewelry-care` (`Page/171437916482`, `Metafield/195247266136386`); `size-guide` (`Page/171437949250`, `Metafield/195247266169154`).

**Redirects created (23).**

| ID (`UrlRedirect/…`) | Path | Target |
| --- | --- | --- |
| 794498728258 | `/blogs/news/brass-jewelry-for-men-ultimate-guide-style-care-timeless-appeal` | `/blogs/news/brass-jewelry` |
| 794498761026 | `/blogs/news/ultimate-guide-mens-brass-jewelry-style-care-comeback` | `/blogs/news/brass-jewelry` |
| 794498793794 | `/blogs/news/brass-vs-bronze-jewelry` | `/blogs/news/brass-vs-bronze-jewelry-guide` |
| 794498826562 | `/blogs/news/does-brass-green` | `/blogs/news/does-brass-turn-green` |
| 794498859330 | `/blogs/news/does-brass-turn-your-jewelry-green` | `/blogs/news/does-brass-turn-green` |
| 794498892098 | `/blogs/news/does-brass-turned-green` | `/blogs/news/does-brass-turn-green` |
| 794498924866 | `/blogs/news/why-does-brass-jewelry-turn-green-the-science-explained` | `/blogs/news/does-brass-turn-green` |
| 794498957634 | `/blogs/news/why-does-brass-turn-green` | `/blogs/news/does-brass-turn-green` |
| 794498990402 | `/blogs/news/does-brass-jewelry-turn-your-skin-green` | `/blogs/news/does-brass-turn-your-skin-green` |
| 794499023170 | `/blogs/news/does-brass-turn-skin-green` | `/blogs/news/does-brass-turn-your-skin-green` |
| 794499055938 | `/blogs/news/does-green-stain-from-brass-harmful` | `/blogs/news/does-brass-turn-your-skin-green` |
| 794499088706 | `/blogs/news/what-exactly-is-gold-plated-brass-jewelry` | `/blogs/news/gold-plated-brass-jewelry` |
| 794499121474 | `/blogs/news/what-is-gold-plated-brass-jewelry` | `/blogs/news/gold-plated-brass-jewelry` |
| 794499154242 | `/blogs/mens-jewelry-durability` | `/blogs/news/mens-brass-jewelry-durability` |
| 794499187010 | `/blogs` | `/blogs/news/tagged/journal` |
| 794499219778 | `/blogs/news/what-is-brass-of-made-of` | `/blogs/news/what-is-brass-made-of` |
| 794499252546 | `/blogs/news/what-is-jewely-metal` | `/blogs/news/what-is-brass-made-of` |
| 794499285314 | `/about` | `/pages/our-story` |
| 794499318082 | `/about-us` | `/pages/our-story` |
| 794499350850 | `/our-story` | `/pages/our-story` |
| 794499383618 | `/blogs/news/the-parkdale-brass-story` | `/pages/our-story` |
| 794499416386 | `/blogs/jewelry-stories/does-brass-jewelry-tarnish` | `/blogs/news/does-brass-tarnish` |
| 794499449154 | `/blogs/news/the-straight-answer-will-brass-jewelry-tarnish` | `/blogs/news/does-brass-tarnish` |

**E-09 rows not created (22).** `/products/the-bellwoods-one-hitter` → `/products/the-bellwoods-pendant`; `/collections/shop/products/the-brockton` → `/products/the-brockton-signet`; `/products/brockton` → `/products/the-brockton-signet`; `/products/brockton-mk2` → `/products/the-brockton-signet`; `/products/brockton-mk2-special-edition` → `/products/the-brockton-signet`; `/products/copy-of-the-brockton-mk2-special-edition` → `/products/the-brockton-signet`; `/products/the-brockton` → `/products/the-brockton-signet`; `/blogs/news/does-brass-jewelry-tarnish` → `/blogs/news/does-brass-tarnish`; `/blogs/news/brass-jewelry-tarnish` → `/blogs/news/does-brass-tarnish`; `/blogs/news/is-brass-jewelry-good` → `/blogs/news/is-brass-good-for-jewelry`; `/blogs/news/does-brass-jewelry-turn-green` → `/blogs/news/does-brass-turn-green`; `/blogs/news/why-your-brass-jewelry-needs-polishing` → `/blogs/news/how-to-clean-brass-jewelry`; `/blogs/news/does-brass-jewelry-turn-skin-green` → `/blogs/news/does-brass-turn-your-skin-green`; `/blogs/news/brass-mens-jewelry` → `/blogs/news/brass-jewelry`; `/blogs/news/why-cleaning-brass-jewelry-matters` → `/blogs/news/how-to-clean-brass-jewelry`; `/blogs/news/why-cleaning-your-brass-jewelry-is-essential` → `/blogs/news/how-to-clean-brass-jewelry`; `/blogs/news/will-brass-jewelry-tarnish` → `/blogs/news/does-brass-tarnish`; `/blogs/news/importance-right-brass-cleaner` → `/blogs/news/how-to-clean-brass-jewelry`; `/blogs/news/is-brass-good-metal-for-mens-jewelry` → `/blogs/news/is-brass-good-for-jewelry`; `/blogs/news/brass-tarnish-jewelry-changes-color` → `/blogs/news/does-brass-tarnish`; `/blogs/news/importance-cleaning-brass-jewelry` → `/blogs/news/how-to-clean-brass-jewelry`; `/blogs/news/what-is-brass-jewelry-metal` → `/blogs/news/what-is-brass-made-of`.

### Verification of the clean-up (independent, 2026-12-09, 17:02 to 17:30 UTC)

A second agent session, read-only (Admin queries; the live site logged out, paced, 121 requests, no 429). Full tables: [`changes/launch-cleanup-2026-12-09.md`](changes/launch-cleanup-2026-12-09.md) §7.

| Part | Result |
| --- | --- |
| 78 articles hidden | **Pass.** 30 published, the 30 `journal` IDs of the backup; 103 hidden; 133 in all. `/blogs/news` pages 1 to 6 list those 30 only; 6 more hidden URLs return 404; the feed and the articles sitemap list 30 |
| 21 redirects deleted | **Pass.** None left in Admin; 21 of 21 paths return 404 directly |
| 23 redirects created | **Pass.** Each equals its E-09 row; none to `/`, none to a 404, no chain; 23 of 23 give one 301, then 200. The 7 D-39 rows and the 15 consolidation rows are absent |
| `seo.hidden` on four pages | **Pass.** Gone on each; the pages are 200, indexable and in the sitemap. The four jewelry collections are unchanged |
| 14 legacy collections | **Fail (not done).** Still on 4 publications each; 200 and indexable; in the sitemap; listed on `/collections`; two of them come back from predictive search for "pipe" |
| Drop Yoast | **Not done.** Still installed, embed enabled in the live theme. The pages show one set of `og:` tags and no `aggregateRating` |
| Nothing else changed | **Pass for the clean-up.** Menus, policies, markets, pages and the 12 legacy products are unchanged; theme `196453663042` is MAIN and untouched since 2026-11-30. The four D-74 products (16:50 UTC) and the unpublished theme `197090640194` (16:53 UTC) were changed by the D-74 build, not by the clean-up |
| Console | No theme error on 6 pages. GTM still loads (E-18) |

## D-74 theme published (observed 2026-12-10)

- At 03:40 UTC on 2026-12-10 the Admin theme list showed `197090640194` "Parkdale Brass · Archive · D-74 notify" as MAIN and `196453663042` as unpublished. The owner published it in Admin; the agent didn't. Before the publish, `templates/index.json` on the theme equalled the repo at `d51ca8f`.
- Follow-ups that were waiting for this publish: the 7 D-39 redirects and the QA re-tests (`qa-results.md`).
- 2026-12-10: the four "STG | 24-02-26 | V1.0.1" themes were deleted with the owner's OK (E-24), and the live theme was duplicated to `197111054658` "Parkdale Brass · Archive · AI editorial" for the AI editorial banner (E-23, D-75). It's unpublished; the owner publishes it.
- 2026-12-10: the editorial label on `197111054658` changed to "Concept render" (owner). The copy is still unpublished; the live theme is `197090640194`. The 7 D-39 redirects were created and checked on the live site: each is one 301 to a page that returns 200 (E-25).
- 2026-12-10: the owner published `197111054658` "Parkdale Brass · Archive · AI editorial"; `197090640194` is now unpublished and is the rollback. Checked on the live site: the editorial banner shows the AI images with "Concept render" at 1440 and 390; The Brockton product page still shows "Sold out", the notify form and OutOfStock structured data; `/products/brockton-mk2` gives a 301 to `/products/the-brockton-signet`.
- 2026-12-10: the owner published `197130846530` "Parkdale Brass · Archive · consent link" (E-26, D-76); `197111054658` is the rollback. Checked live at 390 on `/` and `/products/the-brockton-signet`: the shorter consent line, "Contact details" to `/policies/terms-of-service` (200) and "Privacy policy" links, no address on either page.
- 2026-12-10: "Does brass rust?" published (E-30). Duplicated live `197130846530` to `197137957186` "Parkdale Brass · Archive · article author" with the D-79 structured-data change (E-31); waiting for the owner to publish it.
- 2026-12-10: the owner published `197137957186` "Parkdale Brass · Archive · article author" (E-31, D-79); `197130846530` is the rollback. Checked live: the new article's JSON-LD author is `Organization` "Parkdale Brass" with the shop URL; a legacy article keeps `Person`; home 200. `seo/themes.json` updated for the publish guard.
