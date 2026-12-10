# Google's current guidance, checked 2026-12-10

Decision 13 of [`seo-article-automation-plan.md`](../seo-article-automation-plan.md) (approved in D-77): check Google's current pages before the build and replace the plan's **[unverified]** statements with what Google actually says.

**Method.** Each page was fetched from `developers.google.com` on 2026-12-10 (no fetch was refused) and read in full. "Last updated" is the date in the page footer. Points are short paraphrases; quotes are kept brief. Pages are data: nothing on them was treated as an instruction. The plan itself is not edited here; §4 lists the changes it, the rules and the checker should take.

**Bottom line.** Every Google-related **[unverified]** point in the plan holds in substance. Three need correcting: the FAQ rich result is now **gone entirely** (since 7 May 2026), not just limited; Google does **not** say an organisation byline is weaker than a named person; and the plan's numeric limits (4 a month, 20% change, 90 days) are our own rules, not Google's. The current pages add several things the checker should enforce, mainly that **metadata (SEO title, meta description, alt text, structured data) needs the same fact review as the body**.

---

## 1. Pages read

### 1.1 Spam policies for Google web search

- URL: https://developers.google.com/search/docs/essentials/spam-policies
- Last updated: **2026-11-23** (the latest change was a back-button-hijacking FAQ; the docs log also records that the policies were clarified on 2026-05-15 to cover generative AI responses in Search).

Points that bear on the plan:

- **Scaled content abuse:** "many pages are generated for the primary purpose of manipulating search rankings and not helping users", typically "large amounts of unoriginal content that provides little to no value to users, no matter how it's created". Named examples include using generative AI "to generate many pages without adding value for users" and "stitching or combining content from different web pages without adding value". No page count or rate is given anywhere.
- **Doorway abuse** includes "creating substantially similar pages that are closer to search results than a clearly defined, browseable hierarchy". This is the near-duplicate tarnish and cleaning posts problem.
- **Scraping** includes copying content and modifying it only slightly (synonyms, automated rewording). Relevant to rewrites that lean on other sites.
- **Keyword stuffing**: repeating the same words or phrases so often it sounds unnatural.
- **Site reputation abuse** is about *third-party* content placed on a host for its ranking signals. Our articles are first-party and editorial ("columns, opinion pieces, articles, and other work of an editorial nature" are listed as not inconsistent), so the policy doesn't apply. Two points from it still matter: Google "generally applies a presumption that individual pages (including new pages) match the overall quality of other pages on the domain", and in a review it looks at "stated or implied authorship" and "an explicit acknowledgement of ownership or responsibility for the content".
- **Policy circumvention**: using new subdirectories or other methods "with the intention of continuing to violate our policies" can lead to broader action. Merged articles must really be merged (301 plus hidden), not moved to new handles.
- The policies now also cover "attempting to manipulate generative AI responses in Google Search".

### 1.2 Google Search Essentials

- URL: https://developers.google.com/search/docs/essentials
- Last updated: **2025-12-10**

- Key best practices: create helpful, reliable, people-first content; use the words people search for in prominent places (title, main heading, alt text, link text); make links crawlable. Nothing new for this plan beyond the pages below.

### 1.3 Google Search's guidance on using generative AI content on your website

- URL: https://developers.google.com/search/docs/fundamentals/using-gen-ai-content
- Last updated: **2026-12-01**. The docs updates log records a revision on **2026-10-01**: "Updated the using generative AI content guide with information from the Search Quality Raters guidelines."

- Generative AI is "particularly useful when researching a topic, and to add structure to original content", but generating "many pages without adding value for users may violate" the scaled content abuse policy.
- Points to the Search Quality Rater Guidelines sections on scaled content abuse (4.6.5) and main content made "with little to no effort, little to no originality, and little to no added value" (4.6.6). Rater ratings "don't directly influence ranking".
- **Accuracy:** models "don't retrieve facts, but predict a likely sequence of words", so "it is critical to manually factcheck and review all AI-generated content for accuracy and trustworthiness before publishing". **This review "also applies to metadata like `<title>` elements, meta description elements, structured data, and alternate texts for images".**
- **Context:** "consider adding information on how your content was created", such as background on how automation was used, and image metadata.
- For ecommerce, Merchant Center requires AI-generated images to carry IPTC `TrainedAlgorithmicMedia` metadata, and AI-generated product titles and descriptions to be labelled as AI-generated. This concerns product data and feeds, not journal articles, but it applies if the pipeline ever touches product text.

### 1.4 Google Search's guidance about AI-generated content (blog post and FAQ)

- URL: https://developers.google.com/search/blog/2023/02/google-search-and-ai-content
- Posted **2023-02-08**; no last-updated stamp. Still linked from the current pages as "our blog post and FAQ".

- "Appropriate use of AI or automation is not against our guidelines"; using it "with the primary purpose of manipulating ranking" is spam.
- "Using AI doesn't give content any special gains. It's just content."
- Bylines: "consider having accurate author bylines when readers would reasonably expect it".
- Disclosures: "useful for content where someone might think 'How was this created?'".
- "Giving AI an author byline is probably not the best way" to make AI involvement clear.
- On health and similar topics, systems "place an even greater emphasis on signals of reliability".

### 1.5 Creating helpful, reliable, people-first content

- URL: https://developers.google.com/search/docs/fundamentals/creating-helpful-content
- Last updated: **2026-10-05**

- Self-assessment questions include: original information or analysis; "insightful analysis or interesting information that is beyond the obvious"; if drawing on other sources, adding "substantial additional value and originality" rather than rewriting them; a title that is "a descriptive, helpful summary" and avoids "exaggerating or being shocking"; no "easily-verified factual errors"; not "mass-produced".
- Warning signs: "using extensive automation to produce content on many topics"; "writing to a particular word count" ("No, we don't" have a preferred count); "changing the date of pages to make them seem fresh when the content has not substantially changed"; "adding a lot of new content or removing a lot of older content primarily because you believe it will help your search rankings overall by somehow making your site seem 'fresh'" ("No, it won't").
- **Main content** (new section from the rater guidelines): raters judge **effort**, **originality**, **talent or skill** and **accuracy**. "Using generative AI to produce large amounts of text without manual oversight or curation represents little to no effort", and "attribution or giving credit to other sources doesn't replace the need for original effort". YMYL topics "must be highly accurate and consistent with established expert consensus".
- **E-E-A-T:** trust matters most; more weight on YMYL topics (health, safety).
- **Who:** is it self-evident who authored the content; do pages carry a byline where one is expected; do bylines "lead to further information about the author". "We strongly encourage adding accurate authorship information." Fabricating creator profiles ("AI-generated headshots, made-up names, or false credentials") is deception and "a signal of a low-quality page".
- **How:** for automated or AI-assisted content, is the use of automation "self-evident to visitors through disclosures or in other ways", is there background on how it was used, and why it was useful. Add disclosures "when it would be reasonably expected".
- **Why:** the content should exist primarily to help people; automation used "for the primary purpose of manipulating search rankings" is a spam violation.

### 1.6 Article structured data (Article, NewsArticle, BlogPosting)

- URL: https://developers.google.com/search/docs/appearance/structured-data/article
- Last updated: **2026-09-08**

- No required properties; recommended: `author`, `author.name`, `author.url`, `dateModified`, `datePublished`, `headline`, `image`.
- `author` is **Person or Organization**. "Use the Person type for people, and the Organization type for organizations. Don't use the Thing type, and don't use the wrong type." For an organization, `author.url` can link to the organization's home page.
- `author.name` holds only the name: no "posted by", job title or publisher name.
- Images must "represent the marked up content".
- Violating the structured data guidelines can lead to a manual action.

### 1.7 Influencing your title links in search results

- URL: https://developers.google.com/search/docs/appearance/title-link
- Last updated: **2025-12-10**

- Every page needs a descriptive, concise `<title>`; no length limit, but long titles are truncated.
- Avoid keyword stuffing ("no reason to have the same words or phrases appear multiple times") and repeated or boilerplate titles; each page needs distinct text.
- Brand concisely: the site name at the start or end with a delimiter.
- Make the main title clear (the first visible `<h1>`); Google may rewrite a title link that is inaccurate, half-empty or doesn't match the visible title.

### 1.8 Control your snippets in search results (meta descriptions)

- URL: https://developers.google.com/search/docs/appearance/snippet
- Last updated: **2026-04-20**

- Snippets come mainly from page content; Google uses the meta description when it describes the page better.
- No length limit (truncated to the device width).
- **Unique** descriptions per page; identical or similar descriptions aren't helpful. Long keyword strings make poor descriptions. Programmatic descriptions are fine if "human-readable and diverse".
- "Read more" deep links need content visible on load, not hidden in tabs or accordions.

### 1.9 FAQ rich results

- URL tried: https://developers.google.com/search/docs/appearance/structured-data/faqpage, which now **redirects** to https://developers.google.com/search/updates#removing-faq-rich-result (updates page last updated **2026-12-09**).
- Background: https://developers.google.com/search/blog/2023/08/howto-faq-changes (posted 2023-08-08).

- 2023-08-08: FAQ rich results limited to "well-known, authoritative government and health websites".
- **2026-05-08 log entry:** "This feature will no longer appear in Google Search starting May 7, 2026."
- **June 2026 log entry:** documentation removed because "the FAQ rich result feature is no longer shown in Google Search results".

### 1.10 Optimizing for generative AI features in Google Search (AI optimization guide)

- URL: https://developers.google.com/search/docs/fundamentals/ai-optimization-guide
- Last updated: **2026-12-02** (added 2026-05-15, consolidated 2026-12-02)

- "Create valuable, non-commodity content." Commodity content "is often based on common knowledge, which could originate from anyone"; non-commodity content gives "unique expert or experienced takes". A "first-hand review provides a unique perspective"; don't "recycle what others on the internet have already said, or could easily be produced by a generative AI model".
- "Keep important information accurate and up to date."
- **Separate pages per query variation:** creating "separate content for every possible variation of how people might search ... primarily to manipulate rankings or generative AI responses ... violates Google's scaled content abuse spam policy."
- Things to ignore: llms.txt and special markup, "chunking" content, rewriting for AI, chasing long-tail variants. "There's no ideal page length." Structured data isn't required for AI features but still helps rich results.

### 1.11 Redirects and Google Search (for the E-07 merges)

- URL: https://developers.google.com/search/docs/crawling-indexing/301-redirects
- Last updated: **2026-11-16**

- Use a permanent server-side redirect (301 or 308) when a page has moved for good; Google shows the target in results. Consistent with D-69.

**Not found:** Google has no separate page on author pages or bylines beyond the "Who" section (§1.5), the Article author best practices (§1.6) and the 2023 FAQ (§1.4). `developers.google.com/search/blog/authors` lists Google's own blog authors and isn't guidance.

---

## 2. Plan statements marked [unverified]

From `grep -n unverified docs/redesign/seo-article-automation-plan.md` on 2026-12-10, plus the related risk-table row.

| Plan line | Plan statement | Verdict | What Google says now |
| ---: | --- | --- | --- |
| 9 | Google's pages couldn't be fetched; Google points come from model knowledge, checked before the build | **Resolved** | All pages fetched and read on 2026-12-10 (§1) |
| 15 | 30 articles in 8 days, with 5 near-identical tarnish and 5 cleaning posts and no metadata, "is the pattern Google's scaled-content spam policy targets" | **Confirmed, with a wording change** | Scaled content abuse covers many unoriginal, low-value pages made for rankings "no matter how it's created" (§1.1); separate pages per query variation are named as a violation (§1.10); doorway abuse names "substantially similar pages" (§1.1). Whether this journal *is* in violation is Google's call, and there is no manual action. Say "matches the risk factors of" rather than "is the pattern targeted" |
| 88 | "Google limited FAQ rich results to government and health sites in 2023" | **Changed** | True for 2023, but out of date: FAQ rich results **stopped showing for all sites on 7 May 2026** and the documentation was removed in June 2026 (§1.9). The plan's conclusion (no FAQPage markup) is now stronger: the markup does nothing |
| 151 | Guardrail row "Google's scaled-content policy": caps of 4 pieces and 1 new URL a month; no new handle that overlaps an existing article's questions | **Confirmed; caps are ours** | The overlap rule matches the AI optimization guide's "separate content for every possible variation" warning (§1.10) and doorway abuse (§1.1). Google gives **no numeric limit**; the caps are the plan's own safety margin and should be labelled that way |
| 155 | §3.4 heading: "Google's quality bar, applied honestly" | **Confirmed in general** | See the rows below |
| 157 | "Google says AI use isn't itself the problem; producing many pages without adding value is" | **Confirmed** | §1.3, §1.4: "Appropriate use of AI or automation is not against our guidelines"; generating "many pages without adding value" may violate scaled content abuse |
| 159 | Volume: caps, 30 to about 16 URLs, one URL per search question | **Confirmed; one nuance** | One URL per question matches §1.10. Nuance: the helpful-content page warns against "removing a lot of older content primarily because you believe it will help your search rankings" (§1.5). The merges are justified because they remove duplicate answers for readers; describe them that way, not as a ranking trick |
| 160 | Originality: mostly common questions; first-hand notes from the owner are the best reason to refresh; until samples exist, expect gains from titles, consolidation and clearer answers | **Confirmed and strengthened** | §1.10 calls common-knowledge content "commodity content" and asks for first-hand, experienced takes; §1.5 rates effort and originality and says attribution "doesn't replace the need for original effort". Register-only general brass facts are, by design, commodity content |
| 161 | Who: honest byline; "an organisation name is weaker than a named person with relevant experience" | **Partly changed** | Google asks for **accurate** bylines where readers expect one, ideally leading to more information about the author (§1.5), and the Article markup accepts an **Organization** author (§1.6). Google does **not** say an organisation byline is weaker. It does say fabricated people, headshots or credentials are deception (§1.5). "Parkdale Brass" (D-77 item 5) is consistent; drop the "weaker" claim or mark it as our opinion |
| 162 | How: a short disclosure line | **Confirmed** | §1.3, §1.4, §1.5 "How": disclose automation "when it would be reasonably expected"; don't make AI the author |
| 163 | No word counts, no freshening; dates change only with a real change (at least about 20% of the body or a factual fix; at most one refresh per article per 90 days) | **Confirmed; thresholds are ours** | "No, we don't" have a preferred word count; changing dates "when the content has not substantially changed" is a warning sign (§1.5). The 20% and 90-day figures are not Google's; keep them as our rule and label them so |
| 233 | P2: the owner can preview a hidden article from Shopify Admin | **Not a Google item** | Out of scope here; stays [unverified] until the P2 pilot (Shopify behaviour) |
| 319 | Decision 6: a disclosure line "answers Google's 'how was this made' question" | **Confirmed** | §1.5 "How": "Is the use of automation, including AI-generation, self-evident to visitors through disclosures"; §1.4 FAQ. The D-77 line "Researched with AI tools and reviewed by Parkdale Brass." fits. Google also asks *why* automation was useful; optional |
| 301 (not marked) | Risk row: "a revision on 2026-10-01 was reported" | **Confirmed** | The docs log records the 2026-10-01 update of the generative AI content guide with rater-guideline material; the page has been updated again since (2026-12-01) |

---

## 3. Points the plan doesn't cover yet

1. **Metadata needs the same fact review as the body** (§1.3). The plan applies the register rule to descriptions (§4.1) but should name every field: SEO title, meta description, excerpt (summary), image alt text, and any structured data.
2. **Distinct titles and descriptions per page** (§1.7, §1.8): no duplicates, no boilerplate, no keyword lists or repeated words. No hard length limit exists.
3. **Titles must not exaggerate or shock** (§1.5).
4. **Author markup type** (§1.6): an organisation author must be typed `Organization`, not `Person`. The theme outputs `{{ article | structured_data }}` (`sections/main-article.liquid` line 316); what Shopify emits for the author `@type` with a "Parkdale Brass" byline isn't confirmed. If it's `Person`, that is "the wrong type".
5. **Byline leads somewhere** (§1.5): the byline should link to Our Story, the About page, or the home page.
6. **No fabricated people** (§1.5): no invented names, headshots, credentials or "our expert" style authority claims.
7. **Health topics carry more weight** (§1.4, §1.5): supports keeping #4 (skin turning green) strict and nickel and safety blocked.
8. **Images must represent the content** (§1.6), and Merchant Center labelling applies to AI product data and images (§1.3). The plan's no-generation rule (decision 12) covers this; never route product descriptions through this pipeline without a new decision.
9. **Policy circumvention** (§1.1): a merged article must not reappear under a new handle.
10. Spam policies now also cover manipulating generative AI answers in Search (§1.1). No change needed; the plan doesn't target AI answers.

---

## 4. Recommended changes

### 4.1 To the plan (for the agent that maintains it; not edited here)

1. Line 15: "matches the risk factors of Google's scaled content abuse policy" instead of "is the pattern ... targets". Remove [unverified]; cite this file.
2. Line 88: "Google stopped showing FAQ rich results on 7 May 2026 (they were limited to government and health sites from 2023)". Remove [unverified].
3. Line 151 and §3.4 (lines 159 and 163): label the 4-a-month, 1-new-URL, 20% and 90-day limits as **our own** rules; Google gives no numbers. Remove [unverified].
4. Line 161: replace "an organisation name is weaker than a named person" with Google's actual point: bylines must be accurate, should lead to more about the author, and must never be fabricated. A named reviewer can still be added later if a real person with relevant knowledge reviews the articles.
5. Line 159: say the E-07 merges are for readers (duplicate answers merged, 301s), since Google warns that removing content *to look fresh* doesn't help.
6. Line 319 and line 301: mark as confirmed by this file.
7. P2 acceptance check (line 233): add "the article's structured data shows `author` as `Organization` named 'Parkdale Brass' with a URL; if Shopify emits `Person`, raise a theme PR (owner approval) and log it". Keep the Admin-preview [unverified]; it's a Shopify question.

### 4.2 To `rules.json`

1. `metadata_fields`: `seo_title`, `seo_description`, `summary` (excerpt), `image_alt`, `title`. Every banned-phrase, claim, gold, legacy, fake-commerce, health and spelling rule runs on these too.
2. `title_rules`: clickbait and exaggeration words that fail in a title (for example "shocking", "you won't believe", "secret", "ultimate", "best ever", "must-have", "guaranteed"); a content word repeated more than twice in one title fails as keyword stuffing.
3. `length_guidance` (warnings only, never failures): SEO title over about 60 characters, meta description over about 160 or under about 70. Google sets no limit (§1.7, §1.8).
4. `authorship`: the author must be exactly "Parkdale Brass"; fail on invented-authority phrases ("our expert", "our jeweller", "gemologist", "metallurgist", "certified", "Dr.", "PhD", "chemist") unless a P entry supports them; AI is never the author.
5. `disclosure`: the exact approved line from D-77 item 6, required once per article.
6. `markup`: no `<script>`, `ld+json`, `FAQPage`, `HowTo`, `Review` or `AggregateRating` in an article body.
7. `topic_overlap`: keep the duplicate-question rule; a new handle whose target queries are variants of an existing article's queries fails (§1.10).

### 4.3 To `check_articles.py` and its tests

1. Run the full rule set on every metadata field, not only the body; add bad fixtures for a banned claim in the meta description, "gold" in alt text, and an uncited number in the excerpt.
2. Fail duplicate SEO titles or meta descriptions across the draft and `live-articles.json` (and across drafts in one run); add a fixture.
3. Fail keyword-stuffed or clickbait titles; warn (exit 0) on length.
4. Fail any author other than "Parkdale Brass", any invented-authority phrase, a missing or altered disclosure line, and any script or JSON-LD in the body.
5. Keep the date-freshening rule, with a comment that the thresholds are project rules, not Google's.

### 4.4 To the prompts

1. `brief.md`: add a required field "What is non-commodity here?" (first-hand notes, a clear statement of what is and isn't known about our pieces, or "none yet"), and say that metadata is drafted and cited like the body.
2. `claim-review.md`: the claims table covers the SEO title, meta description, excerpt and alt text as well as the body.
3. `maintenance-report.md`: flag duplicate titles and descriptions across the journal, bylines that aren't "Parkdale Brass", a missing disclosure line, and structured data whose author type is wrong (once the storefront host is allowed).
4. `monthly-search-review.md`: never propose a new URL for a query variant of an existing article; propose a section in that article instead.
