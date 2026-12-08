# Concept pages plan: a page for each concept piece

> **Reworked 2026-12-08 by D-74 (owner).** The owner chose real **product pages** (option (a), §2.1) with prices shown and an "Email me when in stock" form, instead of concept pages. Read D-74 first; the sections below are kept as the analysis behind it. What changes from this plan:
>
> - **§2:** option (a). The purchase routes in §2.1 still have to be closed and tested (zero stock with "continue selling" off, Online Store only, paused plan), and §5.3's page-to-product hand-over isn't needed because the URLs don't change.
> - **§3.3:** prices and finishes now show (D-74 (3) and (4)); sizes follow D-44 (D-74 (5)); origin stays hidden (D-74 (7)). The Junction and The Lansdowne have prices and options but still no name origins or fact sheets.
> - **§3.4:** the form lives in the product page's buy-button area, appears when the selected variant is unavailable, and tags `newsletter, notify-{handle}`. The existing-customer tag test still comes first.
> - **§3.5:** renders may be product media (D-74 (6)), each with the visible "Render. Final piece may vary." note instead of the "Concept render" chip.
> - **§6 work breakdown:** (0) record D-74 (done); (1) store: bring the four products to D-74 options and prices, delete the 12 homepage redirects (E-20), confirm Online Store-only publication; (2) theme, on an unpublished copy: the notify form in `snippets/buy-buttons.liquid` (`PB:` markers, CHANGELOG row, `pb.product.notify.*` strings, editable labels on the `buy_buttons` block), the render note on product media, and structured data that never says `InStock`; (3) QA: the §6 "No way to buy" list adapted to products (no `/cart/add` success, `OutOfStock` in JSON-LD, prices match D-74), plus the form and honesty checks; (4) owner publishes the theme copy and the products together.


**Status:** proposed, 2026-11-30. Nothing here is built or approved. This file is a plan only: no theme, store or git change was made to write it.

**Asked by the owner (2026-11-30):** "Can we add a plan to create the PDP for all the concept products."

**The four pieces (D-41):** The Junction (open cuff), The Bellwoods (pendant), The Brockton (signet ring), The Lansdowne (textured band).

**Short version.** Build one concept page per piece as a **Shopify page** on a new concept template, not as a product. It looks like the Archive product page (gallery, name, descriptor, short text) but has no price, no options and no buy button. Its one action is "Join the launch list", which records the piece the visitor is interested in. When a piece becomes a real product, its concept page is unpublished and redirects to the product URL. Nine owner decisions are listed in §7; the build can start once decisions 1 to 3 and 9 are answered.

---

## 1 · Goal and scope

**Goal.** Give each concept its own page that shows the design direction and collects launch-list interest for that piece, and that can't be mistaken for a product on sale.

**In scope**

- One page per concept, linked from the homepage concept cards (today `templates/index.json` → `pb_featured` → four `concept` blocks with `"link": ""`).
- A launch-list form on each page that tags the subscriber with the piece.
- Extra labelled concept renders for each gallery.
- The hand-over to a real product page at the transactional launch.

**Out of scope**

- Selling, reserving or pre-ordering anything (AGENTS.md "No fake commerce").
- Any fact that isn't decided: materials, alloy, dimensions, care, origin, safety, prices (AGENTS.md "Never invent facts").
- Photography. Renders stay labelled "Concept render" and are never product media (D-52, D-70).
- The real product page. It is already built (`templates/product.json`) and isn't changed by this plan.

### What the design and the decisions say today

| Source | What it says | What it means here |
| --- | --- | --- |
| Canvas `Archive-Product` (1440 and mobile 390) | A full product page for The Junction with a badge "CONCEPT PREVIEW · NOT FOR SALE" (mobile: "CONCEPT PREVIEW"), "$69 CAD · illustrative price", Finish (Brushed, Polished), Size (S/M, M/L, L/XL with stock states), an "Add to bag" button, bracketed service lines, five accordions, "Wear it with" cards with prices, a placeholder gallery with four views (Front, Side, Macro, On wrist) | The badge is the designer's disclaimer on a **mock of the real product page**. It isn't a designed "concept state". Everything commercial on it is sample content. |
| `02-design-spec.md` §6 | Describes the real product page only. No concept state. | No spec for a concept page exists. |
| `02-design-spec.md` §8 | "PDP: prelaunch: Not public (draft fixtures on a dev store only)" | A public concept page is a **change to the approved design**. Under D-21 it needs the owner's approval and a decision entry. The owner's request is the reason to make one. |
| D-05, `02` §4.3 | Concept cards: Concept badge, no price, no product link, no Product schema. Prelaunch creates no products on the live store. | A concept page keeps all of this, except that the card gains a link (to a page, not a product). |
| AGENTS.md | No fake prices, no purchasable concept products, no preorders | **Conflict:** the canvas "illustrative price" is a made-up price. **Recommendation: no price on a concept page**, in any form (§7 decision 2). |
| D-52, D-70, D-71 | Renders go live only as labelled concept renders, with a visible "Concept render" chip; alt text starts "Concept render:"; never product media | Every gallery image carries the chip. Renders live in Files, not on a product. |

So the concept page takes the product page's **layout and type styles** from the canvas, the **badge** from the canvas, and **nothing commercial**. Every difference from the artboard is listed in §3.2 and §3.5. Under D-21 each one is a visible deviation, so the owner approves the list as a whole in §7 decision 9 before anything is built.

---

## 2 · How a concept page exists in Shopify

### 2.1 The three options

| | (a) Real products on `templates/product.concept.json` | (b) Pages on a concept page template | (c) Metaobjects with a metaobject template |
| --- | --- | --- | --- |
| URL | `/products/the-brockton-signet` | `/pages/the-brockton` | `/pages/concept/the-brockton` |
| Store records | 4 Active products published to the Online Store (2 exist as Drafts, 2 are new) | 4 new pages | 1 metaobject definition + 4 entries, with the Online Store capability on |
| Can it be bought? | **Yes, unless every route is closed** (below) | **No. A page has no variant, so there is nothing to add to a cart.** | No, same as pages |
| Price | A product must have one. `/products/{handle}.js`, `/products.json` and the product JSON-LD expose it even if the template hides it. Only the Brockton raw brass price is decided (D-44); the other seven variant prices aren't, so they would be invented or zero. | None exists | None exists |
| Where else it shows | `/collections/all`, every automated collection it matches, search, predictive search, product recommendations, the sitemap, and any channel it's published to | Site search and predictive search as a *page* result (no price), and the sitemap | The sitemap |
| URL continuity at launch | Best: the URL never changes | One 301 per page, `/pages/…` → `/products/…` | One 301 per entry |
| Effect on D-39 / D-72 | Publishing the two products meets the condition for the seven D-39 redirects ("only once both jewelry products are published"), so pipe URLs would start redirecting to pages where nothing is for sale | None. The Draft products and the held redirects stay as they are. | None |
| Effect on D-05 | Reverses "prelaunch creates no products on the live store" | None | None |
| Structured data | Must stop `{{ product \| structured_data }}` printing an `Offer` | No Product data to suppress | No Product data to suppress |
| Theme work | New template, plus a concept mode through `sections/main-product.liquid` (hide price, picker, buy buttons, sticky bar, JSON-LD, recommendations), each a `PB:` edit to a Dawn file | New `pb-concept` section and template; reuses `section-pb-product.css`; **no Dawn file edited** | Same section, plus a metaobject template |
| Store changes | Product edits, inventory, publication, search and feed exclusions | 4 pages; optional page metafields | A definition, 4 entries, publish settings |
| Effort | Highest, and the risk never fully closes | Lowest | Middle; more set-up than four pages justify |

**Why (a) can't be made safe enough.** Hiding the button in a template doesn't remove the purchase path. A published product can still be reached by:

- a cart permalink (`/cart/{variant_id}:1`) or a POST to `/cart/add` with the variant ID, which anyone can read from `/products/{handle}.js`;
- quick add or a card on any collection grid, search result or recommendation block, all of which use the *other* templates;
- any sales channel the product is published to (Whatnot, Inbox, Facebook & Instagram and Concierge are installed, G-23);
- Shopify's own product feeds and the JSON endpoints, which carry the price and availability.

Each route can be closed (stock at zero with "continue selling" off, Online Store publication only, the `seo.hidden` metafield to keep it out of search engines, the sitemap and store search, collection rules), but those are separate controls that must all stay right on a live store, and a "sold out" product with a price still reads as a product. It also puts a price in public data for pieces whose prices aren't set. Shopify's "Unlisted" product status doesn't help either: it hides a product from search, collections and the sitemap, but Shopify's documentation says an unlisted product still behaves like an active one in the cart and checkout.

### 2.2 Recommendation: (b) pages, for all four pieces

- Nothing can be bought, by construction rather than by configuration.
- It keeps D-05, D-39 and D-72 intact and leaves the two Draft products untouched until they have facts.
- One code path for all four pieces. A hybrid (products for the Brockton and the Bellwoods, pages for the other two) doubles the build and the QA for no visitor benefit.
- It follows the repo's pattern for content pages (`templates/page.our-story.json`, `page.why-brass.json`).

The cost is one redirect per piece at the transactional launch (§5.3). That is small, and redirects from pages to products are routine.

**Every buy route, and why it is closed under (b).** Each row is tested in §6.

| Route | Why it is closed |
| --- | --- |
| Button or form on the page | The section prints no product form, no variant ID and no link to the cart or checkout |
| Cart permalink or `/cart/add` | A page has no variant. The two Draft products have variants, but a Draft product can't be added to a cart and has no storefront URL |
| Other sales channels, Shop app, product feeds | These carry products, not pages. The two Drafts are published to no channel (launch log, 2026-11-30) and stay that way |
| Collections, quick add, recommendations | A page can't be in a collection or a recommendation |
| Search and predictive search | They return the page as a page result, with no price and no add button |
| Structured data, Open Graph | No `Product` or `Offer` data, no price tags (§2.5) |

**The plan creates, publishes or edits no product.** If a later step ever needs one of the Drafts changed, that is a separate change with its own approval.

### 2.3 Where each page's content lives

| | (b1) One template per piece: `page.concept-junction.json` etc., content in section settings | (b2) One template `page.concept.json`, content in page metafields |
| --- | --- | --- |
| Store changes | 4 pages | 4 pages + about 4 page metafield definitions |
| Copy review | In git, like the other content pages | In Admin; logged in a change file |
| Changing copy after the theme is live | A new unpublished theme copy and a publish by the owner, or the owner edits it in the theme editor | A logged store change; no theme publish |
| Fits the repo today | Yes | New pattern for pages |

**Recommendation: (b1).** Four pieces, a short life, and copy that changes rarely don't justify new definitions. If the owner expects to edit this copy often, choose (b2) (§7 decision 7).

### 2.4 Proposed handles

| Piece | Concept page | Later product URL |
| --- | --- | --- |
| The Junction | `/pages/the-junction` | not created yet |
| The Bellwoods | `/pages/the-bellwoods` | `/products/the-bellwoods-pendant` (D-39) |
| The Brockton | `/pages/the-brockton` | `/products/the-brockton-signet` (D-39) |
| The Lansdowne | `/pages/the-lansdowne` | not created yet |

Before creating them, check that no page or redirect already uses these paths (the four old `/products/the-brockton…` redirects were product paths, not page paths, and were deleted under D-72).

### 2.5 SEO

| Question | Recommendation | Why |
| --- | --- | --- |
| Index or noindex? | **Index The Brockton and The Bellwoods. Keep The Junction and The Lansdowne noindexed** (`seo.hidden`) until they have more than one sentence (§7 decision 6) | The pages are honest about what they are. After the coming-soon launch the old Brockton and Bellwoods pipe URLs return 404 (D-72), so those two names have no live page. The other two pages hold a render, a name and one sentence, which is thin content. `seo.hidden` also keeps a page out of the sitemap and out of store search; the homepage card still links to it. |
| Title and description | "The Brockton: signet ring concept \| Parkdale Brass"; a description that says it's in development and not yet for sale | Sets the right expectation in the search result |
| JSON-LD | **No `Product` data.** `BreadcrumbList` (from `snippets/pb-breadcrumbs.liquid`) and whatever the page layout already prints. | A `Product` without an `Offer` earns no product result and describes something that doesn't exist yet. D-05 already rules it out for concept cards. |
| Open Graph | `og:type` stays `website` (what `snippets/meta-tags.liquid` prints for a page). **No render as the share image:** the page uses the store's default social image, or none | Not `product`, and no price tags. The "Concept render" chip is drawn by the page, not in the image file, so a render shared on its own would carry no label (D-70) |
| Sitemap | Published pages are included automatically, unless `seo.hidden` is set | Wanted, if indexed |
| Old pipe URLs | Stay 404 (D-72). They do **not** redirect to concept pages. | Not reopening D-72; the D-39 redirects wait for the real products. |

---

## 3 · Page anatomy

### 3.1 Layout, mapped to the theme

The page reuses the Archive product layout (`02` §6.1: gallery 7fr, info 5fr, gap 72, sticky info column; mobile slider with a counter). A new section `sections/pb-concept.liquid` prints the same class names that `assets/section-pb-product.css` already styles, so the two pages can't drift apart.

| Part | On the concept page | Built from |
| --- | --- | --- |
| Breadcrumb | Home / The Junction. No category level while the collections are empty (§5.2). Above the columns on desktop, under the gallery on mobile, as on the product page. | `snippets/pb-breadcrumbs.liquid` (the generic one; `pb-product-breadcrumbs` needs a product) |
| Gallery | Thumbnail column and double-framed main image on desktop, swipe slider with "1 / n" on mobile. Every image carries the "Concept render" chip. No zoom button unless the renders are large enough to be worth zooming (decide at build). | New markup in `pb-concept`, the gallery classes from `section-pb-product.css`, the chip from `.pb-image-label` in `assets/pb-theme.css` (D-71). Image blocks with `image_picker` (Files), a view label and alt text. |
| Badge | "CONCEPT PREVIEW · NOT FOR SALE" at the top of the info column; "CONCEPT PREVIEW" on mobile over the gallery, as drawn. Desktop, as measured on the canvas: gold 1px border, transparent, Inter 600 10px, 0.24em, padding 4×8, the same shape as the card's Concept badge (`02` §2.2). Mobile, as measured: 9px, 0.22em, padding 3×7, top-left over the gallery. | New string under `pb.concept.*` in `locales/en.default.json` |
| Eyebrow | The category: "BRACELETS" (The Junction, as on the canvas), "NECKLACES" (The Bellwoods), "RINGS" (The Brockton and The Lansdowne; the canvas groups the band with the rings, and D-41 calls them the ring concepts). No "No. 01" (the spec allows numbering only if the owner adopts it). | Section setting |
| Name | H1, caps, 54 [40], as §6.2 item 2 | `page.title` |
| Price | **None.** No element, no "illustrative" note, no "price to be announced". | Not rendered |
| Descriptor and short text | The descriptor ("Signet ring") and one or two approved sentences (§4) | Section settings; escaped |
| Ornament divider | As §6.2 item 5 | `pb-divider pb-divider--flex` |
| "What's decided" | A short definition list of the approved lines for that piece (§3.3). Hidden when empty. | `pb-specs` styles from the product page |
| "Still to come" line | One fixed sentence: "Concept in development. Design, finishes and details may change before release." (adapted from the approved homepage note, without "prices") | `pb.concept.*` string |
| Launch-list form | Label, email field, "Notify me" button, the CASL consent line, success and error messages. Tags the subscriber with the piece (§3.4). | The form from `sections/pb-newsletter.liquid`, moved into a shared snippet so the homepage and the concept pages use one implementation |
| Size guide link (Brockton and Lansdowne only) | A text link to `/pages/size-guide`, only if the size guide's live copy is useful before sizes are confirmed (check E-19's text first) | Section setting, off by default |
| Other concepts | "More from the first collection": the other three pieces as concept cards (Concept badge, render, name, descriptor, link). Replaces "Wear it with". | Extract the card markup in `sections/pb-featured.liquid` (lines 73 to 130) into a snippet both sections render |
| Footer signup | None. The form is already on the page, so the template has no second newsletter section. | Template order |

### 3.2 What is not on the page

| Hidden | Why |
| --- | --- |
| Price, compare-at, "illustrative price" | No fake prices |
| Finish and Size pickers, stock states ("In stock", "Sold out") | No variants exist; stock states would be fake scarcity |
| Add to bag, dynamic checkout, the mobile sticky add-to-bag bar, the cart status line | Nothing is for sale |
| Service lines (shipping, returns) | They describe an order; there is none |
| The five accordions (Description, Materials & finish, Dimensions & fit, Care, Shipping & returns) | Those facts aren't decided. Empty rows are hidden on the product page too. |
| Reviews and ratings | D-13: none until genuine reviews exist; pipe reviews are never reused |
| "Wear it with" product recommendations | No products |
| Bracketed placeholders | Brackets are for previews. On a live page a missing fact is simply left out. |
| "Limited", "first run of 60", "be first", countdowns | Scarcity and preorder pressure. The first-run sizes in D-44 are planning figures, not copy. |

### 3.3 What is decided for each piece

"Show" means the line can appear once the owner approves it for the concept page (§7 decision 4). These are the owner's **plans** (D-44), with no supplier chosen yet, so the page words them as plans. Nothing else is shown.

**The Brockton**

| Field | Value | Source | Show? |
| --- | --- | --- | --- |
| Name, type | The Brockton, signet ring | D-39, D-41 | Yes |
| Name origin | Brockton Village, Toronto | D-39 | Yes |
| Finishes | Raw brass and chrome (plated) | D-44 | Yes, as "Planned finishes" |
| Sizes | Whole US/CA sizes 5 to 13, no half sizes | D-44 | Yes, as "Planned sizes" |
| Market | Canada only at launch | D-44, D-53 | Yes |
| Price | Raw brass CAD 150; chrome not set | D-44 | **No** (recommended; decision 2) |
| Exchange terms, engraving | One free size exchange in 30 days; no engraving at launch | D-44 | No: order terms belong on the product page |
| First run | About 60 | D-44 | No: scarcity |
| Alloy, dimensions, weight, face shape, care, patina, origin, safety tests | Not known | fact sheet "Needed" | No |

**The Bellwoods**

| Field | Value | Source | Show? |
| --- | --- | --- | --- |
| Name, type | The Bellwoods, pendant | D-39, D-41 | Yes |
| Name origin | Trinity Bellwoods, Toronto | D-39 | Yes |
| Finishes | Raw brass and chrome (plated); the chrome version on a chrome-plated chain | D-44 | Yes, as "Planned finishes" |
| Chain | 20 in / 50.8 cm with a ring at 18 in / 45.7 cm, lobster clasp | D-44 | Yes, as "Planned chain" |
| Market | Canada only at launch | D-44 | Yes |
| Price | Not set (CAD 125 is a quote target only) | D-44 | No |
| Pendant size, alloy, care, origin, safety tests | Not known | fact sheet "Needed" | No |

**The Junction** and **The Lansdowne**

| Field | Value | Source | Show? |
| --- | --- | --- | --- |
| Name, type | The Junction, open cuff / The Lansdowne, textured band | D-41 | Yes |
| Name origin | Not recorded. "The {Place}" naming is recorded (D-39), but no decision names the place for either piece. | none | Only after the owner confirms it |
| Everything else | Nothing is decided. No fact sheet, no product record. | none | No |

The canvas text for The Junction ("softened edges and a brushed surface", Brushed and Polished finishes, S/M to L/XL sizes) is sample content and **isn't used**. These two pages will be thin: render, name, descriptor, one sentence and the form (§7 decision 1).

### 3.4 The launch-list form

Checked against the theme: `pb-newsletter` uses Shopify's own customer form (`{% form 'customer' %}`) with a hidden `contact[tags]` field set to `newsletter`. No app is involved.

- `contact[tags]` takes a comma-separated list. The concept form sends `newsletter, interest-the-brockton` (one tag per piece). Tags are visible only in Admin.
- The form creates a customer subscribed to email marketing. **Not verified, and tested first (phase 2, before the form is built around it):** whether the piece tag is added when the email already belongs to a customer. Shopify's documentation doesn't say. It matters, because people who joined on the homepage are the likeliest visitors. If the tag isn't added, the form still subscribes people but the per-piece counts cover new subscribers only; the owner is told, and decides whether that is enough.
- Klaviyo is still installed until the E-18 clean-up (D-73). New subscribers reach it as they do from the homepage form today. This plan adds no flow and sends no email.
- The consent line is the approved CASL text (D-70), unchanged, with the privacy-policy link. Same validation, error and success messages as the homepage form.
- **Optional, Brockton and Lansdowne (§7 decision 5):** a "Your ring size (optional)" select that adds a tag such as `size-9`. The Brockton fact sheet says to replace the estimated size split with launch-list data, and this is how to get it. It needs a few lines of script to combine tags (without script, only the piece tag is sent), and one line in the privacy policy saying what is collected. The new privacy policy is held until the E-18 clean-up (D-73), so the size field waits for it. Recommended as a follow-up, not in the first build.
- No new app, tracker or vendor. The legacy list still isn't emailed about jewelry (D-53).

### 3.5 Gallery renders

**What exists:** one render per piece (`pb-standin-concept-junction.jpg`, `-bellwoods`, `-brockton`, `-lansdowne`), each a front three-quarter view on a dark ground, already in Shopify Files (E-16) and on the homepage cards. Eight more renders exist (hero, editorial, material macro, finishes, story, care), but none is a view of a single piece.

**What's needed:** two more views per piece, so each gallery has three.

| View | Label on the thumbnail | Notes |
| --- | --- | --- |
| Front / three-quarter | Front | Exists |
| Side or profile | Side | New. For the cuff, the opening; for the pendant, on its chain |
| Close detail | Detail | New. A crop-level view of the surface |
| On body ("On wrist" on the canvas) | not made | D-52 allows no people in renders. Three views, not four. |

- **How:** the same Blender Cycles scenes as the first set. **Risk:** the scene files are in a session scratch folder (`…/scratchpad/render/scenes/`), not in the repo, and can be cleared. Move them somewhere durable before this work starts, or the pieces must be remodelled and won't match the existing renders.
- **Where renders may be set:** D-52 lists three templates (`index.json`, `page.our-story.json`, `page.why-brass.json`), and D-70 lets renders go live for the coming-soon period only. The four concept templates extend that list, so the new decision entry must say so (§7 decision 9).
- **Labelling (D-52, D-70, D-71):** files named `pb-standin-concept-{piece}-{view}.jpg`, uploaded to Files, never attached to a product; alt text starts "Concept render:" and states no material, finish, size or care fact; the "Concept render" chip is visible on every image, including the mobile slider and any zoom view.
- **Raw brass only.** A chrome render would show an appearance nobody has seen on a sample.
- A render shows a shape. The owner should look at each new view and confirm it doesn't promise a detail (a face shape, a texture pattern) they don't intend to make.
- All of these are deleted or replaced before the transactional launch (D-52 launch gate).

---

## 4 · Copy

- **Who writes it:** the agent drafts; the owner approves each line before it goes live. Approved copy is recorded in `04-content-and-data.md` §1, as the rest of the copy deck is.
- **Rules (`04` §1):** Canadian English, "jewelry", short and direct. Banned phrases: "elevate your style", "affordable luxury", "meticulously crafted", "timeless elegance". Banned claims unless proven for that piece: handmade, Canadian-made, solid brass, hypoallergenic, nickel-free, lead-free, sustainable, lifetime, tarnish-proof, waterproof, skin-safe.
- **Also:** no mention of the pipes (D-44, D-53). The chrome finish makes no nickel or allergy claim (D-44). No price, date or quantity, and no promise that a piece will be released.

**Drafts for owner approval** (not approved; built only from §3.3):

| Piece | Descriptor | Short text (draft) |
| --- | --- | --- |
| The Brockton | Signet ring | A signet ring named for Brockton Village in Toronto. Planned in raw brass and in chrome, in whole sizes 5 to 13. |
| The Bellwoods | Pendant | A pendant named for Trinity Bellwoods in Toronto. Planned in raw brass and in chrome, on a 20-inch chain that can also be worn at 18 inches. |
| The Junction | Open cuff | An open cuff, in development for the first Parkdale Brass jewelry collection. |
| The Lansdowne | Textured band | A textured band, in development for the first Parkdale Brass jewelry collection. |

**Shared strings (drafts):**

| Where | Draft |
| --- | --- |
| Badge | Concept preview · not for sale |
| Status line | Concept in development. Design, finishes and details may change before release. |
| Form heading | Get launch-list news about The Brockton. |
| Form button | Notify me |
| Other concepts heading | More from the first collection |
| Meta description | The Brockton is a signet ring concept in development at Parkdale Brass. It isn't for sale. Join the launch list for news about it. |

---

## 5 · Homepage, navigation and the hand-over at launch

### 5.1 Homepage cards

- Set each concept block's `link` in `templates/index.json` to its page (`shopify://pages/the-brockton`). `pb-featured` already supports an optional link and already refuses any link containing `/products/`, so no section change is needed for the link itself.
- The card stays as approved: Concept badge, "Concept render" chip, no price. With a link, the name becomes the link and the whole card is clickable (existing `pb-concept--link` behaviour); check hover and focus states against `02` §2.2.
- `docs/redesign/index.live.json` (the transactional homepage) isn't changed.
- This amends D-05 and `02` §4.3 ("no product link"): the card links to a concept page, still never to a product. Record it in the decision entry.

### 5.2 Shop menu and collections

- **No menu change.** Shop stays as it is, with its "Nothing here yet." empty collections, noindexed (D-72).
- Concept pages aren't added to collections (pages can't be) and aren't listed in the Shop menu. Recommended: leave the empty state alone. Pointing it at the concepts would be a second visible change to an approved page; raise it only if the owner asks.
- Site search and predictive search will return the concept pages as page results. Check that they show no price and read correctly (§6 QA).

### 5.3 At the transactional launch

Per piece, on the day its real product is published (inside the `phase-5-brief.md` launch, with the owner present):

1. Publish the real product at its permanent URL (`/products/the-brockton-signet`, `/products/the-bellwoods-pendant`; D-39) on `templates/product.json`.
2. Unpublish the concept page (hidden, never deleted; a Shopify redirect only works once the old path stops resolving).
3. Check that the product URL returns 200, then create a 301 from `/pages/the-brockton` to `/products/the-brockton-signet`. Never create it earlier: a redirect to a Draft product ends on a 404. Add these rows to the redirect inventory next to the D-39 rows in `changes/E-09-redirects.csv`; they don't change those rows, which still wait for both products (D-72).
4. Switch the homepage to collection mode (`index.live.json`), which removes the concept cards.
5. Remove the concept renders from every template and delete the files, with the owner told first (D-52 launch gate).
6. Keep the `interest-*` customer tags: they say who to tell. Any email to them is the owner's call and is announced first (AGENTS.md).

A piece that isn't ready at that launch (likely The Junction and The Lansdowne) either keeps its concept page, relabelled if needed, or is unpublished with no redirect until it has a product. The owner chooses then. A concept page that outlives the launch still needs real photography or the D-70 exception extended; note this in the launch gates.

---

## 6 · Work breakdown

Theme work happens on the session branch and on a **new unpublished copy** of the theme: once the coming-soon launch is done, `196453663042` is live and is never pushed to. Before the copy is made, pull the live theme's `config/settings_data.json` and JSON templates and compare them with git, so that anything the owner changed in the theme editor is merged, not overwritten. The store had 19 of 20 theme slots in use on 2026-11-30, so the copy takes the last one. Each store change follows the `phase-3-brief.md` §2 protocol (propose in `changes/E-xx.md`, back up, apply hidden, verify, record in `owner-inputs.md` E) under the D-28 standing approval.

| Phase | Work | Acceptance check | Rough effort |
| --- | --- | --- | --- |
| **0 · Decisions** | Owner answers §7. Record a decision entry (new D-number) that approves the concept page as a design addition (D-21) and amends D-05 and `02` §8. Add `02` §6.6 "Concept page" and the `03` mapping rows. Add owner-inputs rows for the copy and render approvals. | The entry exists; the spec describes the page well enough to build without this file | 0.5 day |
| **1 · Renders** | Preserve the scene files. Render 2 new views × 4 pieces. Owner reviews them. | 8 new files, named and labelled per §3.5; owner approval recorded | 1 to 1.5 days |
| **2 · Theme build** | `sections/pb-concept.liquid`; `templates/page.concept-*.json` × 4; shared snippets for the signup form and the concept card (refactors of `pb-newsletter` and `pb-featured`, with no visible change to the homepage); `pb.concept.*` strings; CSS added to `section-pb-product.css` or a small `section-pb-concept.css`. No Dawn file edited; if one must be, `PB:` markers and a CHANGELOG row. | `shopify theme check` clean; the homepage renders pixel-identical before and after the refactor; the existing regression tests pass | 2 to 3 days |
| **3 · Store set-up (unlinked, noindexed)** | New change file: upload 8 renders to Files; create 4 pages with template suffixes set through the Admin API (as E-03 did) and `seo.hidden` = 1. A hidden page returns 404 on a theme preview too, so the pages must be **published** to be tested, as the content pages were (E-19). Until the new theme is live they show on the live theme's default page template, so each body is one honest line ("This piece is a concept in development. It isn't for sale."). The owner is told before they are published. | Pages return 200, are noindexed, aren't in the sitemap or store search, and nothing on the live site links to them | 0.5 day |
| **4 · QA on the unpublished theme** | The list below; results in `qa-results.md` | Every line passes or is listed as an open issue | 1 day |
| **5 · Go live** | Tell the owner first. Owner publishes the new theme copy (the agent never publishes); the homepage card links ship in that copy. Then the agent removes `seo.hidden` from the pages the owner chose to index (decision 6). Smoke test. Submit nothing to Search Console beyond the normal sitemap. | Live pages match the preview; rollback is the previous theme (`196453663042`), `seo.hidden` set again, and the 4 pages hidden (never deleted) | 0.5 day, owner present |
| **6 · Follow-up (optional)** | Ring-size select on the form; a monthly count of `interest-*` tags for the owner | Size tags arrive on test sign-ups | 0.5 day |

Total: about 6 to 7 working days, plus the owner's review time.

**Order matters in phase 5:** the theme goes live before `seo.hidden` is removed, and the card links ship with the theme. Between phases 3 and 5 the pages exist on the live theme as a title and one line, unlinked and noindexed. If the owner would rather not have that, the alternative is to keep the pages hidden and publish them only for the QA session and at go-live.

### QA list (phase 4)

**No way to buy**

- No `form[action*="/cart/add"]`, no `name="id"` input, no `product-form`, no sticky bar, no dynamic checkout button in the page source of any concept page.
- No price, currency code or "$" anywhere on the page, in the JSON-LD, or in the Open Graph tags. No render is the `og:image`.
- No Product, Offer, AggregateRating or Review in the structured data (Rich Results Test and the Schema.org validator).
- `/products/the-brockton-signet` and `/products/the-bellwoods-pendant` still return 404, and `/products.json` lists no jewelry.
- Admin read-back: both products are still Draft, published to no sales channel, and unchanged since the last backup. No new product exists.
- Cart permalink and `/cart/add` with each Draft variant ID (read from Admin): nothing is added, and `/cart.js` shows 0 items.
- `/collections/all` and the Shop collections still show the empty state. Search and predictive search for each name return the page, with no price and no quick add.
- No concept page links to `/cart` or `/checkout`, and the bag stays empty after visiting all four.
- No redirect was created or changed: the redirect list matches the last backup, and the 7 D-39 rows are still not live.

**Honesty**

- Every gallery image shows the "Concept render" chip at every width, in the slider and in any zoom view. Every alt text starts "Concept render:" and states no fact.
- The badge is visible without scrolling at 390 and 1440.
- No bracketed placeholder, banned phrase or banned claim (grep the rendered pages against `04` §1). No scarcity, date, quantity, discount, preorder or "reserve" wording; no review or rating.
- Every sentence on the page traces to a row in §3.3 or an approved line in §4.

**Form**

- A new email subscribes, gets `newsletter` and the piece tag, and sees the success message. An existing email: record what happens to the tag.
- An invalid email shows the error with focus on it; the consent line and privacy link are present; the form works with scripts off.
- The homepage form still works after the snippet refactor.

**Design, accessibility, performance**

- Widths 320, 390, 750, 960, 1024 and 1440: no horizontal scroll; layout matches `02` §6.1 for the gallery and info column.
- One H1; headings in order; the gallery is keyboard-operable with visible focus and labelled thumbnails ("Front view"); the badge and chip text meet contrast; `prefers-reduced-motion` respected; a screen-reader pass on one page.
- `05-qa-checklist.md` sections that apply to content pages; Lighthouse on one concept page, with the first gallery image prioritized and the rest lazy.
- Homepage: the four cards link to the right pages; card hover and focus match the spec; nothing else moved.

**Not tested by this plan:** deliverability of any later email to the tagged subscribers, and behaviour on the transactional theme (covered in `phase-5-brief.md` when §5.3 runs).

---

## 7 · Decisions for the owner

| # | Decision | Recommendation |
| --- | --- | --- |
| 1 | Pages for all four pieces, or only the Brockton and the Bellwoods for now? | All four, as asked. Accept that The Junction and The Lansdowne pages are short until something is decided about them. If either piece may never be made, leave it as a card only. |
| 2 | Show any price? The canvas shows "$69 CAD · illustrative price". | **No price on any concept page**, including the Brockton's decided CAD 150. A made-up price breaks the no-fake-prices rule, and a real one beside no buy button reads as a preorder and may change after the supplier quote. |
| 3 | Pages, products or metaobjects? | Pages (§2.2). Nothing can be bought, and the Draft products and held redirects stay untouched. |
| 4 | Which planned details may appear (finishes, sizes 5 to 13, chain length, Canada only)? Are the name origins for The Junction and The Lansdowne confirmed? | Show the "Yes" rows in §3.3, worded as plans, after you approve each line. Confirm or leave out the two name origins. |
| 5 | Ask for ring size on the Brockton and Lansdowne forms? | Yes, optional, as a follow-up. It replaces the estimated size split in D-44 with real interest. |
| 6 | Let search engines index the concept pages? | Yes for The Brockton and The Bellwoods, with titles that say "concept" and no Product data. Keep The Junction and The Lansdowne noindexed until they have more than one sentence. |
| 7 | Copy in the theme (in git; a theme publish or a theme-editor edit to change) or in page metafields (editable in Admin)? | In the theme, like the other content pages. Choose metafields if you expect to change this copy often. |
| 8 | Approve the draft copy in §4 and the two new render views per piece (three views, raw brass only, no on-body view)? | Approve or edit the copy line by line; review the renders when they're made. |
| 9 | Approve the concept page as an addition to the approved design (D-21)? It needs a new decision entry that amends D-05 and `02` §4.3 (the card links to a page, never a product), `02` §8 (prelaunch PDP "Not public") and D-52 (renders may be set in the four concept templates), and that lists what is dropped from the canvas artboard (§3.2, and the on-body view in §3.5). | Approve. Without it the build can't start. |
