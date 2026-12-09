# Launch clean-up, 2026-12-09

| | |
| --- | --- |
| Tracker | [`owner-inputs.md`](../owner-inputs.md) E-21; also E-08, E-09, E-11, G-05 |
| Trigger | [`launch-status-2026-12-08.md`](../launch-status-2026-12-08.md): eight days after the Archive theme was published, runbook Steps 5.3, 5.4, 6.2 and 7 hadn't run. 78 cannabis and pipe articles and 14 legacy collections were public on the jewelry site, five redirects ended on a 404, 16 old paths redirected to the homepage and the four content pages were hidden from search |
| Approval | Owner, in chat, 2026-12-09, after being told the list by name: **"Go on the clean-up, drop Yoast"**. Earlier approvals for each part: D-69 (articles, collections, the 17 redirects, the E-09 rows), D-72 (the 4 Brockton redirects, `the-bright-history-of-brass`), D-73 (6) (`seo.hidden` on the four pages), under the standing approval D-28. The owner was told before each deletion: the 21 redirects by path and the four metafield values by page |
| Runbook | [`coming-soon-runbook.md`](../coming-soon-runbook.md) Steps 5.3, 5.4, 6.2, 7.1 to 7.4; rollback §4 |
| Backup | [`backup/2026-12-09/`](../backup/2026-12-09/README.md), taken 16:36 to 16:38 UTC before the first change; article bodies in [`backup/launch-2026-11-30/articles-to-hide/`](../backup/launch-2026-11-30/articles-to-hide/) |
| Log | [`launch-log.md`](../launch-log.md), section "Launch clean-up 2026-12-09": every ID, path and target |
| Status | **Done in part, 2026-12-09.** Four of five parts are applied and verified. **The 14 legacy collections are still published:** the connector refuses the mutation, so it is the owner's step in Admin (§4). **Yoast is still installed:** uninstalling an app is the owner's step in Admin (§4) |

Tools: Shopify Admin GraphQL through the Shopify connector, and headless Chromium on `https://parkdalebrass.com`, logged out, about 9 seconds between requests. No theme was pushed or published, no app was uninstalled, and no product, menu, policy, market or billing setting was touched. Nothing was deleted except the 21 redirects and the four `seo.hidden` values the owner approved.

## 1 · What was asked and what was done

| # | Part | Runbook | Result |
| --- | --- | --- | --- |
| 1 | Unpublish the 14 legacy collections from every publication | 5.3 | **Not done: refused by the connector.** 0 of 14 changed. Owner's step (§4) |
| 2 | Hide the 78 legacy articles | 5.4 | **Done: 78 of 78** hidden. 30 articles stay published, all tagged `journal`. None deleted |
| 3 | Delete the 4 old Brockton redirects | 7.2 | **Done: 4 of 4** |
| 4 | Delete the 17 legacy redirects (16 to `/`, and `/blogs/news/blog-post`) | 7.1 | **Done: 17 of 17** |
| 5 | Create the E-09 redirects that can go live now | 7.3 | **Done: 23 of 23** created. 22 rows held back (7 D-39, 15 article consolidations) |
| 6 | Delete `seo.hidden` on `our-story`, `why-brass`, `jewelry-care`, `size-guide` | 6.2 | **Done: 4 of 4**. The four pages are indexable |
| 7 | "Drop Yoast" (G-05) | n/a | **Not done: owner's step in Admin** (§4). The decision is recorded |

Redirect count: 21 before, 0 after the deletions, **23** now.

Not part of this clean-up, and not touched: homepage title and description in Preferences (E-11), the "Contact information" policy and business address, the markets, the Admin app clean-up (E-18), the privacy policy, the CCPA link and page (deferred, D-73), the 12 legacy products (Draft since 2026-12-07; left as they are) and the four D-74 jewelry products (stay Draft).

## 2 · Backup and pre-checks

Read fresh on 2026-12-09 and compared with [`backup/launch-2026-11-30/`](../backup/launch-2026-11-30/README.md):

- **Redirects:** 21, each ID, path and target as on 2026-11-30.
- **Articles:** none updated since 2026-11-28 02:22 UTC; 108 published (78 legacy, 30 `journal`), 25 hidden. The 78 are the first 78 published articles by ID, none tagged `journal`. All 78 bodies were already saved, so none was saved again.
- **Collections:** the 14 legacy ones each on Online Store, Facebook & Instagram, Inbox and Whatnot (56 rows); the 4 jewelry ones on the Online Store only, `seo.hidden` = 1.
- **Pages:** `seo.hidden` = 1 (`number_integer`) on the four content pages, with the metafield IDs of 2026-11-30.

Before the redirects were created, each of the 23 source paths was requested on the live site and returned 404, and each of the 10 targets returned 200 with no `noindex`. The 8 target articles are all published and tagged `journal`. `/pages/our-story` was made indexable first (part 6), then `/about`, `/about-us`, `/our-story` and `/blogs/news/the-parkdale-brass-story` were pointed at it.

## 3 · What changed

### 3.1 · Articles hidden (78)

`articleUpdate(id, article: { isPublished: false })`, three batches of 26, 16:38 to 16:40 UTC. Only the published state was sent. The 78 handles and IDs are in [`launch-log.md`](../launch-log.md) and in [`articles-to-hide-state.json`](../backup/2026-12-09/articles-to-hide-state.json) with each `publishedAt`. They are the 72 OD-9 rows, the 4 OD-8 rows, `the-parkdale-brass-story` (OD-13) and `the-bright-history-of-brass` (D-72).

### 3.2 · Redirects deleted (21)

`urlRedirectDelete`, 16:40 to 16:41 UTC. The mutation is allowed by the connector.

| Set | Count | Paths |
| --- | ---: | --- |
| Brockton (D-72) | 4 | `/collections/shop/products/the-brockton`, `/products/brockton`, `/products/the-brockton` (each to the `brockton-mk2` product), `/products/copy-of-the-brockton-mk2-special-edition` (to `brockton-mk2-special-edition`) |
| Legacy to `/` (OD-3) | 16 | `/collections/coming-soon/products/dark-fire-cigar-spills`, `/products/dark-fire-cigar-spills`, `/pages/stocklist`, `/en-us/pages/stocklist`, `/products/aerospaced-by-higher-standards-4-piece-grinder-2-5`, `/collections/grinders/products/santa-cruz-shredder-2-piece-grinder-2`, `/products/santa-cruz-shredder-2-piece-grinder-2`, `/pages/follow-us-on-instagram-parkdale_brass`, `/pages/contests`, `/pages/the-brockton-in-action`, `/pages/smokes-from-the-bottom`, `/pages/store-locator`, `/pages/sca-affiliate-empty-page`, `/pages/parkdale`, `/pages/sitemap`, `/pages/protective-magnetic-lid` |
| Legacy blog post (OD-3) | 1 | `/blogs/news/blog-post` (to `/blogs/news/fathers-day-24`, a hidden article) |

Each ID, path and target: [`redirects-before.csv`](../backup/2026-12-09/redirects-before.csv) and the table in `launch-log.md`. The 4 Brockton sources come back with the D-39 rows, pointing at `/products/the-brockton-signet`, once both jewelry products are published.

### 3.3 · `seo.hidden` deleted on four pages

`metafieldsDelete` by owner ID, namespace `seo` and key `hidden`, 16:41 UTC. Old IDs and values: [`pages-seo-hidden-before.json`](../backup/2026-12-09/pages-seo-hidden-before.json). No page body, title, handle or template changed. The four jewelry collections keep `seo.hidden` = 1.

### 3.4 · Redirects created (23)

`urlRedirectCreate`, 16:47 UTC. The list with the new IDs is [`E-09-coming-soon.csv`](../backup/2026-12-09/E-09-coming-soon.csv): 19 dead or misspelt paths (17 under `/blogs/news/` or `/blogs`, including `/blogs` → `/blogs/news/tagged/journal`, plus `/blogs/jewelry-stories/does-brass-jewelry-tarnish` and `/blogs/news/the-straight-answer-will-brass-jewelry-tarnish`) and the 4 Our Story rows. Targets: 8 published `journal` articles, `/blogs/news/tagged/journal` and `/pages/our-story`. None is a redirect source, a hidden page or the homepage (D-16).

### 3.5 · E-09 rows held back (22)

| Rows | Count | Why not now |
| --- | ---: | --- |
| D-39: `/products/brockton-mk2`, `/products/brockton-mk2-special-edition`, `/products/the-bellwoods-one-hitter`, and the 4 old Brockton paths | 7 | Their targets, `/products/the-brockton-signet` and `/products/the-bellwoods-pendant`, are Draft and return 404. No redirect to a 404 (D-16, OD-1, D-72). All 7 go live together once both products are published |
| E-07 consolidations: `does-brass-jewelry-tarnish`, `will-brass-jewelry-tarnish`, `brass-tarnish-jewelry-changes-color`, `brass-jewelry-tarnish`, `does-brass-jewelry-turn-green`, `does-brass-jewelry-turn-skin-green`, `brass-mens-jewelry`, `is-brass-jewelry-good`, `is-brass-good-metal-for-mens-jewelry`, `what-is-brass-jewelry-metal` | 10 | Each source is a published `journal` article. Its content is merged into the kept article first (E-07), then it is hidden and its redirect created |
| Cleaning merges: `importance-cleaning-brass-jewelry`, `why-cleaning-brass-jewelry-matters`, `why-cleaning-your-brass-jewelry-is-essential`, `why-your-brass-jewelry-needs-polishing`, `importance-right-brass-cleaner` | 5 | They wait for `how-to-clean-brass-jewelry` to be rewritten as a cleaning guide (OD-10) |

## 4 · Left for the owner

### 4.1 · Unpublish the 14 legacy collections (runbook Step 5.3)

The connector refused `publishableUnpublish` before it reached the store: "Unpublishing is blocked to prevent accidental storefront catalog removal." It is a safety rule of the connector, not a missing permission, so the agent didn't retry it or look for another route. Until this is done, `/collections/metal-smoking-pipes` and the other 13 still open on the jewelry site (with no products), `/collections` lists them by name, and the sitemap lists them.

In Shopify Admin:

1. Go to **Products → Collections**.
2. Tick these 14 collections (not Jewelry, Bracelets, Necklaces or Rings): Metal Smoking Pipes, Shop, Coming Soon, Accessories, Cleaning, Grinders, Vaporizers, Lighters and Matches, Trays, Containers, Pipe Accessories, Apparel, Etsy, Featured Products.
3. In the bar that appears, open the **⋯** menu and choose **Exclude from sales channels** (Shopify may label it "Make collections unavailable"). Tick **every** channel listed: Online Store, Facebook & Instagram, Inbox, Whatnot. Confirm.
4. If the bulk action isn't offered, open each collection, and in the **Publishing** card choose **Manage**, untick every channel, then **Done** and **Save**.
5. Don't delete any collection.
6. Tell the agent. It then checks that each of the 14 has 0 publications, that the 14 URLs return 404, that `/collections` lists only the four jewelry collections and that the sitemap no longer lists them.

Direct links, `https://admin.shopify.com/store/parkdale-brass/collections/<ID>`:

| Collection | Handle | ID |
| --- | --- | --- |
| Metal Smoking Pipes | `metal-smoking-pipes` | 158879023166 |
| Shop | `shop` | 158888558654 |
| Coming Soon | `coming-soon` | 181557461054 |
| Accessories | `accessories` | 260616519742 |
| Cleaning | `cleaning` | 261273354302 |
| Grinders | `grinders` | 261273387070 |
| Vaporizers | `vaporizers` | 261273452606 |
| Lighters and Matches | `lighters-and-matches` | 261273583678 |
| Trays | `trays` | 261273747518 |
| Containers | `containers` | 261287936062 |
| Pipe Accessories | `pipe-accessories` | 261361926206 |
| Apparel | `apparel` | 261373624382 |
| Etsy | `etsy` | 261430411326 |
| Featured Products | `featured-products` | 266174103614 |

### 4.2 · Drop Yoast (G-05)

The owner's decision on 2026-12-09 is to drop Yoast SEO. The agent can't do it: no Admin API call uninstalls another app, and the Yoast embed is a setting in the live theme `196453663042`, which no one pushes to. Uninstalling the app removes its embed with it.

In Shopify Admin:

1. **Settings → Apps and sales channels**.
2. On the **Yoast SEO** row, open **⋯** and choose **Uninstall**. Confirm.
3. Tell the agent. It then checks the live `<head>` on the homepage, a content page and an article: one `og:` and `twitter:` set and the JSON-LD from the theme, no Yoast block, no `aggregateRating`.

To know before you click: uninstalling deletes what Yoast stores for the store (its settings, and any SEO titles or descriptions typed in Yoast's own screens), and it can't be undone. If Yoast is on a paid plan, uninstalling ends the charge; billing is yours to check. The theme prints its own titles, descriptions, social tags and JSON-LD, so no page loses them. The unpublished D-74 theme copy was stopped because the live theme has this embed and the repo doesn't ([`qa-results.md`](../qa-results.md)); with Yoast gone that difference goes too.

### 4.3 · Still open from the status audit, unchanged today

Homepage title and description in **Online Store → Preferences** (E-11); the "Contact information" policy and the business address; the US and International markets; the ten Admin clean-up steps (E-18) and then the privacy policy; the Search Console steps (Step 10), best done after §4.1 so the sitemap is clean.

## 5 · Verification

Admin read-back, 2026-12-09 16:48 UTC (queries only):

| Check | Result |
| --- | --- |
| Published articles | **30**, each tagged exactly `journal`. 103 hidden: the 25 from before and the 78 of today (`updatedAt` 16:38 to 16:40 UTC) |
| Redirects | **23**, each ID, path and target as created; none of the 21 old ones left |
| Four content pages | `seo.hidden` is gone on each; `templateSuffix` unchanged (`our-story`, `why-brass`, `jewelry-care`, `size-guide`); still published |
| Four jewelry collections | `seo.hidden` = 1, Online Store only: untouched |
| 14 legacy collections | **Still 4 publications each, all published** (§4.1) |

Live site, logged out, theme `196453663042` on every page, 16:47 to 16:59 UTC, paced. Every result is from a 200, 301 or 404 response; no 429 was met.

| Check | Result |
| --- | --- |
| The 23 new redirects | **23 of 23**: one 301 to the listed target, which returns 200 with no `noindex` |
| The 4 old Brockton paths | **4 of 4** return 404 directly, with no redirect |
| The 17 deleted legacy paths | **17 of 17** return 404 directly (`/en-us/pages/stocklist` included). None goes to the homepage any more |
| No redirect ends on a 404 or on the homepage | **Pass**: all 23 targets return 200 and none is `/` |
| Hidden articles | `how-cannabis-makes-your-life-happier`, `how-to-clean-a-metal-smoking-pipe`, `the-bright-history-of-brass`, `revive-your-smoking-ritual`: 404 on the Archive "Page not found" page. `the-parkdale-brass-story`: 301 to `/pages/our-story`. 5 of 78 requested; the other 73 rest on the Admin read |
| `/blogs/news` | 200; page 6 is now empty (30 articles on 5 pages) |
| `/blogs/news/tagged/journal` | 200, unchanged |
| Site search | "pipe": no results. "cannabis": no results. "brockton": 4 results, the four content pages (they name The Brockton); no legacy article and no product |
| Four content pages | 200, **no `noindex` robots tag**, canonical to itself, on their own templates |
| Four jewelry collections | 200, still `noindex,nofollow` |
| `/sitemap.xml` | Pages: `contact-us`, `ccpa-opt-out`, and now **`our-story`, `why-brass`, `jewelry-care`, `size-guide`**. Articles: **30**, the `journal` ones only (was 108). Blogs: `/blogs/news`. No product sitemap. **Collections: still the 14 legacy ones** (§4.1) |
| `/collections/metal-smoking-pipes`, `/collections/apparel`, `/collections` | **Still 200** (§4.1) |
| `/` | 200, H1 "Made to wear. Made to age."; `<title>` still "Parkdale Brass" (E-11, owner) |

Not tested: the other 73 hidden article URLs one by one; the `/blogs/news` pages 2 to 5; real devices; anything that needs a sign-in. `shopify theme check` wasn't run: no theme file changed. `python3 .github/scripts/check_docs.py` passes.

Raw output: `scratchpad/cleanup/` in the session (`pre.json`, `post1.json`, `post2.json`), not in the repo.

## 6 · Rollback, per part

| Part | How | Time |
| --- | --- | --- |
| Articles | `articleUpdate(id, article: { isPublished: true, publishDate: <saved publishedAt> })` for each of the 78, from [`articles-to-hide-state.json`](../backup/2026-12-09/articles-to-hide-state.json). Bodies were never changed, so nothing is restored from the redacted HTML files | 10 min |
| Redirects created | `urlRedirectDelete` for the 23 IDs in [`E-09-coming-soon.csv`](../backup/2026-12-09/E-09-coming-soon.csv) | 3 min |
| Redirects deleted | `urlRedirectCreate` with the path and target of each of the 21 rows in [`redirects-before.csv`](../backup/2026-12-09/redirects-before.csv). They get new IDs: log them. Only as part of a full rollback to Craft with the pipes Active again; otherwise 5 of them end on a 404 and 16 on the homepage, which D-16 forbids | 5 min |
| `seo.hidden` | `metafieldsSet` on each of the four pages: namespace `seo`, key `hidden`, type `number_integer`, value `1`. New metafield IDs | 2 min |
| Collections | Nothing to roll back (nothing changed). After the owner's step: publish each of the 14 again to the 4 publications in [`collections-publications-before.json`](../backup/2026-12-09/collections-publications-before.json) | 5 min |
| Yoast | Nothing to roll back (nothing changed). After an uninstall: reinstall from the Shopify App Store and turn its embed on again; its earlier data doesn't come back | n/a |

Not reversible: the time the 78 article URLs and the 21 old paths spend returning 404.

## 7 · Verification (independent, 2026-12-09, 17:02 to 17:30 UTC)

A second agent session checked the store and the live site again without using the results above. Read-only: Admin GraphQL queries, and headless Chromium on `https://parkdalebrass.com`, logged out, about 9 seconds between requests, 121 requests, no 429. Nothing was changed. Raw output: `scratchpad/verify-cleanup/` in the session, not in the repo.

### 7.1 · Admin

| Check | Result |
| --- | --- |
| Articles | 133, none deleted. **30 published**: the same 30 IDs as `keepPublished` in the backup, each tagged exactly `journal`, `publishedAt` and `updatedAt` unchanged. **103 hidden**: the 25 from before (dates of 2026-11-27 and 2026-11-28) and 78 updated today from 16:38:32 to 16:40:42 UTC. The 78 handles equal the 78 `article` rows of `E-08-unpublish.csv` |
| Redirects | **23**, and `urlRedirectsCount` is 23. Each ID, path and target equals `E-09-coming-soon.csv`, and each pair is a row of `E-09-redirects.csv`. No target is `/`. No target is a redirect source (no chain, no loop). The 8 target articles are published. None of the 7 D-39 paths and none of the 15 consolidation paths has a redirect. None of the 21 old IDs is left |
| Four content pages | `seo.hidden` is null on each; published; `templateSuffix` unchanged; `updatedAt` 16:41:25 UTC. The other 16 pages are unchanged (20 pages in all) |
| Four jewelry collections | Online Store only, `seo.hidden` = 1, same metafield IDs, `updatedAt` 2026-12-08: unchanged |
| **14 legacy collections** | **Fail: each is still published on 4 publications** (`31212404798`, `42672619582`, `44203671614`, `329615475010`). 18 collections in all, none deleted |
| Products | 18: 17 Draft, 1 Archived, on no publication. The 12 legacy ones are unchanged since 2026-12-07. The four D-74 products are Draft with no publication, but their `updatedAt` is **2026-12-09 16:50:29 UTC**: something outside this clean-up updated them during the clean-up (the D-74 build runs in the same session) |
| Themes | 20. `196453663042` is MAIN, last updated 2026-11-30 17:07:51 UTC, so nothing was pushed to it. `168071168322` (Craft) and `196658889026` are unpublished. The unpublished `197090640194` "D-74 notify" was updated at 16:53:09 UTC today (D-74 build, not this clean-up) |
| Menus | 10, every item ID, title and URL as in `backup/launch-2026-11-30/menus.json` |
| Policies | 5, `updatedAt` as in the status audit (privacy 2019; the others 2026-11-30) |
| Markets | Canada, International and US, all ACTIVE: unchanged |
| Homepage SEO | `shop.description` is still the smoking-pipes text |
| Yoast SEO | Still installed. Its `yoast-seo-metatags` embed is enabled in the live theme's `config/settings_data.json` |

### 7.2 · Live site

Every page reported theme `196453663042`.

| Check | Result |
| --- | --- |
| `/` | 200. H1 "Made to wear. Made to age.". No pipe or cannabis word in the visible text, no product link. **`<title>` "Parkdale Brass" and the meta and `og:` descriptions are still the smoking-pipes text** (E-11, owner) |
| `/blogs/news`, pages 1 to 6 | 200. 6 articles on each of pages 1 to 5, page 6 empty: 30 distinct articles, exactly the 30 `journal` handles. No pipe or cannabis word on any page |
| `/blogs/news/tagged/journal` (pages 1 and 5) | 200, `journal` articles only |
| `/blogs/news/tagged/cannabis`, `/blogs/news/tagged/pipes` | 404 |
| `/blogs/news.atom` | 30 entries, the `journal` ones; no cannabis or pipe text |
| Hidden articles | 6 more requested (`best-smoke-shops-in-toronto`, `how-to-roll-a-joint`, `slow-smoking-on-the-go-with-the-bellwoods`, `pipe-vs-bong-for-smoking-weed`, `the-bright-history-of-brass`, `5-essential-smoking-accessories-everyone-needs`): **6 of 6 return 404**. With §5 that is 10 of the 78 by URL; the rest stand on the Admin read |
| **Legacy collections** | **Fail.** `/collections/metal-smoking-pipes`, `/collections/apparel`, `/collections/grinders`, `/collections/shop`, `/collections/pipe-accessories` and `/collections/vaporizers` return **200**, with no `noindex`. `metal-smoking-pipes` prints its pipe description ("we craft metal smoking pipes for smokers of all kinds"); the others show "0 pieces" |
| **`/collections`** | **Fail.** 200, lists all 18 collections, the 14 legacy ones by name and the pipes description |
| `/collections/all` | 200, 0 pieces. `/products.json` returns no product |
| Search results page | "pipe", "pipes", "weed", "cannabis", "marijuana", "tobacco", "grinder": no results. "brockton" and "bellwoods": the four content pages only. "smoke" and "smoking": one result, the `journal` article `brass-jewelry` (its body has the word "smoke" once) |
| **Predictive search** | **`/search/suggest.json?q=pipe` returns two collections, Pipe Accessories and Metal Smoking Pipes** (no product, page or article). The header search dropdown wasn't opened in a browser; it goes away with §4.1 |
| `/sitemap.xml` | Pages: `contact-us`, `ccpa-opt-out`, `our-story`, `why-brass`, `jewelry-care`, `size-guide`. Articles: 30, no legacy handle. Blogs: `/blogs/news`. No product sitemap. **Collections: the 14 legacy ones** (the four jewelry ones are left out, as wanted). Plus Shopify's own `sitemap_agentic_discovery.xml` (`/agents.md`) |
| The 23 new redirects | **23 of 23:** one 301 to the listed target, which returns 200 with no `noindex` |
| The 21 deleted paths | **21 of 21** return 404 directly, with no redirect |
| The D-39 paths | `/products/brockton-mk2`, `/products/brockton-mk2-special-edition`, `/products/the-bellwoods-one-hitter`: 404, no redirect. `/products/the-brockton-signet`, `/products/the-bellwoods-pendant`: 404 (Draft), so holding the 7 rows back is right |
| Four content pages | 200, no robots tag, canonical to itself, own title and description, no bracketed placeholder, no pipe or cannabis word |
| Four jewelry collections | 200, `noindex,nofollow`, 0 pieces |
| Header and footer links | 18 distinct internal links (4 jewelry collections, 4 content pages, Journal, Contact, the CCPA page, 5 policies, `/`, `/cart`): all 200. `/account` goes to `shopify.com`, which the agent's network can't open: not tested |
| `<head>` | One `og:title`, one `twitter:title` and one meta description per page; JSON-LD from the theme (Organization, plus WebSite or Article); no `aggregateRating`; the string "yoast" appears on no page |
| Console | 6 pages loaded in full (`/`, the Journal, Our Story, `/collections`, a search, an article): no page error, no theme console error, no response of 400 or more. The only errors are requests this network can't reach: `googletagmanager.com` (GTM-KX2JQ95R, still loaded: E-18), `shopifysvc.com` and `shop.app` |

### 7.3 · Records

- `python3 .github/scripts/check_docs.py` passes.
- This record, the `launch-log.md` section and the backup files agree with the store, with these exceptions:
  - `articles-to-hide-state.json`, `collections-publications-before.json` and `pages-seo-hidden-before.json` say `readAtUtc` 16:40:00, but the files were written at 16:37:00 (before the first change at 16:38:32), as the README says. The time in the files is wrong; the content is right.
  - "No product was touched" holds for the clean-up, but the four D-74 products and the unpublished theme `197090640194` were changed at 16:50 and 16:53 UTC by the D-74 build. Neither is logged here.
  - `owner-inputs.md` E-20 still asks for 12 redirects to `/` to be deleted; the store has none. AGENTS.md "Current status" still names Craft as the live theme.
- "Drop Yoast" was part of the owner's words and isn't done (§4.2).

### 7.4 · Still contradicting the brand on the live site

1. The 14 legacy collections: public, indexable, in the sitemap, on `/collections` and in predictive search (§4.1, owner).
2. The homepage meta description and `og:description`: "smoking pipes" (E-11, owner, Preferences).
3. `/policies/contact-information` gives the Toronto address (2967 Dundas Street West); the homepage consent line gives Hamilton (owner).
4. The privacy policy is the 2019 text; the GTM container still loads (E-18, owner).
5. US and International markets still active (owner).
6. `/pages/ccpa-opt-out` is linked in the footer and listed in the sitemap (deferred, D-73).
7. Minor: the `journal` article `brass-jewelry` has the word "smoke" once, so a search for "smoke" or "smoking" finds it (E-07 rewrite).
8. Not on the storefront, in Admin only: the old menus `main-menu`, `footer` and `sitemap` still link pipes and legacy collections. The live theme doesn't use them.
