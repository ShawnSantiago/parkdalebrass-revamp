# Launch status, 2026-12-08

**What this is.** A read-only audit of where the coming-soon launch stands, eight days after the owner published the Archive theme. [`launch-log.md`](launch-log.md) stops at the gate re-check before Publish, so nothing after Step 3 is logged. This file measures Steps 4 to 11 of [`coming-soon-runbook.md`](coming-soon-runbook.md) against the store and the live site.

**Read on:** 2026-12-08, 14:40 to 15:20 UTC. Admin GraphQL through the Shopify connector (queries only), and headless Chromium on `https://parkdalebrass.com`, logged out, paced. **Nothing was changed:** no mutation, no push, no publish, no git state. The only file written is this one.

**Short version.** The theme is live and the homepage is right. Most of the store work that was meant to follow Publish within minutes hasn't been done. The 12 legacy products are off the storefront (done by the owner on 2026-12-07, as Draft). But **all 78 legacy articles and all 14 legacy collections are still public on the new theme**, the 4 old Brockton redirects now lead to a 404, the homepage still describes the store as selling smoking pipes to Google, and the four content pages are still hidden from search. Steps 6, 7 and 8 haven't started.

---

## 1 · Status by step

| Step | What | Status | Evidence today |
| --- | --- | --- | --- |
| 4 | Publish (F-04) | **DONE**, not logged | `196453663042` "Parkdale Brass · Archive · coming soon 268bf70" is MAIN; `168071168322` (Craft) and `196658889026` (backup) are unpublished; 19 themes. Both theme records were last updated 2026-11-30 17:07 UTC, which is the publish time. Every live page reports theme ID `196453663042` |
| 5.1 | 3 pipe products archived | **DONE in effect, differently** | `brockton-mk2`, `brockton-mk2-special-edition` and `the-bellwoods-one-hitter` are **Draft**, not Archived, on no publication. Changed 2026-12-07 18:56 UTC (owner in Admin, E-20). Their URLs return the Archive 404 |
| 5.2 | 9 products off every channel | **DONE in effect, differently** | All 9 are **Draft** (the runbook keeps them Active and unpublishes them), on no publication, changed 2026-12-07 18:56 to 18:57 UTC. `/products.json` returns no product |
| 5.3 | 14 legacy collections unpublished | **OUTSTANDING** | All 14 are still published on the same 4 publications as in the Step 1 backup. Each returns 200 on the new theme, is indexable and is in the sitemap |
| 5.4 | 78 legacy articles hidden | **OUTSTANDING** | 78 of 78 are still published (108 published in all: 78 legacy, 30 `journal`). None has changed since the backup |
| 5.5 | CCPA link and page | **Deferred (D-73)**, still open | `footer-help` has 4 items; `/pages/ccpa-opt-out` returns 200 and is in the sitemap. Waits for the GTM pixel and Triple Whale to go |
| 6.2 | `seo.hidden` removed from the 4 content pages | **OUTSTANDING** | `our-story`, `why-brass`, `jewelry-care`, `size-guide` each still have `seo.hidden` = 1 (same metafield IDs as the backup). Each page serves `noindex,nofollow` and none is in the sitemap. `templateSuffix` is unchanged |
| 6.3 | Jewelry collections keep `seo.hidden` | **DONE** (nothing to do) | All four still have `seo.hidden` = 1 and serve `noindex,nofollow` |
| 6.4 | Homepage title and description (E-11) | **OUTSTANDING** | `<title>` is "Parkdale Brass". The meta description, `og:description` and `twitter:description` are still the smoking-pipes text. No `og:image` (as wanted) |
| 7.1 | 17 legacy redirects deleted | **OUTSTANDING** | All 17 exist with the backup's IDs. The 16 to `/` still redirect to the homepage; `/blogs/news/blog-post` redirects to a 404 |
| 7.2 | 4 Brockton redirects deleted | **OUTSTANDING**, and now broken | All 4 exist. Each is a **301 to a 404** since the pipes went to Draft on 2026-12-07. The runbook (§5) says never to leave this state |
| 7.3 | 23 E-09 redirects created | **OUTSTANDING** | 0 of 23 exist. `/about`, `/blogs` and `/blogs/news/does-brass-green` return 404 |
| 7.4 | 22 E-09 rows held back | **DONE** (nothing to do) | None of the 45 E-09 rows exists |
| 8.1 | US and International markets deactivated | **OUTSTANDING** | Canada, International and US are all ACTIVE. The footer's Country/region select still offers the full country list |
| 8.2 | Customer accounts | Nothing to change | Not re-checked: `/account` goes to `shopify.com`, which the agent's network can't open |
| 8.3 | Cookie banner, checkout box | **Deferred (D-73)**, not verifiable by the agent | No banner markup in the agent's session. The owner's check from Canada is still owed |
| 9 | Smoke test | **PARTLY**: see §4 | The homepage, empty states, purchase-path and robots items pass; the 404, redirect, sitemap and country items fail; the signup, sign-in and cookie-banner items are the owner's |
| 10 | Search Console | **Unknown** (owner-only) | No record. Should wait until Steps 5 to 7 are finished: the sitemap still lists 78 legacy articles and 14 legacy collections |
| 11 | Close | **OUTSTANDING** | `launch-log.md` has no Step 4 or later; `owner-inputs.md` E-08, E-09 and E-11 are not updated; AGENTS.md still names Craft as the live theme |

### What changed in the store since the Step 1 backup

Compared with [`backup/launch-2026-11-30/`](backup/launch-2026-11-30/):

- **Themes:** the publish (Step 4).
- **Products:** the 12 legacy products went from Active to Draft on 2026-12-07 (E-20). `the-junction-cuff` and `the-lansdowne-band` were created. Now 18 products: 17 Draft, 1 Archived (`the-brockton`, unchanged), 0 Active.
- **Jewelry collections:** `jewelry`, `bracelets`, `necklaces` and `rings` were updated on 2026-12-08 and now hold 4, 1, 1 and 2 products in Admin. The products are Draft, so the storefront shows 0.
- **Policies:** unchanged since 2026-11-30 (three new, privacy 2019, "Contact information" from 16:49 UTC that day).
- **No change:** the 14 legacy collections, 133 articles, 20 pages, 10 menus, 21 redirects, 3 markets.

### E-20 and D-74, as they stand

- **The 12 redirects to `/` that E-20 says to delete don't exist.** The store has exactly the 21 redirects of the backup, with the same IDs. The 12 legacy product URLs return a plain 404, with no redirect. Someone has already removed them, and the removal isn't logged. E-20's "To do: delete those 12 redirects" can be closed once the lead confirms who did it.
- **The four D-41 products match D-74:** The Junction 120 / 145, The Bellwoods 130 / 155, The Brockton 150 / 175 in sizes 5 to 13, The Lansdowne 95 / 120 in sizes 5 to 13; finishes Raw brass and Chrome; no compare-at price; every variant tracked, stock 0, "continue selling" off.
- **All four are Draft and on no publication at all.** `/products/the-junction-cuff` and `/products/the-brockton-signet` return 404. When they go live they need publishing to the Online Store only (D-74 (2)); nothing is set up for that yet.
- Not checked here: the metafield wording (`fit_notes`, care, patina), the product media and alt text, and the theme work for the notify form. That is the D-74 build, not this launch.

---

## 2 · What a visitor sees today

All on the live theme `196453663042`, at 1440 px (the homepage also at 390 px).

| URL | Result |
| --- | --- |
| `/` | 200. The Archive homepage. One H1 "Made to wear. Made to age.". 8 of 8 renders carry a visible "Concept render" chip at both widths; every alt starts "Stand-in render:". No price, no "Add to bag", no product link, no cart form, no category tiles. Organization and WebSite JSON-LD, no Product. The announcement and four launch-list links go to `#signup`. The consent line is there with the Hamilton address; no checkbox. No theme console error. **`<title>` "Parkdale Brass"; meta description is the smoking-pipes text** |
| `/collections/jewelry`, `bracelets`, `necklaces`, `rings` | 200. "0 pieces", "Nothing here yet. This collection has no pieces right now.", "Back to home". `noindex,nofollow` |
| `/collections/all` | 200. "Nothing here yet." Indexable |
| `/products/brockton-mk2`, `/products/the-bellwoods-one-hitter`, `/products/parkdale-brass-mug` | 404, the Archive "Page not found" page with a "Continue shopping" button |
| `/products/the-brockton-signet`, `/products/the-junction-cuff` | 404 (Draft) |
| `/collections/metal-smoking-pipes` | **200. Heading "Metal Smoking Pipes" and the full pipe description** ("we craft metal smoking pipes for smokers of all kinds…"), with no products. Indexable, in the sitemap, with the pipe text as its meta description |
| `/collections/apparel`, `/collections/shop`, `/collections/coming-soon` | 200. Legacy titles and meta descriptions ("A place to shop for metal smoking pipes and brass accessories."), "Nothing here yet.". Indexable |
| `/collections` | **200. Lists all 18 collections by name**: Grinders, Vaporizers, Pipe Accessories, Metal Smoking Pipes (with its description), Etsy and the rest, beside the four jewelry ones |
| `/blogs/news/how-cannabis-makes-your-life-happier` | **200. The full article on the Archive article page**, indexable, Article JSON-LD, a pipe `og:image`, and a link to `/collections/metal-smoking-pipes/products/brockton-mk2` (now a 404) |
| `/blogs/news/how-to-clean-a-metal-smoking-pipe`, `/blogs/news/the-parkdale-brass-story`, `/blogs/news/the-bright-history-of-brass` | **200**, same. The story article says "a company in the Canadian cannabis space" |
| `/blogs/news` | 200. Heading "News"; meta description "News about parkdale brass, metal pipes, and events in the smoking accessories industry." 18 pages of 6. Pages 1 to 5 are the jewelry articles; **the cannabis and pipe articles are listed from page 6 to page 18** |
| `/blogs/news/tagged/journal` | 200. The Journal, jewelry articles only. Same pipe meta description (it is the blog's) |
| `/cart` | 200. "Your bag is empty", "Continue shopping". No cart form. `/cart.js` reports 0 items |
| `/search?q=pipe` | **200. "10 results found": all legacy pipe articles**, no product. `q=brockton` and `q=cannabis` return 10 legacy articles each |
| `/pages/our-story`, `/pages/why-brass`, `/pages/jewelry-care`, `/pages/size-guide` | 200 on their own templates, chips on the renders, no bracket. Still `noindex,nofollow` |
| `/pages/contact-us` | 200. The "Support for previous orders" note shows with "before November 30, 2026". The body gives `info@parkdalebrass.com`; the consent line and policies give `shawns@parkdalebrass.com` |
| `/pages/ccpa-opt-out` | 200 (deferred, D-73) |
| `/policies/shipping-policy`, `refund-policy`, `terms-of-service` | 200. "Effective November 30, 2026.", "Our jewelry isn't on sale yet.", 76 Cheever St |
| `/policies/privacy-policy` | 200. **Still the 2019 text** (`updatedAt` 2019-10-04), with its old Toronto address. Held on purpose (D-73) |
| `/policies/contact-information` | **200. "Business address: Parkdale Brass, … Dundas Street West, … Toronto"** and `info@parkdalebrass.com`. Linked from the footer's policy row on every page |
| `/pages/sitemap`, `/pages/stocklist`, `/products/dark-fire-cigar-spills` | 301 to `/` (the legacy homepage redirects, still there) |
| `/products/the-brockton`, `/products/brockton`, `/collections/shop/products/the-brockton`, `/products/copy-of-the-brockton-mk2-special-edition` | **301, then 404** |
| `/blogs/news/blog-post` | **301 to `/blogs/news/fathers-day-24`, then 404** |
| `/about`, `/blogs`, `/blogs/news/does-brass-green` | 404 (the E-09 redirects don't exist) |
| `/password` | 302 to `/` (the store is open) |
| `/checkout` | 403 with an empty body in the agent's browser. Not conclusive |
| `/account` | Not reachable from the agent's network |

**Sitemap** (`/sitemap.xml`, 200, five child sitemaps):

- Pages: `contact-us` and `ccpa-opt-out` only. The four content pages are missing (they are noindexed).
- Collections: **the 14 legacy collections**, `metal-smoking-pipes` first. The four jewelry collections are correctly absent.
- Blogs: `/blogs/news`.
- Articles: **108 URLs: the 78 legacy and the 30 Journal articles.**
- Products: none (no product sitemap).
- `sitemap_agentic_discovery.xml` lists `/agents.md`. That file is Shopify's own generated guide for shopping agents ("You can browse products and shop at Parkdale Brass's online store"), not the repo's AGENTS.md. Nothing private is in it.

**Robots** (`/robots.txt`, 200): Shopify's default. It doesn't disallow `/`, `/pages/` or `/blogs/`. Pass.

**Scripts and apps on the live site**

| Vendor | State today |
| --- | --- |
| Google Tag Manager | **Still there.** Custom pixel `83525954` "GTM" is in the page's pixel list and its sandbox requests `googletagmanager.com/gtm.js?id=GTM-KX2JQ95R` on every page |
| Triple Whale | **Still installed.** App pixel `327876930` is in the pixel list. No request to `config-security.com` was seen in the agent's session |
| Judge.me | **Still installed.** Its app pixel is in the pixel list. No request to `judge.me` was seen, and no review widget renders |
| Klaviyo | **Still installed** (app list). No `klaviyo` request or script on the live pages |
| Microsoft Clarity | Gone (it lived in Craft's code) |
| Printful | Installed; its "product customizer" script tag still loads on every page through Shopify's proxy. Not on the clean-up list |
| Other installed apps | ShipStation, Yoast SEO, Messaging, Flow, Search & Discovery, Theme Access, and the two Shopify AI connectors |
| Cookie banner | Not seen by the agent (its browser isn't in Canada). Owner's check owed |

---

## 3 · What contradicts the new brand or the decisions

In order of weight.

1. **78 cannabis and pipe articles are public on the jewelry site** (runbook Step 5.4, D-69, D-72, D-53). They open at their URLs, are listed on `/blogs/news` from page 6, come up in the site's own search, are in the sitemap, and are indexable. The runbook's own rule: "Never leave the Archive theme live with the pipes, merch and cannabis articles still published." This has been the state for eight days.
2. **14 legacy collections are public** (Step 5.3, D-69 OD-2 and OD-4). `/collections/metal-smoking-pipes` shows the pipe sales text under the new design, and `/collections` lists Grinders, Vaporizers and the rest.
3. **The homepage tells Google and every share card that Parkdale Brass sells smoking pipes** (Step 6.4, E-11). The same text is the meta description of `/collections` and `/search`.
4. **Five redirects end on a 404**: the 4 Brockton paths and `/blogs/news/blog-post` (Step 7, D-72). The runbook's check is "No path on the store redirects to a 404".
5. **The "Contact information" policy shows the Dundas Street West, Toronto address** and is linked from every page's footer (launch-log gate re-check, finding 1; D-70 and D-73 say Hamilton and Cheever St). It was flagged before Publish and wasn't settled. The store's business address in Settings → General is the same Toronto address, which is where Shopify takes it from.
6. **The 2019 privacy policy is still live**, with an old Toronto address and a personal name, and the consent line links to it. This is the known cost the owner accepted in D-73. It ends only when the Admin clean-up is done.
7. **GTM, Triple Whale, Judge.me and Klaviyo are all still installed** (E-18, deferred by D-73). None of the ten owner steps shows as done from outside.
8. **The four content pages are hidden from search** (Step 6.2). The owner said yes to making them indexable on 2026-11-30.
9. **The footer offers every country** while the policies say Canada only (Step 8, D-72, D-44).
10. **16 old paths still redirect to the homepage** (Step 7.1, OD-3, D-16: no blanket redirects).
11. **The blog's title and description are legacy**: "News", "…metal pipes, and events in the smoking accessories industry". It shows on the Journal page too. Not in the runbook; it is blog SEO data in Admin and needs a decision.
12. **The legacy products are Draft, not Archived (pipes) or Active-and-unpublished (the other 9).** The visitor's result is the same (404). It differs from E-08 and D-39, and it changes the rollback: restoring means setting status as well as publications. For the lead to record, not to undo.
13. **The Contact page says `info@`, the consent line and policies say `shawns@`** (open since launch-log Step 2, finding 5).
14. Small: Shopify's generated `/agents.md` invites shopping agents to "browse products and shop" at a store with nothing for sale. It is platform output; the owner can look at it under the Agentic channel if it matters.

**Not found (good):** no "Add to bag" or "Add to cart" anywhere, no cart form, no price on any page except inside article and policy text, no Product JSON-LD, no bracket or "Placeholder ·" note, no render without its chip, no Liquid error, no pipe product reachable, no order since 2026-11-30.

**A window that can't be checked now.** By the products' `updatedAt`, the 12 legacy products stayed Active from the publish (2026-11-30 17:07 UTC) until 2026-12-07 18:56 UTC. On the pre-publish preview, `/products/the-bellwoods-one-hitter` showed a working "Add to bag" at $30.00 on the new theme. So for about seven days the live site most likely had that page. Checkout is off and no order was created in the period.

---

## 4 · Step 9 smoke test, item by item

| Item | Result |
| --- | --- |
| `/` loads, renders labelled, no price, no "Add to bag", no product link, no category tiles | **Pass** (1440 and 390). The only console errors are blocked third-party requests in the agent's network |
| Announcement and launch-list buttons go to the signup | **Pass** (links point at `#signup`, which exists). Scrolling wasn't clicked through |
| Signup with the owner's address | **Not tested.** Admin shows 1 customer created since 2026-11-30, counted as subscribed. The record wasn't opened, so the consent date and opt-in level aren't confirmed. The owner's own test is still owed |
| Invalid address shows an error | Not tested (no form was submitted) |
| Header, drawer, footer links; Help has three links | Links are as designed. **Help has four** (deferred, D-73) |
| Four content pages on their templates; `#previous-orders` | **Pass.** Contact form send not tested |
| Shop collections show the empty state with `noindex` | **Pass** |
| No purchase path | **Pass**: empty bag, no cart form on any page, `/products.json` empty |
| 404s as intended | Products **pass**. Collections **fail** (200). Articles **fail** (200). `the-bright-history-of-brass` **fails** (200). `ccpa-opt-out` deferred. Deleted homepage redirects **fail** (still 301 to `/`) |
| Five new redirects work | **Fail** (none exists) |
| 4 old Brockton paths return a plain 404; no redirect ends on a 404 | **Fail** (301 then 404; `/blogs/news/blog-post` too) |
| `/sitemap.xml` | **Fail**: lists 14 legacy collections, 78 legacy articles and `ccpa-opt-out`; omits the four content pages |
| `/robots.txt` | **Pass** |
| One H1, Organization JSON-LD, no Product JSON-LD | **Pass** |
| Customer sign-in | Not testable by the agent |
| No third-party requests | `googletagmanager` still requested (expected until the clean-up, D-73). `clarity.ms`: none, **pass** |
| Cookie banner for a Canadian visitor | Owner's check; deferred |
| Footer offers no country but Canada | **Fail** |

---

## 5 · Outstanding actions, in priority order

"D-28" means the standing approval in AGENTS.md: the agent may do it after a backup, logging each change in `owner-inputs.md` E. The Step 1 backup in `backup/launch-2026-11-30/` still matches the store for articles, collections, redirects, pages, menus and markets, so it serves as the backup for rows 1 to 6. **Tell first** marks what AGENTS.md says the owner is told before (deletions, publishing, email, cost).

| # | Action | Who | Approval | Tell first? |
| --- | --- | --- | --- | --- |
| 1 | **Hide the 78 legacy articles** (Step 5.4). Never deleted | Agent | D-28; approved in D-69 and D-72 | No (reversible, nothing deleted) |
| 2 | **Unpublish the 14 legacy collections** from all 4 publications (Step 5.3). Never deleted | Agent | D-28; D-69 | No |
| 3 | **Delete the 4 Brockton redirects** (Step 7.2), each ID, path and target logged for re-creation with the D-39 rows | Agent | D-28; deletion approved in D-72 | **Yes**, by path |
| 4 | **Delete the 17 legacy redirects** (Step 7.1), each logged | Agent | D-28; deletion approved in D-69 (OD-3) | **Yes**, by path |
| 5 | **Create the 23 E-09 redirects** (Step 7.3), after rows 1 to 4, and save them as `E-09-coming-soon.csv`. Re-check first that the 8 target articles are still published and that `our-story` is indexable (row 7) | Agent | D-28; D-69, D-72 | No |
| 6 | **Homepage title and description** (Step 6.4, E-11): the two texts in the runbook; no social image | Owner in Online Store → Preferences. The agent hasn't tested whether the connector can write them | Owner's own action, or D-28 if the API allows it | No |
| 7 | **Remove `seo.hidden` from the four content pages** (Step 6.2) | Agent | D-28; the owner's yes is D-73 (6) | **Yes**, by page (it is a deletion of a metafield value) |
| 8 | **Settle the "Contact information" policy and the store's business address**: correct the address in Settings → General, or clear that policy's text | **Owner only** (no policy write scope; the business address is the owner's) | n/a | n/a |
| 9 | **Deactivate the US and International markets** (Step 8.1) | Owner in Settings → Markets, or the agent if the connector can (untested). The Markets screenshot is still owed or to be waived (F-03) | Owner's action, or D-28 and D-72 | No (deactivated, not deleted) |
| 10 | **Admin clean-up, ten steps** (E-18): GTM pixel, Triple Whale, Klaviyo, Judge.me (export reviews first), cookie banner for Canada, checkout email box, Shop sign-in, Sezzle | **Owner only** (no API for any of it) | Owner's own action | Uninstalls delete app data: the owner does them knowingly |
| 11 | **Paste the new privacy policy**, once row 10 is verified by the agent and its 6 brackets are filled (D-09 items 2 and 3; the installed apps in §2 belong in its "any other app" rows) | **Owner only** (pastes); agent verifies | D-73 | n/a |
| 12 | **Step 5.5:** remove the "Do not sell or share" item from `footer-help` and unpublish `/pages/ccpa-opt-out`, once the GTM pixel and Triple Whale are gone | Agent | D-28; D-72 | **Yes** (the menu item is a deletion) |
| 13 | **Re-run the Step 9 smoke test** after rows 1 to 9, with the owner doing the signup, the contact form, the sign-in and the cookie-banner check from Canada | Agent and owner | n/a | n/a |
| 14 | **Search Console** (Step 10): resubmit the sitemap and request indexing, only after rows 1 to 7, so the sitemap no longer lists legacy URLs | **Owner only** | n/a | n/a |
| 15 | **Close the records** (Step 11): log Step 4 and everything since in `launch-log.md`; update E-08, E-09, E-11 and E-20 in `owner-inputs.md` (the Draft status of the 12 products, who removed the 12 redirects to `/`); AGENTS.md "Current status" and the CLI section (live theme `196453663042`, Craft `168071168322` is the rollback, never push to either) | Agent (repo only) | Repo work | No |
| 16 | **Decide the legacy products' status:** leave them Draft, or archive the 3 pipes as E-08 and D-39 say. Either way record it, because the rollback table assumes Active | Lead and owner | Decision entry | No |
| 17 | **Blog title and description** ("News", "…smoking accessories industry"): propose new text, owner approves | Agent drafts; owner approves | D-28 after approval of the wording | No |
| 18 | **Contact page email** (`info@` or `shawns@`) | **Owner only** (which address is right) | n/a | n/a |
| 19 | **D-74 go-live** (separate from this launch): the theme copy with the notify form and render note, then the four products published to the Online Store only, together | Agent builds on an unpublished theme; **owner publishes** the theme and the products | D-74; publishing is the owner's | **Yes** (publishing) |

Rows 1 to 5 belong in one sitting: they are what the runbook meant to happen in the minutes after Publish, and rows 3 and 5 depend on each other's order. Rows 1 and 2 remove everything in §3 items 1 and 2 and most of the sitemap problem on their own.

---

## 6 · Not checked

- The signup, the invalid-address error and the contact form: nothing was submitted.
- The customer record created since launch: counted only, not opened.
- `/account` and Shopify's sign-in; `/checkout` beyond its 403.
- The cookie banner and anything else that depends on a Canadian visitor.
- Real devices; screenshots were taken but pages were compared by DOM checks, not by eye.
- Whether the connector can write shop SEO fields or market status (no mutation was tried).
- Line-by-line wording of the 30 Journal articles for "based in Toronto" (runbook §7, last row).
- The D-74 product metafields, media and alt text.
- Rate limiting: one batch of 36 requests was answered 429 and was re-run slowly. Every result above is from a 200, 301, 302, 403 or 404 response, not from a 429.
