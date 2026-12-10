# SEO article automation plan (2026-12-10)

For the owner. You asked on 2026-12-10: "Now lets ideate and create a plan for SEO article creation automation." This is that plan.

**Status: approved (D-77); P1 built 2026-12-10 (D-78).** The rules, facts register, topic queue, checker, publish guard and CI job are in [`seo/`](seo/README.md). The Google guidance check is [`seo/google-guidance-2026-12-10.md`](seo/google-guidance-2026-12-10.md); its wording changes to this plan (§4.1 of that file) and the prompt changes (§4.4) are still to do. Next: P2, the hidden-draft pilot. Nothing in the facts register is approved yet, so no real draft can pass the checker.

**Evidence used:** [`search-traffic.md`](search-traffic.md), [`url-inventory.csv`](url-inventory.csv), the Search Console exports in [`backup/2026-11-27/search/`](backup/2026-11-27/search/search-console-16m/), [`04-content-and-data.md`](04-content-and-data.md) §1 and §5, [`policies/requirements.md`](policies/requirements.md), the published [Jewelry Care text](content/pages/jewelry-care.html), the decisions (especially D-11, D-16, D-28, D-36, D-44, D-53, D-55, D-69, D-72, D-74 and D-75), and a read of the 30 journal articles in Shopify Admin on 2026-12-10. The research brief and three candidate designs behind this plan were working notes and aren't in the repo.

**Confidence:** Google's own guidance pages couldn't be fetched from this environment (`developers.google.com` is blocked). Everything this plan says about Google's policies comes from model knowledge and search-result snippets. It is marked **[unverified]** and is checked before the build (§8, decision 13). Claude Code features marked **[test in P1]** are checked in the build before anything relies on them.

---

## 1. Short version

**What the data says.** Your search asset is about 15 informational questions about brass: does it tarnish, does it turn skin green, is it waterproof, what is gold-plated brass. The articles rank on page 1 but win only 0.1 to 0.5% of clicks, and every large article has lost position over the last 3 months. The journal was published as a batch of 30 articles in 8 days, with 5 near-identical tarnish posts and 5 near-identical cleaning posts, and none has an SEO title, meta description, excerpt or image alt text. That is the pattern Google's scaled-content spam policy targets [unverified].

**So the gain is in fixing, not in volume.** The data supports about **13 rewrites of existing articles and 1 to 3 new ones** (a few more once held facts arrive), then maintenance. It doesn't support a stream of new posts. An automation that produced 4 new articles a week would repeat the April 2025 batch and put the whole domain at risk. After the E-07 merges the journal **shrinks** from 30 URLs to about 16, which is itself the strongest fix for the scaled-content pattern.

**What we'd build:** a review-first rewrite pipeline that runs inside the tools the project already has.

- **Claude Code sessions** research, draft and check one article at a time. They follow the repo's rules and use the Shopify connector the project already uses.
- **A facts register** you approve. Every factual sentence in a draft must point to an approved entry, including general facts about brass. A model can't add a fact on its own say-so.
- **A rule checker** (one Python script, standard library only) fails any draft with an uncited sentence, a number that isn't in its cited entry, a care step or material statement without an approved source, a banned phrase or claim, "gold" wording near our products, a mention of the old product line, a price or a duplicate topic.
- **A publish guard** (a Claude Code hook) that mechanically stops any agent from deleting an article, and makes every change that would show something publicly wait for your click in Claude's permission prompt. A scheduled run, with nobody there to click, can't publish anything.
- **A separate review session** lists every factual claim with its source, so you see the claims before you read the prose.
- **Shopify hidden drafts** are the preview. Nothing becomes public until you approve that article and click to allow the change.
- **Monthly reports** from your Search Console export, plus an internal-link and metadata check.

**What it won't do:** publish on its own, invent product facts, give care steps beyond the published Jewelry Care habits, write about nickel or safety, generate images, add vendors, or delete anything.

**Cost** (assumptions in §6.1):
- No new app, API key or vendor. Sessions draw on your existing Claude plan. **Assumption:** the plan has room for about 10 to 15 extra sessions a month. If it runs out, extra usage costs money, and you're asked first (D-28).
- At API prices that work would be about **USD 5 per article** (range 3 to 12) and **USD 20 to 45 a month** at 3 pieces a month [estimate].
- **Your time is the real cost:** about 4 hours of decisions and set-up (including approving the facts register), then **30 to 60 minutes per article** to review and approve, and about 15 minutes a month for the Search Console export.

**First results:**

| When | What |
| --- | --- |
| Week of 14 December | You answer the §8 decisions |
| Mid-December to early January | Build the facts register, checker, publish guard and topic queue; test the hidden-draft path once (§6) |
| Mid-January 2027 | SEO titles, meta descriptions, excerpts and alt text on up to 13 existing articles go live (no body changes) |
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
| How it works | A scheduled Claude Code session drafts an article as files in the repo; CI and a second review session check it; the owner approves it as a GitHub pull request; it goes to Shopify as a hidden draft, then live on a second approval | n8n on the agency's shared instance picks topics from the Search Console API, drafts with an LLM API, checks, stages a hidden Shopify draft and emails the owner Approve / Change / Reject | The agent does research briefs, checks, metadata and monitoring; a named person writes every article; the owner publishes |
| Fit with the hard rules | 5 | 2: a new tool for this store, a Shopify custom app, an LLM key (n8n has no Anthropic credential, so a new key or a new LLM vendor), rules synced to a second place | 5 |
| Risk under Google's spam policies | 4: AI drafts, but low volume and reviewed | 3: AI drafts with the most automation | 5: human-written |
| Owner effort | 3: GitHub reviews, 30 to 60 min per article | 4: one email per article, 15 to 30 min | 2: someone has to write, 3 to 6 hours per article |
| Build effort | 3: about 5 agent days | 2: about 7 to 10 days plus credentials | 4: about 3 to 4 agent days |
| Running cost | 4: about USD 20 to 45 a month on the existing plan | 4: about USD 6 to 20 a month in API billing, plus agency maintenance | 3: small model cost, but a writer at about CAD 150 to 600 per article [assumption] unless you write |
| Audit trail and rollback | 5: every change has a commit and a backup | 3: data tables and an optional log | 4 |
| Expected SEO impact for a small new jewelry brand | 4 | 3 | 4: strongest per article, but slow and dependent on a writer |
| **Total (of 35)** | **28** | **21** | **27** |

**Two facts found while checking design A change how it can work:**

1. **The repo is public** (checked 2026-12-10). A draft committed before your approval is readable by anyone, can be indexed as a duplicate of the store article, and stays in git history even if you reject it.
2. **The agent pushes and opens pull requests with your own GitHub account.** GitHub doesn't let an account approve its own pull request, and a review from that account can't show whether you or the agent clicked. So a "the owner approves the PR" gate can't be enforced on GitHub.

**Recommendation: design A's core, adapted, with the best of B and C.**

- **From A:** the rule checker, the facts register, the independent claim review, backups before every write, preview on a hidden copy for rewrites, and a repo record of everything that goes live.
- **Changed from A:** drafts stay out of the public repo until they are live. The preview and review happen on the **Shopify hidden draft** plus a review pack sent to you. **Your approval is your own message in a Claude session plus your click on the permission prompt for the change.** The repo gets the final article, its claims table and its backup **after** it goes live, when it is public anyway.
- **From C:** fix what already ranks first (metadata, then rewrites); a firm volume cap; one URL per search question; questions in each brief that only you can answer; quality metrics instead of output metrics; untouched control articles; a stop rule.
- **From B:** about 25 deliberately bad test drafts the checker must catch; a body fingerprint so what goes live is exactly what you approved; a cap on revision rounds; silence never counts as approval; a single switch to pause everything; refresh limits (no "freshening" dates).
- **Not taken from B:** n8n itself. It would need a Shopify custom app, an LLM key, Google access and a GitHub token on an instance shared with other clients, for about 15 pieces of work. It can be reconsidered later for Search Console monitoring only (§8, decision 16).

### 2.2 Other ideas

| Idea | Verdict | Why |
| --- | --- | --- |
| Refresh and consolidate existing articles (E-07) | **Core of the plan** | Already approved (D-69). 15 articles merge into 7, removing the split that has up to 5 URLs competing for one question |
| SEO titles, meta descriptions, excerpts, alt text | **First step** | All 30 articles have none. Cheapest gain, reversible, no body claims change |
| Internal linking | **Yes, monthly report** | Links to Why Brass, Jewelry Care, the collections and the right canonical; never to merged handles, `/blogs/news` or legacy collections. Owner-inputs E-07 still lists internal links as open |
| FAQ structured data (FAQPage markup) | **No** | Google limited FAQ rich results to government and health sites in 2023 [unverified], and it needs a theme edit. Answer real questions in visible headings instead |
| Topic clusters around the four pieces | **Partly** | Rings have real demand ("brass ring turns finger green", "do brass rings tarnish": 11,890 impressions), so they become sections in the tarnish and skin-green articles with links to The Brockton, The Lansdowne and the Size Guide. The necklace article links The Bellwoods. The cuff has almost no search demand (459 impressions) |
| Size guide content ("how to find your ring size") | **Hold** | No search evidence, and it must not duplicate `/pages/size-guide`. Fit is still unverified (C-04) |
| Cleaning and care content | **Hold** | Care steps are owner-verified facts. Today the only approved care text is the general Jewelry Care habits (keep dry, take off before water and exercise, wipe with a soft dry cloth, store dry and apart). A useful cleaning guide needs cleaning methods, which wait for C-05 on samples (no supplier yet, G-25) |
| A "Raw brass vs Chrome" finishes explainer | **Hold** | Waits on coating and patina (C-03) and the supplier's PVD confirmation (D-74) |
| Neighbourhood-name stories (Brockton, Bellwoods, Junction, Lansdowne) | **Hold** | Good for first-hand voice, but needs your wording and sourced local history |
| Nickel, safety, toxicity, earrings | **Blocked** | Health and safety claims; no verified data (C-02). We sell no earrings |
| Search Console monitoring | **Yes, monthly from your export** | API access later, only if the 90-day review says continue |
| Images | **No generation in the pipeline** | Product looks are never shown by AI images (D-52, D-74). D-75 allows labelled AI images of people in journal headers; if you want those, they are made outside this pipeline and carry the D-75 label and alt text |
| Competitor scraping or SERP tools | **No** | New vendors, and the network blocks them |
| Many pages from a template (city pages, "best brass jewelry for X") | **No** | This is scaled content |

---

## 3. The recommended pipeline

### 3.1 Steps

| # | Step | Who or what | Inputs | Output | Store change? |
| --- | --- | --- | --- | --- | --- |
| 1 | **Monthly search review** | Scheduled Claude Code session, 3rd of each month. Ends with a note to you if no new export is there | Your Search Console export, the cluster script, the URL inventory, the E-07 and E-09 maps, last month's review | A short report: what moved, which articles to refresh, new questions with no page; a proposed queue | No |
| 2 | **Queue approval (Gate 0)** | You | The proposed queue | The topics the agent may work on next, in order. Blocked topics stay blocked | No |
| 3 | **Brief** | Claude Code session | The topic and its queries; the live article and merge sources (read only, backed up first); the facts register; the rules | Search intent, the direct answer, an outline, the register entries it may use, claims that must not appear, an internal-link plan, and **questions for you** (what you have seen yourself). Any fact the article needs that isn't in the register is listed as a **proposed entry** for you, not used | No (read and backup only) |
| 4 | **Draft** | Claude Code session (Opus 5.5) | The brief and your answers, if any | Body, title, SEO title and description, excerpt, alt text. **Every sentence carries a register ID or a "no fact" mark** | No |
| 5 | **Rule check** | `check_articles.py`, run in the session | The draft and the register | Pass, or a list of failures to fix (§3.3). The session can't continue while it fails | No |
| 6 | **Independent claim review** | A separate Claude Code session that sees only the draft, the register and the rules | The same | A claims table: each claim, its register entry, and a verdict (supported, not supported, banned). Anything "not supported" sends the draft back; the reviewer can't approve a fact itself | No |
| 7 | **Hidden draft** | Claude Code session, Shopify connector | The checked draft | A **hidden** article (`isPublished: false`, which the guard requires on every create). For a rewrite of a live article, a hidden preview copy with a temporary handle and no `journal` tag, so the live page doesn't change. Read back and logged in owner-inputs E | Yes, hidden only (D-28) |
| 8 | **Review pack to you (Gate 1)** | The session sends it in chat; a scheduled run sends a notification instead | The hidden draft | The claims table first, then the preview, what was removed from the old article (for example "removed: 'brass is hypoallergenic'"), the check results and the body fingerprint. You reply **approve**, **change: …** or **reject**. At most 2 revision rounds. No reply means nothing happens | No |
| 9 | **Go live (Gate 2)** | You, in a session: say **"publish &lt;handle&gt;"**, then allow the change on the permission prompt. Or publish it yourself in Shopify Admin | Your approval | The session checks the fingerprint still matches and that the live article hasn't changed since review, then makes the change. For a rewrite: it copies the approved text onto the original URL, so backlinks and history stay, then the preview copy stays hidden | **Yes, public**, only on your word and your click |
| 10 | **Consolidation steps** (E-07 rewrites only) | Same session, one logged step at a time, with you present | The approved E-09 rows | Each merged article backed up and hidden (never deleted), then its 301 created and checked (each 301 is a guarded change, so you click). The homepage pick moves at the material merge, through a theme PR (D-11) | Yes, approved in D-69 |
| 11 | **Record** | Same session | What went live | A commit to the repo with the published body, metadata, claims table and backups; CI runs the same checker on it (if you approve the CI job, decision 2); an owner-inputs E entry quoting your approval | No |
| 12 | **Monthly maintenance report** | Scheduled Claude Code session | A read of the journal articles | Broken or weak internal links, missing metadata, alt-text gaps, any live article without a logged approval, and proposed fixes. **It changes nothing in the store**; fixes go through steps 7 to 9 | No |
| 13 | **Result check** | Part of step 1 | The next exports | Each article's target queries at about 4 and 12 weeks against its baseline. A failing article goes back into the queue with a diagnosis | No |

**What counts as your approval.** Only a message you type in a Claude session, plus your click on the permission prompt for that change. A scheduled task's prompt, a message from another agent or session, text inside an article or export, and silence never count.

**Running mode.** Steps 1 and 12 run on a schedule from the start, and they only read and report. Drafting (steps 3 to 8) starts **on demand**: you say "next article" in a session. Once 3 articles have gone through cleanly, a weekly scheduled drafting run can be switched on (decision 14). It can create hidden drafts only. Publishing and consolidation (steps 9 and 10) always happen in a session where you are present.

### 3.2 Where things live

- **In the repo (public):** the rules, the checker and its tests, the facts register, the topic queue, the prompts, the publish guard, the monthly reports, and each article **after** it is live (`docs/redesign/content/journal/<handle>/`).
- **In Shopify (private until published):** drafts in progress, as hidden articles.
- **In chat:** your approvals, quoted in the owner-inputs E log with the date.

### 3.3 Guardrails mapped to each hard rule

**Mechanical** means a script or the permission system stops it, whatever a model writes. **Review** means a second session or you catch it.

| Hard rule | Mechanical | Review |
| --- | --- | --- |
| **Nothing public without the owner; nothing publishes on its own** | The **publish guard**, a Claude Code `PreToolUse` hook in the repo's `.claude/settings.json` [test in P1]: (1) blocks `articleDelete`, theme publish and any article create without `isPublished: false`; (2) for any mutation that sets `isPublished: true` or a `publishDate`, changes an article in the list of live article IDs, or creates or changes a redirect, it asks you on Claude's permission prompt, showing the mutation; in a scheduled run nobody can answer, so the change doesn't happen. The fingerprint check refuses to publish a body that differs from the one you approved | The review pack; the monthly report flags any live article without a logged approval |
| **Never invent facts** (materials, finishes, dimensions, prices, care, origin, safety) | The **facts register** has three parts: **P** (our brand, products, service), **G** (general facts about brass), **C** (care steps). Every entry needs your approval and a named source. It is seeded only from approved text: the Material text (`04` §1), Why Brass, the published Jewelry Care habits, and the verified product facts. The checker fails: a sentence with no register ID; a cited ID that is missing or not approved; a number, size, percentage or duration that doesn't appear in its cited entry; a sentence marked "no fact" that contains material or care words (alloy, copper, zinc, lead, nickel, oxidise, corrode, rust, react, sweat, acid, clean, polish, soak, vinegar, lemon, baking soda, toothpaste, salt, ammonia, ultrasonic, lacquer, coating…) | The review session checks that each sentence says what its entry says, and no more. New facts reach the article only as a proposed entry that you approve |
| **Care steps** | Care wording must cite a **C** entry. Today the only C entries are the published Jewelry Care habits, so no cleaning, polishing or soaking method can pass until C-05 adds entries confirmed on samples | Same |
| **No claims about nickel, hypoallergenic, tarnish-proof, waterproof, lifetime** (and the rest of `04` §1: handmade, Canadian-made, solid brass, lead-free, skin-safe, sustainable) | Hard fail when the word appears in the same sentence as a product name, a finish, "our", "we" or "Parkdale Brass", or in a sentence after one that names our pieces. Nickel and safety topics are blocked in the queue, and the checker refuses a handle or title about nickel, safety, toxicity or earrings | The topics still need some of these words ("Is brass jewelry waterproof?"); the review session looks for indirect claims ("These pieces… They are waterproof.") |
| **No wording suggesting precious metal** (COMP-06) | Any "gold", "gold-tone", "gold-plated" or karat within the same paragraph as our products or finishes fails. The gold-plated and brass-vs-gold articles must contain the approved P entry that our finishes are Raw brass and Chrome | Review |
| **Health** | Reassurances about skin ("harmless", "won't irritate", "safe for sensitive skin") fail. The approved line is "stop wearing if irritation develops" | Review |
| **Legal caution** | There is no lawyer review (D-55), so the checker uses the strict reading of COMP-01, -02, -05, -06 and -08 | Review |
| **Banned phrases and voice** | The four `04` §1 phrases and the near-variants already in the journal ("unlock your style", "timeless appeal", "discover the appeal") fail. Spelling check: colour, neighbourhood, centre, grey, and always "jewelry" | Review |
| **Never mention the old product line** | The legacy terms fail anywhere, including carried-over paragraphs | Review |
| **No fake commerce or reviews** | Ratings, reviews, "only X left", sale, percent off, pre-order wording and prices fail. No review or rating markup (D-13) | Review |
| **No new apps, vendors, frameworks, CDNs or build steps** | Python standard library and Claude Code only. Two additions need your approval (decision 2): the publish guard (a Claude Code setting) and a new job in the existing CI file | n/a |
| **Store changes follow the change protocol** | The guard makes every public change a prompt | Back up before every write, log each change in owner-inputs E, hide and never delete, one step at a time ([`phase-3-brief.md`](phase-3-brief.md) §2) |
| **Merge, don't overwrite** (theme files) | n/a | The homepage pick change edits one block key in `templates/index.json`, through a normal theme PR |
| **Google's scaled-content policy** [unverified] | The queue refuses more than 4 pieces a month or more than 1 new URL a month, and a new handle whose target questions overlap an existing article's | §3.4 |

The checker catches wording, not meaning. A false sentence built only from approved words can still pass. That is why the claim review and your reading of the claims table stay in the pipeline.

### 3.4 Google's quality bar, applied honestly [unverified]

Google says AI use isn't itself the problem; producing many pages without adding value is. Here is what this plan does about each point, and where it falls short.

- **Volume.** At most 4 pieces a month and 1 new URL a month. The journal goes from 30 URLs to about 16. One URL per search question (ring, water and patina questions become sections, not new posts).
- **Originality.** Most of these articles answer questions many sites already answer. What can be original here: a direct, accurate answer, clear on what is and isn't known about our pieces; and your own observations. **Until samples exist (no supplier yet, G-25), there are no first-hand photos or wear notes, so expect gains mainly from better titles, consolidation and clearer answers, not from experience signals.** When samples arrive, each refreshed article gets one first-hand element from you (a photo you took, what you saw after wearing a piece), and that is the best reason to refresh.
- **Who wrote it.** The byline is honest (decision 5). An organisation name is weaker than a named person with relevant experience; a named reviewer for chemistry or care can be added later.
- **How it was made.** A short disclosure line (decision 6).
- **No word counts, no freshening.** Dates change only with a real change (at least about 20% of the body, or a factual fix, and at most one refresh per article per 90 days).
- **Stop rule.** §6.3.

---

## 4. The content plan

### 4.1 Before the articles: the metadata pass

One batch in mid-January, no body changes: SEO title, meta description, excerpt and image alt text for **up to 13 of the 15 articles that remain after E-07** (12 if you hide the jewelry box article, decision 11). The 2 control articles (`brass-vs-bronze-jewelry-guide` and `why-choose-brass-cz-jewelry`) stay untouched until the 90-day review, so there is something to compare against. The author name changes too, if you decide that in §8. These field edits are public, so you approve the batch and click each change through the guard. Descriptions follow the same register rule as bodies.

### 4.2 The first 12 pieces

Ordered by demand, risk and dependency. "R" rewrites an existing article and keeps its URL; "N" is a new article. Figures are 16-month Search Console totals (impressions / clicks / average position) from [`search-traffic.md`](search-traffic.md).

| # | Title idea | Type | Target questions | Evidence | Builds on and merges | Internal links | Notes |
| ---: | --- | :---: | --- | --- | --- | --- | --- |
| 1 | Does Brass Rust? Rust, Tarnish and Corrosion Explained | N | does brass rust; can brass rust; will brass rust; does brass rust in water | 12,742 impressions; "does brass rust" 7,954 at position 18.7, **no article** | New | #2, #4, Why Brass, Jewelry Care | **The pilot.** It creates a new hidden article and touches no live page, so it is the safest end-to-end test. Needs about 5 new **G** entries you approve (for example why brass doesn't rust the way iron does). Must not overlap the tarnish article |
| 2 | Does Brass Tarnish? What Happens and How Fast | R | does brass tarnish; does brass jewelry tarnish; do brass rings tarnish; tarnish vs patina | 118,760 / 147 / 7.4; the page fell from 9.6 to 13.2 | `does-brass-tarnish` + 4 merges | #1, #8, The Brockton, The Lansdowne, Jewelry Care | The biggest cluster. "How fast" only as far as a G entry supports it. Patina stays general until C-03 says whether Raw brass is coated |
| 3 | Does Brass Turn Green? Why It Happens | R | does brass turn green; does brass change colour | "does brass turn green" 19,141 / 33 / 5.1 | `does-brass-turn-green` + 1 merge (10 backlinks) | #2, #4 | Object and chemistry only; skin is #4 |
| 4 | Does Brass Turn Your Skin Green? Why, and What Helps | R | does brass turn your skin green; brass ring green finger; how to stop it | about 30,000 on the main variants; page 96,681 impressions | `does-brass-turn-your-skin-green` + 1 merge | #3, Size Guide, The Brockton, The Lansdowne | Highest health risk: no "harmless" or "skin-safe"; "stop wearing if irritation develops". "What helps" uses only the Jewelry Care habits (C entries) |
| 5 | Is Brass Jewelry Waterproof? Water, Showers and Swimming | R | is brass waterproof; can brass get wet; does brass tarnish in water | 23,847 / 121 / 5.9; the strongest page (405 clicks) | `is-brass-jewelry-waterproof` | #1, #2, Jewelry Care | **Careful refresh only**: a direct answer, claims fixed, links. "Waterproof" never describes our pieces. Position checked before and after |
| 6 | Gold-Plated Brass: What It Is and How It Wears | R | gold plated brass; is gold plated brass good; does it tarnish | 30,385 / 72 / 9.7 | `gold-plated-brass-jewelry` | #10, Why Brass, the jewelry collection | COMP-06: must state that our finishes are Raw brass and Chrome. A homepage pick |
| 7 | What Is Brass Made Of? Copper, Zinc and Alloys | R | what is brass made of; is brass a precious metal; jewelers brass | 17,709 / 8 / 29.9 | `what-is-brass-made-of` + 1 merge | Why Brass, #8 | Why Brass keeps "what is brass". Never states our alloy (C-02). The homepage "Material" pick moves here (theme PR) |
| 8 | Is Brass Good for Jewelry? Pros and Cons | R | is brass good for jewelry; brass jewelry pros and cons | 10,064 / 4 / 11.6 | `is-brass-good-for-jewelry` + 2 merges | #2, #4, #12, the jewelry collection | Fixes a title that says "What Exactly is Brass?". No durability or lifetime claims; "how long" is left to #12 |
| 9 | Brass Jewelry for Men | R | mens brass jewelry; brass jewelry men | 686 / 13 / 15.0, the best click-through rate (1.9%) | `brass-jewelry` + 1 merge | #8, #12, the jewelry collection | Takes the slot of the cleaning guide, which waits for C-05 (§2.2). No product claims beyond P entries |
| 10 | Brass vs Gold Jewelry: Colour, Cost and Wear | R | brass vs gold; brass vs gold colour; is brass gold | 7,452 / 8 / 11.0 | `brass-vs-gold-jewelry-choosing-right-metal` | #6, #7 | COMP-06. "Cost" in general terms only, no prices |
| 11 | Brass vs Bronze Jewelry: How to Tell Them Apart | R | brass vs bronze jewelry | 4,066 / 36 / 14.8; the best click-through rate of the large clusters (0.89%) | `brass-vs-bronze-jewelry-guide` | #7, #10 | A control article: only after the 90-day review |
| 12 | How Long Does Brass Jewelry Last? | R | how long does brass jewelry last; is brass durable | "how long does brass jewelry last" 1,460 at 6.4 | `mens-brass-jewelry-durability` (refresh and broaden; the handle stays) | #2, #8, #9, Jewelry Care | No lifetime or performance claims (COMP-02). The men's angle moves to #9 |

**Next, after the 12:** the cleaning guide (`how-to-clean-brass-jewelry` + 5 merges, once C-05 gives care entries), the history-of-brass rewrite (hidden since D-72; brand voice, so after you have seen several pipeline articles), the necklace article (links The Bellwoods), and brass vs silver vs copper (low demand). **Held:** the finishes explainer, ring sizing, neighbourhood names. **Blocked:** nickel, safety, earrings. **Your call:** `brass-jewelry-box-collection` (decision 11). No topic revives the old product line or its subjects.

### 4.3 Cadence

- **At most 1 piece a week** sent to you for review, **at most 4 a month**, and **at most 1 new URL a month**. Expect about 3 a month.
- The 12 pieces take about **4 months (late January to May 2027)**.
- After that, the pipeline mostly idles: monthly reports, refreshes the data asks for, and a new article only when a real gap appears. **Idling is the intended outcome**, not a failure.

---

## 5. What you provide or approve

| Item | What | Your time | New cost or tool? |
| --- | --- | --- | --- |
| Decisions | The §8 list | About 1 hour | No |
| Facts register | Approve the seed entries, then about 15 to 25 new general-brass entries before the first articles, each with its source; later, a few per article | 45 minutes, then about 10 minutes per article | No |
| Publish guard and CI job | Approve the Claude Code hook and the CI job (decision 2) | 10 minutes | A setting and a CI step, no vendor |
| Scheduled tasks | Approve 2 monthly tasks (search review, maintenance report); later, optionally, 1 weekly drafting task | 10 minutes | Uses the Claude plan |
| Search Console export | Monthly: Queries, Pages and Chart, last 3 and 16 months, into the repo backup folder or the chat | About 15 minutes a month | No |
| Article review (Gate 1) | Read the claims table and the hidden preview; answer the brief's questions if you can | **30 to 60 minutes per article** | No |
| Go live (Gate 2) | "publish &lt;handle&gt;" and the permission click, or publish in Admin | About 5 minutes per article | No |
| Byline | The author name on articles (decision 5) | Decision | No |
| Budget | Claude plan usage of about USD 20 to 45 a month equivalent | Confirm | Only if the plan runs out |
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
| **P0. Decisions** | You answer §8; Google's current pages are checked (decision 13); decisions and inputs logged | Every §8 decision is in `decisions.md` or `owner-inputs.md` | You: about 1 hour; 1 week elapsed |
| **P1. Rules, register, checker, guard** | Facts register (P, G, C) seeded from approved text; rules generated from `04` §1 and `policies/requirements.md`; topic queue with caps; `check_articles.py` with tests; about 25 bad test drafts (an uncited sentence, a number not in its entry, a cleaning method, a nickel claim about "our" ring, "gold" on a product, an old-line mention, a duplicate of the tarnish article, a placeholder, a `/collections/all` link…); the publish guard; a CI job (if approved); prompts and a README | Every bad test draft fails and every clean one passes; the 5 existing tarnish articles are flagged as duplicates of each other; the guard blocks a test publish, delete and create-without-`isPublished: false`, both in an interactive session (prompt shown) and in a scheduled run (change refused), without the mutation reaching Shopify; `check_docs.py`, `shopify theme check` and the existing tests pass | Agent: 2.5 to 3 days. You: 45 minutes on the register |
| **P2. Hidden-draft pilot** | You're told first. One hidden test article created through the connector, with summary, SEO title and description, alt text, author and the `journal` tag; then article #1 run through every step up to Gate 1 | Every field reads back as written; the hidden article isn't on the Journal page, in the sitemap or in search; you can preview it from Admin [unverified: if not, the review pack shows the rendered body instead]; the SEO fields appear in the page source when published; the review pack takes you 60 minutes or less. The test article stays hidden and is listed for you | Agent: 0.5 to 1 day |
| **P3. Metadata pass** | §4.1, one approved batch | Backups taken; every field reads back; you spot-check 3 live pages | Agent: 0.5 day. You: 45 minutes |
| **P4. Scheduled reports** | The monthly search review and maintenance report | A dry run on the 2026-11-27 export writes a report and makes no store change; the notification reaches you | Agent: 0.5 day |
| **P5. Production** | The §4 pieces at the §4.3 cadence | Every live article has a claims table, your logged approval, a backup and a repo record | Per article: sessions plus your 30 to 60 minutes |

**Total build:** about **5 to 6 agent days** over about 3 weeks of elapsed time (your answers and the holidays set the pace). Build sessions draw on the Claude plan like the theme work so far; roughly USD 50 to 150 at API prices [estimate].

**Running cost per article** (API-equivalent on Opus 5.5 at USD 4 per million input tokens, 20 per million output and 0.20 per million cached reads, from the `claude-api` reference prices cached 2026-11-03). **Assumption:** an agent session re-reads its context on every turn, so cached reads dominate; a drafting session is about 40 turns over a 100k to 150k-token context (about 5 million cached tokens, 0.2 million new input, 30k output).

| Run | Estimate |
| --- | ---: |
| Brief and draft | about USD 2.50 |
| Independent claim review | about USD 1 |
| One revision round | about USD 1 |
| Hidden draft, go-live and record | about USD 1 |
| **Per article** | **about USD 5 (3 to 12 for a big merge or extra rounds)** |
| Monthly reports | about USD 5 to 10 a month |

These are what the work would cost at API prices. On your Claude plan they draw on its usage limits instead; whether the plan covers them is an assumption checked after the first month.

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
| A made-up or unverified fact goes live | Every sentence cites an approved register entry; numbers must match their entry; independent claim review; you see the claims first. A slip is fixed from the backup the same day and the checker gets a new test |
| A false sentence made of approved words passes the checker | The claim review checks meaning against the entry; you read the claims table. The checker is a backstop, not the only line |
| Old claims carried over from the articles being merged | Rewrites show what was removed and kept; the checker runs on the new text, not the old |
| Google treats the journal as scaled content | Fewer URLs, caps, one URL per question, no date freshening, quality metrics, the stop rule (§3.4). The domain's April 2025 batch is the existing risk; this plan reduces it |
| Articles stay generic until samples exist | Said plainly in §3.4; first-hand notes added when samples arrive |
| A rewrite of a strong page loses rankings (mainly the waterproof page) | Careful refresh only; position compared before and after; restore from backup |
| Approval fatigue (you start skimming) | One piece a week at most; the claims table comes first; review time is tracked. Slow down rather than batch |
| A draft is exposed before approval | Drafts stay in hidden Shopify articles, not in the public repo |
| The agent publishes without you | The publish guard; scheduled runs can't answer the prompt; the fingerprint check; the monthly report flags live articles without a logged approval |
| The guard doesn't behave as expected | Tested in P1 before anything relies on it; until it passes, no hidden draft is created |
| The Shopify connector fails in a session, or behaves differently for article fields | Proven in the P2 pilot; every write is read back; steps are repeatable and resume from the last logged step |
| A consolidation stops halfway (an article hidden but its 301 not created) | Ordered steps, each logged; the next session resumes; each 301 is checked |
| Someone edits an article in Admin while a rewrite is in review | The session re-reads the live article before go-live and stops if it changed; you choose which version wins |
| Facts go stale (a price or supplier answer changes) | Review-by dates in the register; no prices in articles |
| Google's guidance has changed (a revision on 2026-10-01 was reported) | Checked before the build (decision 13) |
| Results can't be told apart from seasonality or Google updates | Control articles; per-URL-group sums; no verdict before 4 weeks |
| Usage runs away (a session loops) | Turn limits in the prompts; reports list runs; pausing the scheduled tasks stops everything |
| Instructions hidden in old article text or exports | Treated as data; never count as approval; every output goes through the checker and you |

---

## 8. Decisions for you

**Needed before the build starts (1 to 9):**

| # | Decision | Options | Recommendation |
| ---: | --- | --- | --- |
| 1 | **Approve the plan and its caps** | As written / change the caps / not now | **Approve:** at most 1 piece a week to you, 4 a month, 1 new URL a month, with the 90-day review |
| 2 | **Two additions to the project:** the publish guard (a Claude Code hook in `.claude/settings.json`) and a checker job in the existing CI file | Both / guard only / neither | **Both.** No new vendor or dependency. Without the guard, "nothing publishes on its own" rests on prompts only |
| 3 | **How you approve going live** | (a) your "publish &lt;handle&gt;" in a session plus the permission click, logged; (b) you publish each one yourself in Shopify Admin; (c) GitHub reviews | **(a), with (b) always open to you.** (c) can't prove it was you, because the agent uses your GitHub account |
| 4 | **Where drafts live before approval** | (a) hidden Shopify drafts, committed to the repo only after going live; (b) make the repo private and review drafts as pull requests | **(a).** It keeps drafts private without changing the repo |
| 5 | **Byline** (the author name, which also appears in the structured data) | "Parkdale Brass" / a named editor / your name | **"Parkdale Brass"**, matching the story approved without the founder's name (B-05). Also replace the staff member's personal name on the kept articles during the metadata pass |
| 6 | **A short disclosure line** | Yes / no | **Yes:** for example "Researched with AI tools and reviewed by Parkdale Brass." It is honest and answers Google's "how was this made" question [unverified] |
| 7 | **The facts register rule:** every factual sentence, including general facts about brass, needs an entry you approved | Yes / allow general facts the review session judges common knowledge | **Yes.** It costs you about 45 minutes up front and a few minutes per article, and it is the only way the fact rule holds for general chemistry too |
| 8 | **Start the E-07 rewrites now**, one cluster at a time, instead of waiting for launch step 7, with the metadata pass first in January | Now / at launch step 7 | **Now.** The jewelry is public, the articles keep losing position, and each merge's 301s are already approved (D-69) |
| 9 | **Who writes** | (a) the agent drafts, you review and add what you've seen yourself; (b) a person writes and the agent does everything else | **(a) for now.** There is no writer today, and most of the work fixes existing articles. Revisit at the 90-day review |

**Can wait until they come up (10 to 17):**

| # | Decision | Options | Recommendation |
| ---: | --- | --- | --- |
| 10 | **Nickel and safety topics** | Keep blocked / allow a general explainer | **Keep blocked** until the supplier's nickel-release test (C-02) |
| 11 | **`brass-jewelry-box-collection`** (0 impressions in 16 months; we sell no boxes) | Keep / rewrite / hide | **Hide** after a backup, with no redirect (D-16). Never deleted |
| 12 | **Article images** | Keep current images with new alt text, new articles text-only / labelled AI header images under D-75 / wait for real photography | **Keep current images with new alt text; new articles text-only** until real photos exist. The metadata pass flags any current image that looks like a product we don't sell. D-75 headers stay possible if you want them |
| 13 | **Check Google's current guidance before the build** | Allow `developers.google.com` in the environment / paste the pages / skip | **Allow the host** (read-only pages; a one-line environment change you approve) |
| 14 | **Scheduled drafting** | On demand only / weekly after the first 3 articles | **On demand first, weekly after 3 clean articles**, hidden drafts only |
| 15 | **Search Console data** | Monthly export / API access now | **Monthly export.** Decide on the API at the 90-day review |
| 16 | **n8n** | Not used / use for Search Console monitoring later | **Not used.** Revisit only if API monitoring is wanted and Claude Code can't hold a Google credential |
| 17 | **The homepage "Material" pick** moves from the merged article to `what-is-brass-made-of` at that merge | Yes / no | **Yes**, as a theme PR at piece #7 |
