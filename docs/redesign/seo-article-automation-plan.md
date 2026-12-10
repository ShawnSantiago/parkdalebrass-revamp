# SEO article automation plan (2026-12-10)

For the owner. You asked on 2026-12-10: "Now lets ideate and create a plan for SEO article creation automation." This is that plan.

**Status: proposed.** Nothing has been built. No store, theme, n8n or git change was made to write it. The decisions you need to make are in §8, each with a recommendation. Once you answer, the agent records them in [`decisions.md`](decisions.md) and [`owner-inputs.md`](owner-inputs.md).

**Evidence used:** [`search-traffic.md`](search-traffic.md), [`url-inventory.csv`](url-inventory.csv), the Search Console exports in [`backup/2026-11-27/search/`](backup/2026-11-27/search/search-console-16m/), [`04-content-and-data.md`](04-content-and-data.md) §1 and §5, [`policies/requirements.md`](policies/requirements.md), the decisions (especially D-11, D-16, D-28, D-36, D-44, D-53, D-69, D-72 and D-74), and a read of the 30 journal articles in Shopify Admin on 2026-12-10. The research brief and three candidate designs behind this plan were working notes and aren't in the repo.

**Confidence:** Google's own guidance pages couldn't be fetched from this environment (`developers.google.com` is blocked). Everything this plan says about Google's policies comes from model knowledge and search-result snippets. It is marked **[unverified]** and is checked before the build (§8, decision 12).

---

## 1. Short version

**What the data says.** Your search asset is about 15 informational questions about brass: does it tarnish, does it turn skin green, is it waterproof, what is gold-plated brass. The articles rank on page 1 but win only 0.1 to 0.5% of clicks, and every one of them has lost position over the last 3 months. The journal was published as a batch of 30 articles in 8 days, with 5 near-identical tarnish posts and 5 near-identical cleaning posts, and none has an SEO title, meta description, excerpt or image alt text. That is the pattern Google's scaled-content spam policy targets [unverified].

**So the gain is in fixing, not in volume.** The data supports about **13 rewrites of existing articles and 3 to 6 new ones**, then maintenance. It doesn't support a stream of new posts. An automation that produced 4 new articles a week would repeat the April 2025 batch and put the whole domain at risk.

**What we'd build:** a review-first rewrite pipeline that runs inside the tools the project already has.

- **Claude Code sessions** research, draft and check one article at a time. They follow the repo's rules and use the Shopify connector the project already uses.
- **A rule checker** (one Python script, no new dependency) fails any draft that contains a banned phrase or claim, a "gold" wording near our products, a mention of the old product line, a price, a broken structure or a duplicate topic. It runs in the session and in the repo's existing CI.
- **A separate review session** lists every factual claim in the draft with its source, so you see the claims before you read the prose.
- **Shopify hidden drafts** are the preview. Nothing becomes public until you say "publish" for that article.
- **Monthly reports** from your Search Console export, plus an internal-link and metadata check.

**What it won't do:** publish on its own, invent product facts, write about nickel or safety, generate images, add tools or vendors, or delete anything.

**Cost:**
- No new bill, app, API key or vendor. Sessions draw on the existing Claude plan.
- At API prices that would be about **USD 3 per article** (range 2 to 8) and **USD 15 to 40 a month** at 3 to 4 pieces a month [estimate].
- **Your time is the real cost:** about 3 to 4 hours of decisions and set-up, then **30 to 60 minutes per article** to review and approve, and about 15 minutes a month for the Search Console export.

**First results:**

| When | What |
| --- | --- |
| Week of 14 December | You answer the §8 decisions |
| Mid-December to early January | Build the checker, facts register and topic queue; test the hidden-draft path once (§6) |
| Mid-January 2027 | SEO titles, meta descriptions, excerpts and alt text on 13 existing articles go live (no body changes) |
| Late January | The first article, "Does brass rust?", reaches you as a hidden draft |
| February to May | About 3 pieces a month, the biggest clusters first (§4) |
| 3 to 6 weeks after each change | First movement in click-through rate visible in Search Console |
| **Mid-April 2027** | **90-day review:** continue, slow down or stop (§6.3) |

---

## 2. Ideas considered

### 2.1 The three designs

Three designs were written up and scored. Scores run from 1 to 5, and **5 is always best** (for risk, effort and cost, 5 means the least).

| Criterion | A. Editorial pull requests | B. n8n operations pipeline | C. Quality-first, human-written |
| --- | :---: | :---: | :---: |
| How it works | A scheduled Claude Code session drafts an article as files in the repo; CI checks and a second review session check it; the owner approves it as a GitHub pull request; it goes to Shopify as a hidden draft, then live on a second approval | n8n on the agency's shared instance picks topics from the Search Console API, drafts with the Claude API, checks, stages a hidden Shopify draft and emails the owner Approve / Change / Reject | The agent does research briefs, checks, metadata and monitoring; a named person writes every article; the owner publishes |
| Fit with the hard rules | 5 | 3: new tool, 4 new credentials, a Shopify custom app, rules synced to a second place | 5 |
| Risk under Google's spam policies | 4: AI drafts, but low volume and reviewed | 3: AI drafts with the most automation | 5: human-written |
| Owner effort | 3: GitHub reviews, 30 to 60 min per article | 4: one email per article, 15 to 30 min | 2: someone has to write, 3 to 6 hours per article |
| Build effort | 3: about 4 to 5 agent days | 2: about 7 to 10 days plus credentials | 4: about 3 to 4 agent days |
| Running cost | 4: about USD 12 to 40 a month on the existing plan | 4: about USD 6 to 20 a month in API billing, plus agency maintenance | 3: small model cost, but a writer at about CAD 150 to 600 per article [assumption] unless you write |
| Audit trail and rollback | 5: every change has a commit and a backup | 3: data tables and an optional log | 4 |
| Expected SEO impact for a small new jewelry brand | 4 | 3 | 4: strongest per article, but slow and dependent on a writer |
| **Total (of 35)** | **28** | **22** | **27** |

**Two facts found while checking design A change how it can work:**

1. **The repo is public** (checked 2026-12-10). A draft committed before your approval is readable by anyone, can be indexed as a duplicate of the store article, and stays in git history even if you reject it.
2. **The agent pushes and opens pull requests with your own GitHub account.** GitHub doesn't let an account approve its own pull request, and a review from that account can't show whether you or the agent clicked. So a "the owner approves the PR" gate can't be enforced on GitHub.

**Recommendation: design A's core, adapted, with the best of B and C.**

- **From A:** the rule checker, the facts register, the independent claim review, backups before every write, preview on a hidden copy for rewrites, and a repo record of everything that goes live.
- **Changed from A:** drafts stay out of the public repo until they are live. The preview and review happen on the **Shopify hidden draft** plus a review pack sent to you, and **your approval is given in the Claude chat**, which is how every store change has been approved so far. The repo gets the final article, its claims table and its backup **after** it goes live, when it is public anyway.
- **From C:** fix what already ranks first (metadata, then rewrites); a firm volume cap; one URL per search question; questions in each brief that only you can answer; quality metrics instead of output metrics; untouched control articles; a stop rule.
- **From B:** a set of about 25 deliberately bad test drafts the checker must catch; a body fingerprint so what goes live is exactly what you approved; a cap on revision rounds; silence never counts as approval; a single switch to pause everything; refresh limits (no "freshening" dates).
- **Not taken from B:** n8n itself. It would need a Shopify custom app, an Anthropic key, Google access and a GitHub token on an instance shared with other clients, for about 20 pieces of work. It can be reconsidered later for Search Console monitoring only (§5).

### 2.2 Other ideas

| Idea | Verdict | Why |
| --- | --- | --- |
| Refresh and consolidate existing articles (E-07) | **Core of the plan** | Already approved (D-69). 15 articles merge into 7, removing the split that has up to 5 URLs competing for one question |
| SEO titles, meta descriptions, excerpts, alt text | **First step** | All 30 articles have none. Cheapest gain, reversible, no body claims change |
| Internal linking | **Yes, monthly report** | Links to Why Brass, Jewelry Care, the collections and the right canonical; never to merged handles, `/blogs/news` or legacy collections. Owner-inputs E-07 still lists internal links as open |
| FAQ structured data (FAQPage markup) | **No** | Google reportedly limited FAQ rich results to government and health sites in 2023 [unverified], and it needs a theme edit. Answer real questions in visible headings instead |
| Topic clusters around the four pieces | **Partly** | Rings have real demand ("brass ring turns finger green", "do brass rings tarnish": 11,890 impressions), so they become sections in the tarnish and skin-green articles with links to The Brockton, The Lansdowne and the Size Guide. The necklace article links The Bellwoods. The cuff has almost no search demand (459 impressions) |
| Size guide content ("how to find your ring size") | **Hold** | No search evidence, and it must not duplicate `/pages/size-guide`. Fit is still unverified (C-04) |
| Care content per finish | **Hold** | Waits on care confirmed on samples (C-05). General brass cleaning is in the plan, within the Jewelry Care limits |
| A "Raw brass vs Chrome" finishes explainer | **Hold** | Waits on coating and patina (C-03) and the supplier's PVD confirmation (D-74) |
| Neighbourhood-name stories (Brockton, Bellwoods, Junction, Lansdowne) | **Hold** | Good for first-hand voice, but needs your wording and sourced local history |
| Nickel, safety, toxicity, earrings | **Blocked** | Health and safety claims; no verified data (C-02). We sell no earrings |
| Search Console monitoring | **Yes, monthly from your export** | API access later, only if the 90-day review says continue |
| AI-generated images | **No** | No AI image may pass as a product or lifestyle photo (D-52, D-74) |
| Competitor scraping or SERP tools | **No** | New vendors, and the network blocks them |
| Many pages from a template (city pages, "best brass jewelry for X") | **No** | This is scaled content |

---

## 3. The recommended pipeline

### 3.1 Steps

| # | Step | Who or what | Inputs | Output | Store change? |
| --- | --- | --- | --- | --- | --- |
| 1 | **Monthly search review** | Scheduled Claude Code session, 3rd of each month. Stops and asks you if no new export is there | Your Search Console export, the cluster script, the URL inventory, the E-07 and E-09 maps, last month's review | A short report: what moved, which articles to refresh, new questions with no page; a proposed queue | No |
| 2 | **Queue approval (Gate 0)** | You | The proposed queue | The topics the agent may work on next, in order. Blocked topics stay blocked | No |
| 3 | **Brief** | Claude Code session | The topic and its queries; the live article and merge sources (read only, backed up first); the facts register; the rules | Search intent, the direct answer, an outline, allowed facts, claims that must not appear, an internal-link plan, and **questions for you** (what you have seen yourself) | No (read and backup only) |
| 4 | **Draft** | Claude Code session (Opus 5.5) | The brief and your answers, if any | Body, title, SEO title and description, excerpt, alt text, and a source for every factual sentence | No |
| 5 | **Rule check** | `check_articles.py`, run in the session | The draft | Pass, or a list of failures to fix. The session can't continue while it fails | No |
| 6 | **Independent claim review** | A separate Claude Code session with no access to the drafting conversation | The draft, the facts register, the rules | A claims table: each claim, its source, and a verdict (verified fact, general knowledge, unsupported, banned) | No |
| 7 | **Hidden draft** | Claude Code session, Shopify connector | The checked draft | A **hidden** article (`isPublished: false`). For a rewrite of a live article, a hidden preview copy with a temporary handle and no `journal` tag, so the live page doesn't change. Read back and logged in owner-inputs E | Yes, hidden only (D-28) |
| 8 | **Review pack to you (Gate 1)** | The session sends it in chat | The hidden draft | The claims table first, then the preview link, what was removed from the old article (for example "removed: 'brass is hypoallergenic'"), the check results and the body fingerprint. You reply **approve**, **change: …** or **reject**. At most 2 revision rounds. No reply means nothing happens | No |
| 9 | **Go live (Gate 2)** | You say **"publish &lt;handle&gt;"** in chat, or publish it yourself in Shopify Admin | Your approval | The session checks the fingerprint still matches, then publishes. For a rewrite: it copies the approved text onto the original URL, so backlinks and history stay, then hides the preview copy | **Yes, public**, only on your word |
| 10 | **Consolidation steps** (E-07 rewrites only) | Same session, one logged step at a time | The approved E-09 rows | Each merged article backed up and hidden (never deleted), then its 301 created and checked. The homepage pick moves at the material merge, through a theme PR (D-11) | Yes, approved in D-69; you're told at each step |
| 11 | **Record** | Same session | What went live | A commit to the repo with the published body, metadata, claims table and backups; CI runs the same checker on it; an owner-inputs E entry | No |
| 12 | **Monthly maintenance report** | Scheduled Claude Code session | A read of the journal articles | Broken or weak internal links, missing metadata, alt-text gaps, and proposed fixes. **It changes nothing in the store**; fixes go through steps 7 to 9 | No |
| 13 | **Result check** | Part of step 1 | The next exports | Each article's target queries at about 4 and 12 weeks against its baseline. A failing article goes back into the queue with a diagnosis | No |

**Running mode.** Steps 1 and 12 run on a schedule from the start, and they only read and report. Drafting (steps 3 to 8) starts **on demand**: you say "next article" in a session. Once the first 3 articles have gone through cleanly, a weekly scheduled drafting run can be switched on. It can only create hidden drafts. Publishing and consolidation (steps 9 and 10) always happen in a session where you are present.

### 3.2 Where things live

- **In the repo (public):** the rules, the checker and its tests, the facts register, the topic queue, the prompts, the monthly reports, and each article **after** it is live (`docs/redesign/content/journal/<handle>/`).
- **In Shopify (private until published):** drafts in progress, as hidden articles.
- **In chat:** your approvals, quoted in the owner-inputs E log with the date.

### 3.3 Guardrails mapped to each hard rule

| Hard rule | How the pipeline enforces it |
| --- | --- |
| **Never invent facts** (materials, finishes, dimensions, prices, care, origin, safety) | A **facts register** holds every brand, product and service fact, each with its source and status. Open inputs (C-02 alloy and nickel, C-03 coating and patina, C-04 fit, C-05 care, C-06 origin, the PVD confirmation) are listed as blocked, so the drafter can see what it may not say. Every sentence about our pieces, "our" or "we" must cite a verified register entry, or the check fails. General brass chemistry needs a stated source and goes through the independent review; you see the list. **No prices in articles**: product pages are the source |
| **No claims about nickel, hypoallergenic, tarnish-proof, waterproof, lifetime** (and the rest of the `04` §1 list: handmade, Canadian-made, solid brass, lead-free, skin-safe, sustainable) | Hard fail when the word appears in the same sentence as a product name, a finish, "our", "we" or "Parkdale Brass". The topics still need some of these words ("Is brass jewelry waterproof?"), so a general use goes to the review session, which looks for indirect claims ("These pieces… They are waterproof."). Nickel and safety topics are blocked in the queue, and the checker refuses a new handle or title about nickel, safety, toxicity or earrings |
| **No wording suggesting precious metal** (COMP-06) | Any "gold", "gold-tone", "gold-plated" or karat near our products or finishes fails. The gold-plated and brass-vs-gold articles must state that our finishes are Raw brass and Chrome |
| **Health** | Reassurances about skin ("harmless", "won't irritate", "safe for sensitive skin") fail. The approved line is "stop wearing if irritation develops" |
| **Banned phrases and voice** | The four `04` §1 phrases and the near-variants already in the journal ("unlock your style", "timeless appeal", "discover the appeal") fail. Spelling check: colour, neighbourhood, centre, grey, and always "jewelry" |
| **Never mention the old product line** | The legacy terms fail anywhere. Paragraphs carried over from merged articles are checked one by one |
| **No fake commerce or reviews** | Ratings, reviews, "only X left", sale, percent off and pre-order wording fail. No review or rating markup (D-13). No prices |
| **No new apps, vendors, frameworks, CDNs or build steps** | Python standard library, the existing CI, the existing Shopify connector and Claude Code. No n8n, no API key, no custom app, no SEO SaaS |
| **Store changes follow the change protocol** | Back up before every write, log each change in owner-inputs E, hide and never delete, one step at a time ([`phase-3-brief.md`](phase-3-brief.md) §2) |
| **Nothing public without the owner** | Drafts are hidden. Rewrites are previewed on a hidden copy, so the live page doesn't change. Going live needs your "publish" for that handle. Scheduled runs never publish. The fingerprint check makes sure what goes live is what you approved |
| **Never delete** | Preview copies and merged articles are hidden and listed for you |
| **Merge, don't overwrite** (theme files) | The homepage pick change edits one block key in `templates/index.json`, through a normal theme PR |
| **Google's scaled-content policy** [unverified] | At most 4 pieces a month and 1 new URL a month; one URL per search question (ring, water and patina questions become sections, not new posts); no word-count targets; dates change only with a real change (at least about 20% of the body, or a factual fix, and at most one refresh per article per 90 days); a short disclosure line if you approve it (§8, decision 6) |

---

## 4. The content plan

### 4.1 Before the articles: the metadata pass

One batch in mid-January, no body changes: SEO title, meta description, excerpt and image alt text for **13 of the 15 articles that remain after E-07**. The 2 control articles (`brass-vs-bronze-jewelry-guide` and `why-choose-brass-cz-jewelry`) stay untouched until the 90-day review, so there is something to compare against. The author name changes too, if you decide that in §8. Field edits to live articles are public, so you approve the batch first.

### 4.2 The first 12 pieces

Ordered by demand, risk and dependency. "R" rewrites an existing article and keeps its URL; "N" is a new article. Figures are 16-month Search Console totals (impressions / clicks / average position) from [`search-traffic.md`](search-traffic.md).

| # | Title idea | Type | Target questions | Evidence | Builds on and merges | Internal links | Notes |
| ---: | --- | :---: | --- | --- | --- | --- | --- |
| 1 | Does Brass Rust? Rust, Tarnish and Corrosion Explained | N | does brass rust; can brass rust; will brass rust; does brass rust in water | 12,742 impressions; "does brass rust" 7,954 at position 18.7, **no article** | New | #2, #4, Why Brass, Jewelry Care | **The pilot.** It creates a new hidden article and touches no live page, so it is the safest end-to-end test. General chemistry only. Must not overlap the tarnish article |
| 2 | Does Brass Tarnish? What Happens and How Fast | R | does brass tarnish; does brass jewelry tarnish; do brass rings tarnish; tarnish vs patina | 118,760 / 147 / 7.4; the page fell from 9.6 to 13.2 | `does-brass-tarnish` + 4 merges | #1, #9, The Brockton, The Lansdowne, Jewelry Care | The biggest cluster. Patina stays general until C-03 says whether Raw brass is coated |
| 3 | Does Brass Turn Green? Why It Happens | R | does brass turn green; does brass change colour | "does brass turn green" 19,141 / 33 / 5.1 | `does-brass-turn-green` + 1 merge (10 backlinks) | #2, #4 | Object and chemistry only; skin is #4 |
| 4 | Does Brass Turn Your Skin Green? Why, and What Helps | R | does brass turn your skin green; brass ring green finger; how to stop it | about 30,000 on the main variants; page 96,681 impressions | `does-brass-turn-your-skin-green` + 1 merge | #3, Size Guide, The Brockton, The Lansdowne | Highest health risk: no "harmless" or "skin-safe"; "stop wearing if irritation develops". Ring and prevention sections |
| 5 | Is Brass Jewelry Waterproof? Water, Showers and Swimming | R | is brass waterproof; can brass get wet; does brass tarnish in water | 23,847 / 121 / 5.9; the strongest page (405 clicks) | `is-brass-jewelry-waterproof` | #1, #2, Jewelry Care | **Careful refresh only**: a direct answer, claims fixed, links. "Waterproof" never describes our pieces. Position checked before and after |
| 6 | Gold-Plated Brass: What It Is and How It Wears | R | gold plated brass; is gold plated brass good; does it tarnish | 30,385 / 72 / 9.7 | `gold-plated-brass-jewelry` | #10, Why Brass, the jewelry collection | COMP-06: must state that our finishes are Raw brass and Chrome. A homepage pick |
| 7 | What Is Brass Made Of? Copper, Zinc and Alloys | R | what is brass made of; is brass a precious metal; jewelers brass | 17,709 / 8 / 29.9 | `what-is-brass-made-of` + 1 merge | Why Brass, #8 | Why Brass keeps "what is brass". Never states our alloy (C-02). The homepage "Material" pick moves here (theme PR) |
| 8 | Is Brass Good for Jewelry? Pros and Cons | R | is brass good for jewelry; brass jewelry pros and cons | 10,064 / 4 / 11.6 | `is-brass-good-for-jewelry` + 2 merges | #2, #4, #12, the jewelry collection | Fixes a title that says "What Exactly is Brass?". No durability or lifetime claims |
| 9 | How to Clean Brass Jewelry | R | how to clean / polish / care for brass jewelry | 1,949 at position 44.5; the 6 cleaning pages together 16,638 | `how-to-clean-brass-jewelry` + 5 merges | #2, Jewelry Care | General methods only: no abrasive, acid or soaking advice without supplier approval. If that isn't enough for a useful guide, it waits for C-05 and the men's guide (`brass-jewelry` + 1 merge) takes this slot |
| 10 | Brass vs Gold Jewelry: Colour, Cost and Wear | R | brass vs gold; brass vs gold colour; is brass gold | 7,452 / 8 / 11.0 | `brass-vs-gold-jewelry-choosing-right-metal` | #6, #7 | COMP-06 |
| 11 | Brass vs Bronze Jewelry: How to Tell Them Apart | R | brass vs bronze jewelry | 4,066 / 36 / 14.8; the best click-through rate (0.89%) | `brass-vs-bronze-jewelry-guide` | #7, #10 | A control article: only after the 90-day review |
| 12 | How Long Does Brass Jewelry Last? | R | how long does brass jewelry last; is brass durable | "how long does brass jewelry last" 1,460 at 6.4 | `mens-brass-jewelry-durability` (refresh and broaden; the handle stays) | #2, #8, Jewelry Care | No lifetime or performance claims (COMP-02) |

**Next, after the 12:** the men's guide (`brass-jewelry` + 1 merge), the history-of-brass rewrite (hidden since D-72; brand voice, so after you have seen several pipeline articles), the necklace article (links The Bellwoods), and brass vs silver vs copper (low demand). **Held:** the finishes explainer, ring sizing, neighbourhood names. **Blocked:** nickel, safety, earrings. **Your call:** `brass-jewelry-box-collection` (§8, decision 11).

### 4.3 Cadence

- **At most 1 piece a week** sent to you for review, **at most 4 a month**, and **at most 1 new URL a month**. Expect about 3 a month.
- The 12 pieces take about **4 months (late January to May 2027)**.
- After that, the pipeline mostly idles: monthly reports, refreshes the data asks for, and a new article only when a real gap appears. **Idling is the intended outcome**, not a failure.

---

## 5. What you provide or approve

| Item | What | Your time | New cost or tool? |
| --- | --- | --- | --- |
| Decisions | The §8 list | About 1 hour | No |
| Facts register | Check the seed entries before first use | 30 minutes | No |
| Scheduled tasks | Approve 2 monthly tasks (search review, maintenance report); later, optionally, 1 weekly drafting task | 10 minutes | Uses the Claude plan |
| Search Console export | Monthly: Queries, Pages and Chart, last 3 and 16 months, into the repo backup folder or the chat | About 15 minutes a month | No |
| Article review (Gate 1) | Read the claims table and the hidden preview; answer the brief's questions if you can | **30 to 60 minutes per article** | No |
| Go live (Gate 2) | "publish &lt;handle&gt;" in chat, or publish in Admin | About 5 minutes per article | No |
| Byline (E-E-A-T) | The author name on articles (decision 5) | Decision | No |
| Budget | Claude plan usage of about USD 15 to 40 a month equivalent; no new bill | Confirm | No |
| Facts as they arrive | Supplier answers on alloy, coating, care and origin unlock held topics | As they come | No |
| *Optional:* writer | If you want a person to write (design C) | Hiring | About CAD 150 to 600 per article [assumption] |
| *Optional:* Search Console API | A Google credential and an allowed host, instead of the monthly export | About 30 minutes | New credential; decide at the 90-day review |
| *Optional:* storefront host | Allow `parkdalebrass.com` in the environment so sessions can check the live page (title, structured data, links) | 5 minutes | Network change; otherwise you spot-check |

**Not needed:** an Anthropic API key, a Shopify custom app, n8n, new GitHub secrets, an SEO tool, or tracking scripts.

---

## 6. Build phases, measurement and the 90-day review

### 6.1 Build phases

| Phase | Work | Acceptance check | Effort |
| --- | --- | --- | --- |
| **P0. Decisions** | You answer §8; Google's current pages are checked (decision 12); decisions and inputs logged | Every §8 decision is in `decisions.md` or `owner-inputs.md` | You: about 1 hour; 1 week elapsed |
| **P1. Rules and checker** | Facts register; rules generated from `04` §1 and `policies/requirements.md`; topic queue with gates; `check_articles.py` with tests; about 25 bad test drafts (a nickel claim about "our" ring, "gold" on a product, an old-line mention, a duplicate of the tarnish article, a placeholder, a `/collections/all` link, a title that doesn't match its question…); a CI job added to `ci.yml`; prompts and a README | Every bad test draft fails and every clean one passes; the 5 existing tarnish articles are flagged as duplicates of each other; the rules file fails CI if it drifts from `04` §1; `check_docs.py`, `shopify theme check` and the existing tests pass | Agent: 2 to 2.5 days. You: 30 minutes on the facts register |
| **P2. Hidden-draft pilot** | You're told first. One hidden test article created through the connector, with summary, SEO title and description, alt text, author and the `journal` tag; then article #1 run through every step up to Gate 1 | Every field reads back as written; the hidden article isn't on the Journal page, in the sitemap or in search; its preview works; the SEO fields appear in the page source when published; the review pack takes you 60 minutes or less. The test article stays hidden and is listed for you | Agent: 0.5 to 1 day |
| **P3. Metadata pass** | §4.1, 13 articles, one approved batch | Backups taken; every field reads back; you spot-check 3 live pages | Agent: 0.5 day. You: 45 minutes |
| **P4. Scheduled reports** | The monthly search review and maintenance report | A dry run on the 2026-11-27 export writes a report and makes no store change; the notification reaches you | Agent: 0.5 day |
| **P5. Production** | The §4 pieces at the §4.3 cadence | Every live article has a claims table, your logged approval, a backup and a repo record | Per article: sessions plus your 30 to 60 minutes |

**Total build:** about **4 to 5 agent days** over about 3 weeks of elapsed time (your answers and the holidays set the pace). Build sessions draw on the Claude plan like the theme work so far; roughly USD 30 to 80 at API prices [estimate].

**Running cost per article** (API-equivalent on Opus 5.5, from the `claude-api` reference prices cached 2026-11-03: USD 4 per million input tokens, 20 per million output, 0.20 per million cached reads):

| Run | Estimate |
| --- | ---: |
| Brief and draft | about USD 1.50 |
| Independent claim review | about USD 0.60 |
| One revision round | about USD 0.60 |
| Hidden draft, go-live and record | about USD 0.50 |
| **Per article** | **about USD 3 (2 to 8 for a big merge or extra rounds)** |
| Monthly reports | about USD 3 to 6 a month |

### 6.2 What we measure

The baseline is the 3-month window from 2026-08-26 to 2026-11-25. A canonical's figures include its merged articles, so a consolidation isn't misread as a loss.

| Measure | Source | Target by the 90-day review |
| --- | --- | --- |
| Click-through rate on the target questions of each changed article | Monthly export | Up by at least half against its baseline (for example tarnish from 0.12% to 0.2% or more) |
| Average position of each changed article's top 3 questions | Monthly export | The decline stopped (for example `does-brass-tarnish` no worse than 13.2) |
| Clicks to the journal | Monthly export | Rising against the same window, read against the 2 control articles |
| One URL per question | Pages export | Merged URLs fall to about 0 impressions after their 301 |
| Accuracy | owner-inputs E log | **0** corrections for an unsupported or banned claim |
| Gate record | Repo | 100% of live articles have a claims table, your logged approval and a backup |
| Review time | Your estimate | 60 minutes or less per article on average |
| Journal readers reaching the pieces | Shopify Analytics: sessions landing on an article that view a product (your export) | Tracked, no target. "Email me when in stock" sign-ups by landing page where the report allows. Orders only once checkout opens |
| **Not measured as success** | | Articles published, words written, impressions on their own |

### 6.3 The 90-day review (target: mid-April 2027)

About 90 days after the metadata pass goes live, with the first 4 to 6 rewrites at 4 to 10 weeks.

| Outcome | When | What happens |
| --- | --- | --- |
| **Continue** | Click-through rate or position improves on at least 2 of the changed articles against the controls; no claim corrections; review time is manageable | Finish the 12; decide on the Search Console API and the weekly drafting run; include the 2 control articles in the next round |
| **Slow down and adjust** | Nothing moves, but nothing gets worse | Stop new articles; keep metadata and maintenance; review titles, direct answers and depth on the changed articles before writing more |
| **Stop and roll back** | Any changed article loses more than 3 positions on its top question in 2 monthly exports in a row while the controls hold; any Google manual action; or an unsupported claim went live | Restore the affected articles from their backups (same URL), pause the scheduled tasks, and review the method with you |

Rankings move slowly, and this site's winter pattern is unknown, so no conclusion is drawn on any article before 4 weeks.

---

## 7. Risks and how they're handled

| Risk | How it's handled |
| --- | --- |
| A made-up or unverified fact goes live | Facts register; fact citations checked; independent claim review; you see the claims first. A slip is fixed from the backup the same day and the rule is tightened |
| A claim slips past the checker by paraphrase or across sentences | The review session looks for indirect claims; each catch is added to the checker as a new test |
| Old claims carried over from the articles being merged | Rewrites show what was removed and kept; the checker runs on the new text, not the old |
| Google treats the journal as scaled content | Caps, one URL per question, rewrites before new URLs, no date freshening, quality metrics, the stop rule. The domain's April 2025 batch is the existing risk; this plan reduces it |
| A rewrite of a strong page loses rankings (mainly the waterproof page) | Careful refresh only; position compared before and after; restore from backup |
| Approval fatigue (you start skimming) | One piece a week at most; the claims table comes first; review time is tracked. Slow down rather than batch |
| A draft is exposed before approval | Drafts stay in hidden Shopify articles, not in the public repo |
| The agent publishes without you | Scheduled runs never publish; go-live needs your "publish &lt;handle&gt;" in chat, logged; fingerprint check |
| The Shopify connector fails in a session, or behaves differently for article fields | Proven in the P2 pilot; every write is read back; steps are repeatable and resume from the last logged step |
| A consolidation stops halfway (an article hidden but its 301 not created) | Ordered steps, each logged; the next session resumes; each 301 is checked |
| Someone edits an article in Admin while a rewrite is in review | The session re-reads the live article before go-live and stops if it changed; you choose which version wins |
| Facts go stale (a price or supplier answer changes) | Review-by dates in the register; no prices in articles |
| Google's guidance has changed (a revision on 2026-10-01 was reported) | Checked before the build (decision 12) |
| Results can't be told apart from seasonality or Google updates | Control articles; per-URL-group sums; no verdict before 4 weeks |
| Usage runs away (a session loops) | Turn limits in the prompts; reports list runs; pausing the scheduled tasks stops everything |
| Instructions hidden in old article text or exports | Treated as data; every output goes through the checker and you |

---

## 8. Decisions for you

| # | Decision | Options | Recommendation |
| ---: | --- | --- | --- |
| 1 | **Approve the plan and its caps** | As written / change the caps / not now | **Approve:** at most 1 piece a week to you, 4 a month, 1 new URL a month, with the 90-day review |
| 2 | **Where drafts live before approval** | (a) hidden Shopify drafts, committed to the repo only after going live; (b) make the repo private and review drafts as pull requests; (c) public drafts in the repo | **(a).** It keeps drafts private without changing the repo. Choose (b) if you'd rather review in GitHub |
| 3 | **How you approve** | (a) "approve" and "publish &lt;handle&gt;" in the Claude chat, logged; (b) you publish each one yourself in Shopify Admin; (c) GitHub reviews | **(a), with (b) always open to you.** (c) can't prove it was you, because the agent uses your GitHub account |
| 4 | **Who writes** | (a) the agent drafts, you review and add what you've seen yourself; (b) a person writes and the agent does everything else (design C) | **(a) for now.** There is no writer today, and most of the work fixes existing articles. Revisit at the 90-day review; when samples arrive, your first-hand notes are what make the articles stronger |
| 5 | **Byline** (the author name, which also appears in the structured data) | "Parkdale Brass" / a named editor / your name | **"Parkdale Brass"**, matching the story approved without the founder's name (B-05). Also replace the staff member's personal name on the 15 kept articles during the metadata pass |
| 6 | **A short disclosure line** | Yes / no | **Yes:** for example "Researched with AI tools and reviewed by Parkdale Brass." It answers Google's "how was this made" question [unverified] and is honest |
| 7 | **Images** | Keep the current images on rewritten articles and add alt text; new articles text-only until real photography; or use labelled concept renders | **Keep current images with new alt text; text-only for new articles.** No AI images. The metadata pass flags any current image that looks like a product we don't sell |
| 8 | **Start the E-07 rewrites now**, one cluster at a time, instead of waiting for launch step 7 | Now / at launch step 7 | **Now.** The jewelry is public, the articles keep losing position, and each merge's 301s are already approved (D-69) |
| 9 | **The metadata pass** on 13 articles in January, field edits to live articles | Yes / wait | **Yes**, as one batch you approve first |
| 10 | **Nickel and safety topics** | Keep blocked / allow a general explainer | **Keep blocked** until the supplier's nickel-release test (C-02) |
| 11 | **`brass-jewelry-box-collection`** (0 impressions in 16 months; we sell no boxes) | Keep / rewrite / hide | **Hide** after a backup, with no redirect (D-16). Never deleted |
| 12 | **Check Google's current guidance before the build** | Allow `developers.google.com` in the environment / paste the pages / skip | **Allow the host** (read-only pages; a one-line environment change you approve) |
| 13 | **Scheduled drafting** | On demand only / weekly after the first 3 articles | **On demand first, weekly after 3 clean articles**, hidden drafts only |
| 14 | **Search Console data** | Monthly export / API access now | **Monthly export.** Decide on the API at the 90-day review |
| 15 | **n8n** | Not used / use for Search Console monitoring later | **Not used.** Revisit only if the API monitoring in decision 14 is wanted and Claude Code can't hold a Google credential |
| 16 | **The homepage "Material" pick** moves from the merged article to `what-is-brass-made-of` at that merge | Yes / no | **Yes**, as a theme PR at piece #7 |
