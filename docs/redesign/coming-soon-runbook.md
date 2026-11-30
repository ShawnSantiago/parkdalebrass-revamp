# Coming-soon launch runbook

**For:** the AI agent (or developer) running the coming-soon launch session **with the owner present**, and the week after.
**Goal:** switch parkdalebrass.com from the Craft pipe store to the Archive theme in its **prelaunch configuration** (D-70): labelled concept renders, the launch-list signup, nothing for sale. Everything is backed up, every step is verified, and there is a tested way back.
**Not this document:** the later transactional launch, with real products, photography and checkout. That is [`phase-5-brief.md`](phase-5-brief.md), which stays as it is. §2 lists what this launch leaves for it.

**Status, 2026-11-30 (launch day; D-73).** The owner gave the go-ahead ("Lets publish now") and the remaining §9 answers. What differs from the text below, for this launch only:

- **Gates 2 and 4, Step 3:** the owner chose "Launch first, clean up after" for the Admin clean-up (E-18). The Shipping, Refund and Terms policies are pasted (no bracket left; phone 647-360-9034; effective November 30, 2026). **The new privacy policy is held** and the 2019 privacy policy stays live until the clean-up is done and verified. The consent line's link opens the 2019 text meanwhile.
- **Step 5 row 5:** the "Do not sell or share" link and `/pages/ccpa-opt-out` stay as they are until the GTM pixel and Triple Whale are gone. `footer-help` keeps four items, and the Step 5 and Step 9 checks for three links and a 404 don't apply yet.
- **Step 9:** requests to `klaviyo`, `googletagmanager`, `config-security.com` and `judge.me` are expected until the clean-up; the cookie-banner check waits too.
- **Gate 3, §7:** the policies say "based in Ontario", not "based in Hamilton, Ontario"; the contact blocks keep the Cheever St address. Step 3's check for "76 Cheever St, Hamilton" still holds on the three pasted policies.
- **Step 6, §9 items 5 and 7:** yes to removing `seo.hidden` from all four content pages, the Size Guide included.
- **§9 item 6 and "Toronto-rooted":** not answered; the defaults stand (payment icons on, "Toronto-rooted" kept).
- **Shipping policy:** the carrier sentence reads "We ship every order by Canada Post, with tracking."; the service and the method of transport are owed before selling starts ([`policies/README.md`](policies/README.md)).

The log is `launch-log.md`.

**Hard rules for the session**

- Nothing in §3 runs without the owner present and the §1 gates passed. If the owner leaves, stop at the next safe point (§5).
- The owner publishes the theme, by clicking Publish in Admin. The agent never publishes: not with `shopify theme publish` (AGENTS.md forbids it), and not with the Shopify connector's theme-publish tool (A-05). The agent never pushes to the live theme, and never calls the `appUninstall` mutation (it uninstalls the connector itself).
- Nothing is deleted except: the 17 legacy redirects (OD-3, approved in D-69); the 4 old Brockton redirects and the `footer-help` menu item "Do not sell or share my personal information" (both approved by the owner on 2026-11-29, D-72); and, only with the owner's yes to §9 item 7, the `seo.hidden` metafield values on the content pages. The owner is told **before** each deletion starts, by name (D-28). Without the `seo.hidden` yes, that deletion doesn't run.
- No product, price, review or purchase path appears anywhere. No render is ever product media (D-70).
- Billing and staff accounts are the owner's (D-28). The store plan stays on *Pause and Build*.
- Record every step in `docs/redesign/launch-log.md` under a heading "Coming-soon launch YYYY-MM-DD": time, who, result, evidence, and the ID of every record created or changed. The rollback table (§4) works from that log.

## 0 · State checked on 2026-11-29

Read from the Admin API (Shopify connector, read-only) and the live site on 2026-11-29. **Re-read each one at the start of the session**; if a number differs, stop and find out why before going on.

| What | Value on 2026-11-29 |
| --- | --- |
| Store plan | "Paused" (*Pause and Build*); the Admin API reports checkout as not supported. The storefront is public: `/` returns 200 and `/password` redirects to `/` |
| Live theme | `Craft 14.0.0 \| 24 - 05 - 13`, ID `168071168322` |
| New theme | `Parkdale Brass · Archive · Phase 2 7a09819`, ID `196453663042`, unpublished |
| Themes in the library | 18 (Shopify allows 20, so one backup copy of Craft fits) |
| Active products | 12, all legacy: 3 pipes, 2 pipe accessories, 7 merch. Each is on 5 to 7 publications. They match the 12 product rows of [`changes/E-08-unpublish.csv`](changes/E-08-unpublish.csv) |
| Jewelry products | `the-brockton-signet` and `the-bellwoods-pendant`, both Draft, on no channel |
| Legacy collections | 14 published, on 4 publications each (the 14 collection rows of E-08) |
| Jewelry collections | `jewelry`, `bracelets`, `necklaces`, `rings`: Online Store only, `seo.hidden` = 1, empty on the storefront |
| Content pages | `our-story`, `why-brass`, `jewelry-care`, `size-guide`: published, `templateSuffix` = handle, `seo.hidden` = 1, reviewed prelaunch bodies (E-19). `contact-us` (suffix `contact`) and `ccpa-opt-out` are published and indexable |
| Articles | 133 in the `news` blog: 108 published, 25 hidden. Of the 108: 30 tagged `journal`, 76 legacy, `the-parkdale-brass-story` and `the-bright-history-of-brass` |
| Redirects | 21: 4 Brockton redirects pointing at the pipe products, 16 to `/`, and `/blogs/news/blog-post` → `/blogs/news/fathers-day-24` |
| Menus | `jewelry-main-menu`, `shop-categories`, `footer-shop`, `footer-learn`, `footer-help` exist and are what the new theme's header and footer are set to. `main-menu` and `footer` (Craft) are unchanged |
| Policies | All four still hold the 2019 text. The privacy and refund policies name a person and a Toronto address the business no longer uses |
| Homepage SEO | Title "Parkdale Brass"; the meta description is still the smoking-pipes text |
| Money format | `<span class=money>${{amount}}</span>` for both formats (no "CAD", E-14) |
| Customer accounts | New customer accounts; sign-in links shown |
| `templates/index.json` in the repo | Prelaunch: `pb-featured` in concepts mode with `badge_label` "Concept" (the badge on each concept card); every image slot, the four concept cards included, carries the separate `image_label` chip "Concept render"; the consent line is filled (D-70) and its privacy link is the relative `href="/policies/privacy-policy"`; the announcement links to `#signup` |

What the new theme does in this configuration, checked in the code:

- **Category tiles are hidden.** `pb-category-tiles` renders a tile only when its collection has a product published to the Online Store, so the homepage shows no "Shop by category" row.
- **Empty collections** show "Nothing here yet. This collection has no pieces right now." with a "Back to home" link.
- **Empty bag and 404** buttons go to the homepage while `jewelry` has no products.
- **Footer:** the Country/region select is on, payment icons are on, policy links are on.

## 1 · Go / no-go

Every row is "Pass", or "Deferred by the owner" with the owner's words in `launch-log.md`. A row marked **Hard** can't be deferred.

| # | Gate | Required | Hard? |
| --- | --- | --- | --- |
| 1 | **Owner present** | Owner in the session for all of §3, about 2 hours free, with Admin open | Hard |
| 2 | **Facts in the policies** | Every bracket in [`policies/README.md`](policies/README.md) "Still needed from the owner" is filled, the same in each Markdown file and its `html/` copy: business phone (D-07), launch date (D-08), Canada Post service and transport, pre-launch records retention, the "any other app" rows (D-09). `grep -n "\[" docs/redesign/policies/html/*.html` finds no placeholder | Hard for any policy that is pasted. The privacy policy must be pasted (the consent line links to it); it needs no phone. See §9 item 1 if the phone is still missing |
| 3 | **Confirmations (D-09)** | The owner confirms: "Parkdale Brass" is the registered business name of Parkdale Brass Inc.; "based in Hamilton, Ontario" is the wording; `[launch date]` means the coming-soon day; 76 Cheever St can receive returned parcels | Hard for pasting the Terms and Privacy policy |
| 4 | **Admin clean-up (E-18)** | The ten steps in [`changes/phase-3-cleanup-owner-steps.md`](changes/phase-3-cleanup-owner-steps.md) done and verified by the agent, or each open one deferred by name. The privacy policy is only true once the GTM pixel, Triple Whale, Klaviyo and Judge.me (reviews exported first, D-70) are gone and the cookie banner is on for Canada | Steps 3 and 6 (checkout box, cookie banner) and steps 7 to 10 (removals) are needed for the privacy policy to be true. Deferring one means changing the policy's wording first, which the owner approves |
| 5 | **Theme matches the repo** | The launch commit is on the session branch, `shopify theme check` passes, and theme `196453663042` holds exactly that commit (pull it to a scratch folder outside the repo and diff, or compare checksums). Rename it "Parkdale Brass · Archive · coming soon `<sha>`" | Hard |
| 6 | **QA on the preview (F-01, coming-soon scope)** | On the preview at 390 and 1440, logged out: (a) every render shows its "Concept render" image chip: the hero, the four concept cards (each also shows the "Concept" badge), the material image, the editorial banner and the story image on the homepage; the story image on Our Story; both images on Why Brass?; (b) every render's alt text starts "Concept render:" or "Stand-in render:" and states no product fact; (c) no "Placeholder ·" note and no `[bracket]` on any page; (d) the consent line reads exactly as [`policies/newsletter-consent.md`](policies/newsletter-consent.md), and its "Privacy policy" link is the theme's relative `href="/policies/privacy-policy"`, which opens the privacy policy on the domain being viewed; (e) no price, no "Add to bag", no Product JSON-LD anywhere; (f) header, drawer and footer links all return 200; (g) empty collection, empty bag, 404, search, contact form and the four content pages render; (h) keyboard and screen-reader pass on the signup form. Results in [`qa-results.md`](qa-results.md); the owner signs F-01 for this scope | Hard |
| 7 | **Owner decisions** | Decided on 2026-11-29 (D-72), and now part of §3: Shop stays in the header and footer; the old Brockton and Bellwoods pipe URLs return 404 and the 4 old Brockton redirects are deleted; `the-bright-history-of-brass` is hidden; the "Do not sell or share" link is removed and `/pages/ccpa-opt-out` unpublished; the US and International markets are deactivated. Still to be answered and recorded, in §9: the three policies if the phone is missing, the remaining policy facts, the confirmations, the Admin clean-up, the Size Guide chart, payment icons, removing `seo.hidden` from the content pages, the launch date | Hard for §9 items 1 to 4 and 8 (they are gates 2 to 4). Item 7 includes a deletion: with no yes, it doesn't run and the pages stay noindexed. Items 5 and 6 have a safe default |
| 8 | **Runbook read (F-02)** | The owner has read this file and the rollback table | Hard |
| 9 | **Change freeze** | No other Admin or app change during the session; no email scheduled; legacy subscribers are not emailed (D-04) | Hard |
| 10 | **Access** | The Shopify connector answers `get-shop-info` for Parkdale Brass; the CLI lists themes (AGENTS.md); the owner is signed in to Admin | Hard |
| 11 | **Law re-check** | The two launch-day checks in `policies/README.md` (Consumer Protection Act, 2023 not proclaimed; PIPEDA Part 1 still the law) | Pass or the affected points redone |

**Not gates for this launch** (they stay gates for the transactional launch): the selling plan (F-05), product facts (C-01 to C-08), photography (C-09, C-10; overridden for this launch by D-70), Search & Discovery filters (E-06), the article rewrites (E-07), channels and feeds (E-12), the money format (E-14), the Quebec shipping zone.

**The 12 temporary theme assets** `assets/pb-standin-*.jpg` on theme `196453663042`: leave them. No template, section or snippet references them (the templates use the copies in Shopify Files), the repo doesn't contain them, and they are the same renders that go live labelled under D-70. They add nothing a visitor can reach from a page. They must still be deleted, with the 12 Files, before the transactional launch (`phase-5-brief.md` §1, `changes/E-16.md` §4). Note it in the log.

If a Hard gate fails: **no-go**. Record why in `owner-inputs.md` and reschedule.

**F-04 wording for this launch.** The owner writes this in the session, and the agent copies it into `owner-inputs.md` F-04 and `launch-log.md`:

> F-04, coming-soon publish. I authorize publishing theme 196453663042 as the live theme of parkdalebrass.com today, [date], in its prelaunch configuration: the launch-list signup, 3D renders each labelled "Concept render" (D-70), nothing for sale. I have read `coming-soon-runbook.md` and its rollback table. Deferred with my agreement: [list, or "nothing"]. This does not authorize the transactional launch, which needs its own sign-off.

## 2 · What changes at this launch, and what waits

| Area | Coming-soon launch (this runbook) | Later transactional launch (`phase-5-brief.md`) |
| --- | --- | --- |
| Theme | Publish `196453663042` with `templates/index.json` as it is | Switch the homepage to `index.live.json`; delete every render |
| Legacy products | All 12 retired: 3 pipes archived, 9 off every channel (E-08). Their URLs, the Brockton and Bellwoods pipe pages included, return 404 (D-72). The new theme has no template for them and would show them on the jewelry product page (G-22) | The 3 pipe URLs get their D-39 301s (see "E-09 redirects") |
| Legacy collections | All 14 unpublished (E-08) | Nothing left to do |
| Legacy articles | 78 hidden, never deleted: the 76 cannabis and pipe articles and `the-parkdale-brass-story` (77), plus `the-bright-history-of-brass` until it is rewritten (D-72) | `the-bright-history-of-brass` stays hidden until its rewrite (B-05, G-18) |
| Homepage redirects | The 17 deleted (OD-3) | Nothing left to do |
| Old Brockton redirects | The 4 existing ones deleted (D-72; the owner approved the deletion), each path and target logged for re-creation. The 4 paths return a plain 404 | Re-created by the D-39 rows, pointing at the signet |
| E-09 redirects | **23 of 45:** the 19 dead-handle rows (with `/blogs`), then the 4 Our Story rows once that page is indexable | **22 wait:** all 7 D-39 rows go live together, only once both jewelry products are published (OD-1, D-72); the 10 consolidation rows until the E-07 rewrite; the 5 cleaning rows until the cleaning-guide rewrite |
| Jewelry products | Stay Draft | Published (E-05) |
| Jewelry collections | Stay published, empty and noindexed | `seo.hidden` removed once they hold products |
| Content pages | `seo.hidden` removed so they can be indexed | Bodies updated with verified facts |
| Homepage SEO | Prelaunch title and description (E-11); no social image | Live title, description and a photo-based social image |
| Policies | All four pasted with the coming-soon sentence (E-10) | The sentence removed, "Effective" dates updated |
| Header and footer menus | Shop stays in the header and the footer; its four collections show "Nothing here yet." and stay noindexed. No new menu (D-72). `footer-help` loses the "Do not sell or share my personal information" item (D-72) | The collections fill as jewelry products are published |
| `/pages/ccpa-opt-out` | Unpublished after a backup, never deleted (D-72) | No change planned |
| Markets and shipping | The US and International markets deactivated after a backup of the market settings, so Canada is the only market (D-72). Nothing else: the shipping zones, Quebec, the rates and the money format stay as they are | Quebec out of the shipping zone before selling starts (D-57), rates, P.O. boxes, the money format, order emails |
| Checkout | Stays off (*Pause and Build*) | Paid plan (F-05), Shopify Payments, test order |
| Search filters, channels | Untouched | E-06, E-12 |

## 3 · Runbook

### Step 1 · Back up (F-03)

| | |
| --- | --- |
| Who | Owner in Admin for the exports and the theme copy; agent by API for the JSON state |
| Action | Into `docs/redesign/backup/coming-soon-YYYY-MM-DD/`: |
| | 1. **Theme:** the owner duplicates Craft (Online Store → Themes → `Craft 14.0.0 \| 24 - 05 - 13` → Duplicate) and names it `Backup pre-coming-soon YYYY-MM-DD`. Log its ID. |
| | 2. **Products CSV:** the owner exports all products (Products → Export → All products, CSV for Excel or plain). The agent also saves a JSON read of the 12 active products: status, `templateSuffix`, and **every publication each one is on**. |
| | 3. **Redirects:** the owner exports the redirects CSV (Online Store → Navigation → URL redirects → Export). The agent saves the 21 with their IDs, paths and targets. This file is what re-creates the 17 legacy and the 4 Brockton redirects in a rollback. |
| | 4. **Menus:** the agent saves all menus as JSON (items, types, resource IDs), as in `backup/2026-11-27/content/menus.json`. For `footer-help`, check the file holds all four items with their IDs and order: it is what re-adds the "Do not sell or share my personal information" item. |
| | 5. **Policies:** the agent saves the four current bodies. They contain a personal name and address: redact them as in `backup/2026-11-27/config/policies/` before committing, and the owner keeps the unredacted copy. |
| | 6. **Articles:** for each of the 78 E-08 article rows (the 77 legacy rows and `the-bright-history-of-brass`, D-72): body HTML, title, SEO title and description, handle, tags, `isPublished`, `publishedAt`. |
| | 7. **Pages and collections:** `isPublished`, `templateSuffix`, SEO fields and the `seo.hidden` metafield (ID and value) for the 4 content pages, `contact-us` and `ccpa-opt-out` (for `ccpa-opt-out` also the body HTML and title, because Step 5 unpublishes it); publications and `seo.hidden` for all 18 collections. |
| | 8. **Preferences and markets:** the owner screenshots Online Store → Preferences (title, description, social image) and Settings → Markets. The agent saves the markets read: each market's ID, name, status and regions. Step 8 doesn't deactivate a market until both the screenshot and this file exist. |
| Verify | Every file opens and has the expected count: 12 products, 21 redirects, 78 articles, 18 collections, 6 pages, 4 policies, 3 markets, 4 items in `footer-help`. The backup theme is in the theme list with role unpublished. The owner signs **F-03** |
| Rollback | Nothing to roll back. Exports that hold customer data stay outside the repo |

**Checkpoint A.** Nothing customer-facing has changed. Safe to stop.

### Step 2 · Final check of the unpublished theme

| | |
| --- | --- |
| Who | Agent (CLI and browser); owner looks at the preview |
| Action | 1. Re-run gate 5: the theme holds the launch commit. 2. Apply the owner's §9 choice that is a theme setting (payment icons, item 6), if it changes anything, on the unpublished theme only, merged key by key, committed, and logged in `CHANGELOG.md`. The header menu and the footer's Shop column don't change: Shop stays (D-72). 3. Open the preview with the owner: homepage, Our Story, Why Brass?, the signup panel |
| Verify | `templates/index.json`: `pb_featured.mode` = `concepts`, `badge_label` = "Concept", every image setting (the four concept blocks included) has `image_label` "Concept render", and the newsletter section's `consent` setting equals the HTML in `policies/newsletter-consent.md` character for character, with the privacy link as the relative `href="/policies/privacy-policy"`. An absolute `https://parkdalebrass.com/policies/privacy-policy` there is a mismatch to fix in the docs or the theme before going on, not to wave through. `sections/header-group.json` still names `jewelry-main-menu`, and `footer-group.json` still names `footer-shop`, `footer-learn` and `footer-help` (D-72: Shop stays in both). No `pb-standin` image appears in `templates/product.json` or any product |
| Rollback | Restore the setting from git and push that one file to the unpublished theme (`--only <file> --nodelete`) |

**Checkpoint B.** Still invisible to customers. Safe to stop.

### Step 3 · Policies (E-10)

Done before publishing, because the signup's consent line links to the privacy policy from the first minute. For a few minutes the Craft store shows the new policies; they say the jewelry isn't on sale yet and that earlier orders keep their terms, so nothing in them is false there.

| | |
| --- | --- |
| Who | Owner in Admin (Settings → Policies), pasting into each editor's HTML view. The agent may do it by API instead if the connector has the policy scope; look the mutation up first |
| Action | Paste `policies/html/privacy-policy.html`, `refund-policy.html`, `shipping-policy.html` and `terms-of-service.html` into the matching policy. Privacy goes in as manual text, not Shopify's automated policy. Paste only a file with no bracket left (gate 2) |
| Verify | The agent reads the four bodies back and compares them with the files (whitespace aside). `/policies/privacy-policy`, `/policies/refund-policy`, `/policies/shipping-policy` and `/policies/terms-of-service` return 200 and show "Parkdale Brass Inc." and "76 Cheever St, Hamilton". No page shows the old address in the 2019 policies, a personal name or a `[` |
| Rollback | Paste the Step 1 text back (about 5 minutes) |

### Step 4 · Publish (F-04)

| | |
| --- | --- |
| Who | **Owner**, in Admin |
| Action | 1. The owner writes the F-04 wording (§1). 2. The owner clicks Online Store → Themes → the Archive theme → **Publish**. The agent doesn't publish by any route: AGENTS.md forbids `shopify theme publish`, and the connector's publish tool is never used (A-05). If the owner can't click Publish, the launch waits |
| Verify | The theme list shows `196453663042` with role main and `168071168322` unpublished. In a private window on a phone and a desktop, `/` shows the Archive homepage with the labels and the signup. The four content pages open on their own templates (`templateSuffix` still equals the handle; D-42) |
| Rollback | The owner publishes `Craft 14.0.0 \| 24 - 05 - 13` (`168071168322`) again; it's still in the library, unchanged. The Step 1 duplicate is the spare. About 1 minute |

**Checkpoint C.** The new theme is live, and the 12 legacy products, 14 collections and 78 articles are still published. No link on the new site reaches them, but their URLs work, and the pipes would show on the jewelry product page. **Go straight to Step 5.** From here, rollback is the table in §4.

After this step theme `196453663042` is the live theme. **No one pushes to it again.** Later theme work goes to a new unpublished theme (`theme push --unpublished`), and AGENTS.md needs the new live theme ID (Step 11).

### Step 5 · Retire the legacy catalogue, articles and the CCPA page (E-08)

| | |
| --- | --- |
| Who | Agent by API (D-28; approved in D-69 and D-72), with the owner watching. Look each mutation up with the schema tool before using it |
| Action | From [`changes/E-08-unpublish.csv`](changes/E-08-unpublish.csv), in this order, logging each ID: |
| | 1. **3 pipe products** (`brockton-mk2`, `brockton-mk2-special-edition`, `the-bellwoods-one-hitter`): status **Archived**. Never deleted. `the-bellwoods-one-hitter` has 125 in stock; archiving takes it off sale. All three URLs return 404 from here until the D-39 redirects go live (D-72: 404 now, redirect later). |
| | 2. **9 products** (7 merch, `brass-pipe-screens`, the pipe cleaners): unpublished from **every publication listed in the Step 1 read**, not only the Online Store. Status stays Active. |
| | 3. **14 collections:** unpublished from every publication they're on. |
| | 4. **78 articles:** the 77 legacy rows (72 OD-9, 4 OD-8, `the-parkdale-brass-story`) and `the-bright-history-of-brass` (D-72: hidden until it is rewritten; no redirect). Hidden (`isPublished` false), never deleted. |
| | 5. **The "Do not sell or share my personal information" link and `/pages/ccpa-opt-out` (D-72).** Run this row only once the GTM pixel and Triple Whale are gone (gate 4, clean-up steps 7 and 8). If either removal was deferred, leave the link and the page as they are, log the row as open and do it when they are gone. First tell the owner the menu item is about to be deleted (the owner approved it in D-72). Then remove that one item from `footer-help`, logging its ID, title, type, resource ID and position (`changes/E-04.md` recorded it as `MenuItem/833639645506`, fourth and last; re-read it). If the mutation takes the menu's whole item list, send the other three items unchanged with their IDs. Then unpublish the page `ccpa-opt-out` (`isPublished` false). Never deleted. Craft's `footer` menu, which has its own link to the page, isn't touched. |
| Verify | Admin: 0 products have an Online Store URL; the 14 collections have 0 publications; 30 articles are published, all tagged `journal`; `footer-help` has 3 items (Shipping & Returns, Contact, Support for previous orders); the page `ccpa-opt-out` is hidden; `main-menu` and `footer` are unchanged against the Step 1 file. Storefront, logged out, paced: `/products/brockton-mk2`, `/products/brockton-mk2-special-edition`, `/products/the-bellwoods-one-hitter`, `/products/parkdale-brass-mug`, `/collections/metal-smoking-pipes`, `/collections/apparel`, `/collections/shop`, `/blogs/news/how-to-clean-a-metal-smoking-pipe`, `/blogs/news/the-parkdale-brass-story`, `/blogs/news/the-bright-history-of-brass` and `/pages/ccpa-opt-out` return 404 on the Archive 404 page. `/collections/all` shows "Nothing here yet". The footer's Help column shows three links and no "Do not sell or share" link. Site search for "pipe" and "brockton" returns no product and no legacy article. `/blogs/news/tagged/journal` still lists 30 |
| Rollback | From the Step 1 files: pipes back to Active and re-published to their recorded publications (check the status and publications afterwards; un-archiving may not restore them by itself); the 9 products and 14 collections re-published per publication; the 78 articles set visible again with their saved `publishedAt`; the page `ccpa-opt-out` published again and the menu item re-added to `footer-help` in fourth position (§4 rows 10 and 11). About 25 minutes by script |

Don't stop between Step 4 and the end of Step 5 (§5).

### Step 6 · Pages and homepage SEO (E-11)

| | |
| --- | --- |
| Who | Agent by API for the pages; owner in Admin for Preferences |
| Action | 1. Re-read the four page bodies: no bracket, nothing described as on sale, the Hamilton and Toronto wording as decided (§7). 2. Remove `seo.hidden` from `our-story`, `why-brass` and `jewelry-care`, and from `size-guide` unless §9 item 5 holds it back. Removing means deleting the metafield value, so it is a deletion: it runs only with the owner's yes to §9 item 7, and the agent tells the owner **before** it starts, naming the pages (D-28). The Step 1 backup has each ID and value. Without the yes, skip this and the pages stay noindexed. 3. **Leave `seo.hidden` on the four jewelry collections.** 4. The owner sets Online Store → Preferences: title "Parkdale Brass · Brass Jewelry, Coming Soon"; description "Parkdale Brass is a Toronto-rooted brand inspired by brass and industrial design. Our first jewelry collection is in development. Join the launch list." (`04` §5). **No social sharing image:** a share card can't carry the "Concept render" label, and no legacy pipe image is ever used |
| Verify | Each page's HTML has no `noindex` robots tag and a canonical to itself; the four collections still have `noindex`. The homepage `<title>` and meta description read as above; no `og:image` points at a render or a pipe photo. Admin shows `templateSuffix` unchanged on the four pages |
| Rollback | Set `seo.hidden` = 1 again on each page (`number_integer`); the owner restores the Preferences text from the Step 1 screenshot |

### Step 7 · Redirects (OD-3, then E-09 in part)

| | |
| --- | --- |
| Who | Agent by API, owner watching. Both sets of deletions are approved: the 17 in D-69, the 4 Brockton redirects in D-72. Tell the owner again before starting each set, naming the paths |
| Action | 1. **Delete the 17 legacy redirects** listed as `delete-redirect` rows with basis OD-3 in E-08 (16 to `/`, and `/blogs/news/blog-post`). Log each ID, path and target in `launch-log.md` and in `owner-inputs.md` E. |
| | 2. **Delete the 4 existing Brockton redirects** (D-72; the other 4 `delete-redirect` rows in E-08): `/products/the-brockton` → `/products/brockton-mk2`, `/products/brockton` → `/products/brockton-mk2`, `/collections/shop/products/the-brockton` → `/collections/shop/products/brockton-mk2`, and `/products/copy-of-the-brockton-mk2-special-edition` → `/products/brockton-mk2-special-edition`. Confirm each path and target against the Step 1 file before deleting; if one differs from this list, the Step 1 file is right, and note the difference. Log each ID, path and target in `launch-log.md` and in `owner-inputs.md` E, so they can be re-created. Do this in the same session as Step 5: with the pipes archived, each of the 4 is a 301 to a 404 until it is deleted. Their sources are 4 of the 7 D-39 rows in E-09, so they come back pointing at `/products/the-brockton-signet` when those rows are created. |
| | 3. **Create 23 redirects** from [`changes/E-09-redirects.csv`](changes/E-09-redirects.csv): the 19 dead-handle rows (17 dead or misspelt `/blogs/...` paths including `/blogs` → `/blogs/news/tagged/journal`, plus `/blogs/jewelry-stories/does-brass-jewelry-tarnish` and `/blogs/news/the-straight-answer-will-brass-jewelry-tarnish`), and the 4 Our Story rows (`/about`, `/about-us`, `/our-story`, `/blogs/news/the-parkdale-brass-story` → `/pages/our-story`). Save the 23 rows as `backup/coming-soon-YYYY-MM-DD/E-09-coming-soon.csv` and log each new redirect's ID. |
| | 4. **Leave out 22 rows:** the 7 D-39 rows, whose target is `/products/the-brockton-signet` or `/products/the-bellwoods-pendant` (all 7 go live together, only once both jewelry products are published: OD-1, D-72), and the 15 whose source is a published jewelry article (the 10 E-07 consolidations and the 5 cleaning merges; listed in [`search-traffic.md`](search-traffic.md) §6). Don't import the whole file: a dormant row would start redirecting the moment its article is hidden, before its content is merged. |
| Verify | The redirect count is 23 (21 − 17 − 4 + 23). None of the 23 targets is itself a redirect source or a hidden page: the targets are 8 articles plus `/blogs/news/tagged/journal` and `/pages/our-story`, and the 8 articles were all published on 2026-11-29. The 4 old Brockton paths each return 404 directly, with no redirect. No redirect on the store ends on a 404. Test, paced: `/about`, `/blogs`, `/blogs/news/does-brass-green`, `/blogs/news/the-parkdale-brass-story` and `/blogs/news/what-is-jewely-metal` each return 301 to the listed target, which returns 200. `/pages/sitemap`, `/pages/stocklist` and `/blogs/news/blog-post` return 404 |
| Rollback | Delete the 23 by the logged IDs; re-create the 17 and the 4 Brockton redirects from the Step 1 file with their original paths and targets (§4 row 5). About 10 minutes |

### Step 8 · Markets, accounts, cookie banner

| | |
| --- | --- |
| Who | Owner in Admin; agent verifies |
| Action | 1. **Markets (D-72):** first check that the Step 1 backup of the market settings exists (the owner's screenshot of Settings → Markets and the agent's saved read). Then deactivate the United States and International markets (deactivate, not delete), so Canada is the only active market (D-44) and the footer's Country/region select has nothing else to offer. **Quebec is not part of this step.** "No Quebec" (D-57) is a shipping-zone change (remove QC from the Domestic zone), and it stays with the transactional launch (`phase-5-brief.md`), before selling starts: checkout is off, so nothing can be ordered from Quebec or anywhere else meanwhile, and the shipping policy pasted in Step 3 already says the store doesn't ship there. The shipping zones, the rates and the money format also stay as they are. 2. **Customer accounts:** nothing to change (new customer accounts, E-13). 3. **Cookie banner and checkout box:** already set in the clean-up (gate 4); nothing to change |
| Verify | Settings → Markets shows Canada active and the United States and International inactive, none deleted; the agent's read agrees. The footer shows no country list beyond Canada, or no select at all (Dawn prints it only when more than one country is available). The header account icon opens Shopify's sign-in page. The owner, from Canada in a private window, sees the cookie banner; the agent's browser is seen as a US visitor and can't check it |
| Rollback | Reactivate the two markets in Settings → Markets and compare with the Step 1 screenshot and read |

### Step 9 · Smoke test (within 15 minutes of Step 7)

On a phone and a desktop, logged out, in a private window. Pace automated requests.

- [ ] `/` loads with no console error; every render shows "Concept render"; no price, no "Add to bag", no product link, no "Shop by category" tiles.
- [ ] The announcement and both launch-list buttons scroll to the signup.
- [ ] **Signup:** the owner subscribes with an address they own. The success message shows. In Admin the customer exists with email marketing state "Subscribed", the opt-in level and the consent date. Nothing was ticked in advance, and the consent line with its privacy link is visible under the field. Keep the address subscribed as the test record; don't delete it.
- [ ] An invalid address shows the error and creates no customer.
- [ ] Header, drawer and footer: every link returns 200 and lands where it says, Shop is in the header and in the footer (D-72), and the Help column has three links, with no "Do not sell or share" link.
- [ ] The four content pages each load on their own template; the Contact page sends a test message to the store inbox; `/pages/contact-us#previous-orders` lands on the note.
- [ ] Each collection linked from Shop (`/collections/jewelry`, `/collections/bracelets`, `/collections/necklaces`, `/collections/rings`) shows the empty state "Nothing here yet.", not an error, and its HTML still has `noindex`.
- [ ] **No purchase path:** `/cart` shows "Your bag is empty" with a button to the homepage; the bag icon opens the same empty drawer; no page has a form that adds to the cart. In a browser that still holds an old cart cookie, note what `/cart` and `/checkout` show and log it.
- [ ] 404s as intended: three retired product URLs, two retired collections, three retired articles, `/blogs/news/the-bright-history-of-brass`, `/pages/ccpa-opt-out`, three deleted homepage redirects. Each shows the Archive 404 page with a link home.
- [ ] Five new redirects work (Step 7).
- [ ] The 4 old Brockton paths (`/products/the-brockton`, `/products/brockton`, `/collections/shop/products/the-brockton`, `/products/copy-of-the-brockton-mk2-special-edition`) each return a plain 404, with no redirect (D-72). No path on the store redirects to a 404.
- [ ] `/sitemap.xml` loads. It lists the homepage, the content pages whose `seo.hidden` was removed, `contact-us`, the blog and the published articles. It lists **no** product, no legacy collection, none of the four jewelry collections, no hidden article and not `ccpa-opt-out`. (Shopify can take a few minutes to refresh it.)
- [ ] `/robots.txt` loads and doesn't disallow `/`, `/pages/` or `/blogs/`.
- [ ] The homepage has one H1, an Organization JSON-LD block and **no** Product JSON-LD.
- [ ] Customer sign-in opens; the owner signs in and sees past orders (D-06).
- [ ] Third-party requests: none to `klaviyo`, `googletagmanager`, `config-security.com`, `judge.me` or `clarity.ms` (Clarity lived in Craft's code and goes with it).
- [ ] The cookie banner shows for a Canadian visitor (owner).
- [ ] The footer offers no country other than Canada (Step 8).

**Rollback triggers:** a blank or broken homepage, a visible price or working purchase path, a render without its label, a bracket or placeholder note on a public page, the signup failing or recording no consent, or the owner calls it. Fix within 15 minutes or roll back (§4).

### Step 10 · Search Console

| | |
| --- | --- |
| Who | Owner (Search Console access); agent guides |
| Action | 1. Submit `/sitemap.xml` again (Sitemaps → enter `sitemap.xml` → Submit). 2. URL Inspection → Request indexing for `/`, `/pages/our-story` and `/pages/why-brass`. 3. Don't use the Removals tool: the retired URLs return 404 and drop out by themselves. 4. Don't use Change of Address: the domain hasn't moved. 5. Note today's date as the comparison point for §8 |
| Verify | The sitemap status reads "Success" within a day or two; the three URLs show "Indexing requested" |
| Rollback | None needed |

### Step 11 · Close

- Owner and agent confirm the launch in `launch-log.md`.
- `owner-inputs.md`: F-01 to F-04 marked for the coming-soon scope with the date; E-08 "Done"; E-09 "23 of 45 done, 22 waiting"; E-10 and E-11 "Done (coming-soon text)"; each deleted redirect (17 and 4), the deleted menu item and each deleted `seo.hidden` value logged in E; the two deactivated markets, the hidden article and the unpublished page logged in E; D-08 filled with the launch date. Note under E-09 that the 4 Brockton sources come back with the D-39 rows.
- `decisions.md`: the four launch-day choices of 2026-11-29 are already D-72. Any §9 answer given after that gets one entry with the next free ID.
- AGENTS.md "Current status" and the CLI section updated: the live theme is now `196453663042`; Craft `168071168322` is the rollback theme.
- No marketing email to legacy subscribers (D-04). New signups aren't emailed either until the Shopify Email template carries the name, the mailing address, a contact method and an unsubscribe link (`policies/README.md`, store change 10).

## 4 · Rollback

Run **every row that applies**, top to bottom. A theme rollback alone leaves Craft linking to products and collections that are gone.

| Order | What | How | Time |
| --- | --- | --- | --- |
| 1 | Theme | The owner publishes `Craft 14.0.0 \| 24 - 05 - 13` (`168071168322`); the Step 1 duplicate is the spare | 1 min |
| 2 | Legacy products | Pipes back to Active; all 12 re-published to the publications in the Step 1 read. Check `/products/brockton-mk2` and Craft's Shop menu | 10 min |
| 3 | Legacy collections | Re-publish the 14 per publication | 5 min |
| 4 | Legacy articles | Set the 78 visible again from the Step 1 file, `the-bright-history-of-brass` included | 10 min |
| 5 | Redirects | Delete the 23 created in Step 7 by ID. Re-create the 17 deleted legacy redirects from the Step 1 file. Re-create the 4 Brockton redirects with their original paths and targets, from the Step 1 file and the log: `/products/the-brockton` → `/products/brockton-mk2`; `/products/brockton` → `/products/brockton-mk2`; `/collections/shop/products/the-brockton` → `/collections/shop/products/brockton-mk2`; `/products/copy-of-the-brockton-mk2-special-edition` → `/products/brockton-mk2-special-edition`. Do it after row 2, so each ends on a 200. The count is 21 again | 10 min |
| 6 | Pages | `seo.hidden` = 1 again on the four content pages | 2 min |
| 7 | Preferences | The owner restores the title and description | 2 min |
| 8 | Policies | Paste the Step 1 text back. Owner's call: the old text names an address the business no longer uses, so the owner may prefer to keep the new policies even under Craft | 5 min |
| 9 | Markets | The owner reactivates the United States and International markets in Settings → Markets. Compare with the Step 1 screenshot and read: three active markets, as before | 2 min |
| 10 | Menus | Re-add "Do not sell or share my personal information" (PAGE `ccpa-opt-out`) to `footer-help` as the fourth and last item, from the Step 1 menus file. The new item gets a new ID: log it. `main-menu` and `footer` were never touched, so nothing else is needed. Shop was never removed, so the header needs nothing | 2 min |
| 11 | `/pages/ccpa-opt-out` | Publish the page again (`isPublished` true) and check its body, `templateSuffix` and SEO fields against the Step 1 file. `/pages/ccpa-opt-out` returns 200. Do this with row 10, so the link and the page come back together. Craft's `footer` menu links to this page, so it is needed for a rollback to Craft too | 2 min |
| 12 | Signups | Customers who joined the launch list keep their consent. Nothing to undo; don't delete them | n/a |

After a rollback: smoke-test the Craft store (home, Shop menu, one product, one article), log what happened, and fix the cause before a retry. Not reversible: time the legacy URLs spent returning 404, and any app uninstalled in the clean-up.

## 5 · If the session must stop early

- Before checkpoint A or B: stop. Nothing is visible.
- After Step 3 (policies) and before Step 4: safe to stop. The new policies are true under Craft too.
- After Step 4: **finish Step 5 or roll back row 1.** Never leave the Archive theme live with the pipes, merch and cannabis articles still published.
- After Step 5: Steps 6 and 8, and the rest of Step 7, can each wait a day. The exception is the 4 Brockton deletions (Step 7.2), which go in the same session as Step 5. Until Step 6 the content pages stay noindexed; until Step 7 the 17 old paths still redirect to the homepage; until Step 8 the footer still lists every country.
- Inside Step 7: finish the 17 deletions as a set and the 4 Brockton deletions as a set; the 23 creations can be finished later from the saved CSV. Don't end the session with the pipes archived and the 4 Brockton redirects still in place: each would be a 301 to a 404.

## 6 · What a visitor sees after launch

| They open | They get |
| --- | --- |
| `/` | The Archive homepage: hero, the four concept cards, material, editorial, story, journal picks, signup. No category tiles |
| Shop in the header, the Shop column in the footer | The Shop menu as designed (D-72). Each of its four collection pages says "Nothing here yet. This collection has no pieces right now." with a "Back to home" link, and stays noindexed |
| `/cart` or the bag icon | "Your bag is empty" and a button to the homepage. Nothing can be added |
| `/checkout` directly | Whatever Shopify shows for a paused store with an empty cart. The agent's earlier test got "This store isn't set up to receive orders yet" (E-18 §5, cause not confirmed). Log what the smoke test finds |
| An old product URL (`/products/brockton-mk2`, the merch) | The Archive 404 page with a link home. The three pipe URLs get a 301 to the same-name jewelry piece only once both jewelry products are published (D-72) |
| `/products/the-brockton` and the 3 other old Brockton redirect paths | The 404 page directly: the 4 redirects are deleted until the D-39 rows replace them (D-72) |
| An old cannabis or pipe article | The 404 page |
| A jewelry article, `/blogs/news/tagged/journal` | The article or the Journal list, as before |
| `/blogs/news` (unlinked) | The 30 Journal articles |
| `/blogs/news/the-bright-history-of-brass` | The 404 page, until the article is rewritten (D-72) |
| `/pages/ccpa-opt-out` | The 404 page. The footer's Help column no longer links to it (D-72) |
| The footer's Country/region select | Canada only, or no select at all (Step 8) |
| `/about`, `/blogs`, a misspelt jewelry article handle | A 301 to Our Story, the Journal or the matching article |
| Account icon | Shopify's sign-in by email code; past orders for existing customers |
| A policy link | The new policy, with "Our jewelry isn't on sale yet." under the introduction |

## 7 · Toronto and Hamilton wording

The business is in Hamilton (D-70). The origin story is about Toronto and stays. Checked on 2026-11-29:

| Text | Where | Status |
| --- | --- | --- |
| "Est. 2019 · Toronto" | Hero dateline | Origin. Stays |
| "began in 2019 in Toronto's Parkdale neighbourhood" | Homepage story, Our Story | Origin. Stays |
| "76 Cheever St, Hamilton, ON L8L 5R7" | Consent line | Done in `templates/index.json` |
| "based in Hamilton, Ontario"; the Hamilton contact blocks | The four policies | Done in the drafts; live once Step 3 pastes them |
| The old address in the 2019 policies and a personal name | The live 2019 privacy, refund and shipping policies | Wrong until Step 3. This is the main reason not to launch with the old policies |
| "a Toronto-rooted brand" | Homepage meta description (`04` §5) | **Ambiguous.** It reads as origin, and "rooted" isn't "based". Recommended: keep. The owner may prefer "Parkdale-rooted" |
| Organization JSON-LD, the Contact page, the 30 Journal articles | Theme and store content | Not checked line by line for "based in Toronto" or a Toronto address. Search them before Step 6 and bring anything found to the owner; don't reword it by guessing |

## 8 · Monitoring, first week

A short note in `docs/redesign/monitoring/coming-soon-week-1.md`: a line a day for the first three days, then the week's summary. Propose fixes; don't apply them without the change protocol.

**Expect a large traffic drop. It is the plan, not a fault.** The 101 legacy articles brought 303,390 of the 346,889 recorded sessions (87%) and, in the last 3 months, 361 of 692 search clicks. They and the pipe pages now return 404. The 32 jewelry articles brought 5,367 sessions and no orders. Most visitors were in the United States, outside the launch market ([`search-traffic.md`](search-traffic.md) §2, §3).

| Area | Check | Source |
| --- | --- | --- |
| Signups | New subscribers per day; each has "Subscribed" and a consent date; no customer created without consent | Shopify Customers |
| Indexing | The homepage and the content pages indexed; the jewelry collections not indexed; "Not found (404)" rising for retired URLs (expected); no "Blocked" or server errors | Search Console → Pages |
| Search | Clicks and impressions for the jewelry articles hold; legacy queries fall | Search Console → Performance |
| 404s | Top 404 paths. A jewelry-relevant path that 404s is a redirect to propose (D-16); a pipe or cannabis path is left alone | Shopify analytics (sessions by landing page), Search Console |
| Redirects | The 23 still return 301 to a 200; no chain, no loop | Paced `curl` |
| Errors | No console error on the homepage, the content pages, an article, the 404 page | Browser |
| Speed | Homepage lab numbers against the Phase 4 figures; the hero render is the largest image | Lighthouse |
| Purchase path | Still none: no product published, `/cart` empty, no order created | Admin |
| Scripts | No removed vendor has come back (an app reinstall would bring its pixel) | Browser network panel |
| Support | Emails about old orders, the missing pipes, the change of direction; the owner answers under D-06 | Owner |
| Policies | The launch-day law checks unchanged | `policies/README.md` |

After week 1 the owner decides the pace of the rest: the E-07 article rewrites and their 15 redirects, the photography, and the gates in `phase-5-brief.md` §1.

## 9 · Open decisions for the owner before launch day

**Decided on 2026-11-29 (D-72), no longer open.** They are now steps, with their verification and rollback: Shop stays in the header and footer, with no new menu (Step 2, §6); the old Brockton and Bellwoods pipe URLs return 404 now and redirect later, and the 4 old Brockton redirects are deleted (Steps 5 and 7, §4 row 5); `the-bright-history-of-brass` is hidden until it is rewritten (Step 5, §4 row 4); the "Do not sell or share my personal information" link is removed and `/pages/ccpa-opt-out` unpublished (Step 5, §4 rows 10 and 11); the US and International markets are deactivated, with Quebec left for the transactional launch (Step 8, §4 row 9).

Still open:

1. **The business phone, and the three policies that need it** (D-07). *Recommended: wait for the phone and paste all four.* You said the launch goes ahead once the facts are in, and this is one of them. If you want to launch without it, the choice is between leaving the 2019 Shipping, Refund and Terms text live (not recommended: it gives the old Toronto address and a personal name) and pasting the three new policies with the phone line taken out until you supply it. The second changes approved policy text, so it needs your word and a decision entry.
2. **The remaining policy placeholders** (D-09, gate 2): the Canada Post service and whether parcels go by road, air or both (Shipping); how long records from before launch are kept (Privacy); any other app still connected at launch (Privacy, the "any other app" rows). Only you can supply these. A policy with a bracket left in it isn't pasted.
3. **Confirmations from `policies/README.md`** (D-09, gate 3): "Parkdale Brass" is the registered business name of Parkdale Brass Inc.; "based in Hamilton, Ontario" is the wording (it is the agent's drafting from your address, D-71); `[launch date]` means the coming-soon day; 76 Cheever St can receive returned parcels. Also "Toronto-rooted" in the homepage description (§7). *Recommended: confirm all as drafted.*
4. **The Admin clean-up checklist** (E-18, gate 4): the ten steps in [`changes/phase-3-cleanup-owner-steps.md`](changes/phase-3-cleanup-owner-steps.md) are yours to do in Admin. Each open one is done before the session or deferred by name. The privacy policy is only true once the GTM pixel, Triple Whale, Klaviyo and Judge.me are gone and the cookie banner is on for Canada. Step 5 row 5 (the CCPA link and page) also waits for the GTM pixel and Triple Whale to be gone.
5. **The Size Guide ring chart.** It is the standard US/Canada scale, not a measurement of your rings, and the page says so. E-19 asks you to compare its nine rows with two published charts. *Recommended: do that before launch; if you haven't, keep `seo.hidden` on the Size Guide and index the other three pages.*
6. **Payment icons in the footer.** They are on, and nothing can be bought. *Recommended: check them on the preview; switch them off for the coming-soon period if they show* (a theme setting; back on at the transactional launch).
7. **Removing `seo.hidden` from the content pages (a deletion; needs your yes).** Step 6 makes Our Story, Why Brass? and Jewelry Care indexable (and the Size Guide, subject to item 5) by deleting the `seo.hidden` metafield value on each page. That is a deletion, so it runs only if you say yes here, and the agent tells you before it starts, naming the pages. The Step 1 backup holds each ID and value, and setting the value to 1 again undoes it. *Recommended: yes.* Without it the pages stay live but out of Google. The four jewelry collections keep `seo.hidden` either way.
8. **The launch date** (D-08), once items 1 to 3 are in. It goes into each policy's "Effective" line before Step 3.

Publishing isn't on this list: you click Publish in Admin (Step 4). The agent doesn't publish the theme by any route.
