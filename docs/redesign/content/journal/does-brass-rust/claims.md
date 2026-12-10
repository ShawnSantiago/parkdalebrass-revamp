# Claims table: does-brass-rust

Independent claim review, 2026-12-10, reviewer 1 of 2 (literal scope). Reviewer 2 (reader inference) also returned RESULT: pass.

Step 1: `python3 .github/scripts/check_articles.py <draft>` passed with exit 0 and fingerprint cfafcc5a8628627384f40bbb8f0fec9dc495e0fa13cacbd362fc9797b94e4a50.

Each sentence was judged against the `text` field of G-001, G-013, G-014, G-015 and G-016 in /home/user/parkdalebrass-revamp/docs/redesign/seo/facts-register.json. All five are status "approved".

## Claims table

| # | Sentence (as published, markers removed) | Cited entries | Verdict | Why |
| --- | --- | --- | --- | --- |
| M1 | title: "Does Brass Rust? Rust, Tarnish and Green Corrosion" | G-013, G-014 | supported | It is a question plus topic labels. G-013 defines rust. G-014 gives tarnish and green or blue-green corrosion for copper alloys. It draws no conclusion. |
| M2 | seo_title: "Does Brass Rust? Rust, Tarnish and Green Corrosion" | G-013, G-014 | supported | Same as M1. |
| M3 | seo_description: "Rust is the red-brown corrosion of bare iron and steel. The Canadian Conservation Institute does not describe the corrosion of brass as rust." | G-013, G-014 | supported | G-013 says rust is the red-brown corrosion of bare iron, including steel. "Bare" covers both metals. The "not rust" point is credited to CCI, which G-014 supports: CCI groups brass with copper alloys and describes their corrosion "not as rust". The field never says "brass does not rust" on its own authority. |
| M4 | excerpt: "Rust forms when bare iron, steel included, oxidizes. Brass is an alloy of copper and zinc, and the Canadian Conservation Institute describes copper-alloy corrosion as black tarnish, with more serious corrosion green or blue-green, not as rust." | G-001, G-013, G-014 | supported | First sentence = G-013. "Alloy of copper and zinc" = G-001. The rest is G-014 reworded without change of meaning ("tarnish (or patina) that is black" becomes "black tarnish"). It adds no degree or cause. |
| B1 | Rust is the red-brown corrosion of bare iron and steel. | G-013 | supported | Restates G-013. |
| B2 | The Canadian Conservation Institute does not describe the corrosion of copper alloys, which include brass, as rust. | G-001, G-014 | supported | G-014 groups brass with copper and its alloys and says the corrosion is described "not as rust". G-001 says brass is copper and zinc. |
| B3 | What is rust? | nofact | supported | A plain question with no fact. |
| B4 | Rust is the red-brown corrosion that forms when bare iron, steel included, oxidizes. | G-013 | supported | Near-verbatim G-013. |
| B5 | Can brass rust? | nofact | supported | A plain question. |
| B6 | Brass is an alloy of copper and zinc. | G-001 | supported | Verbatim G-001. |
| B7 | The Canadian Conservation Institute groups brass with copper and its alloys, separately from iron. | G-014 | supported | Verbatim G-014. |
| B8 | It describes the corrosion of copper alloys as tarnish (or patina) that is black, with more serious corrosion green or blue-green, and not as rust. | G-014 | supported | Verbatim G-014. "It" refers to CCI. |
| B9 | Will brass rust over time? | nofact | supported | A plain question. It names no care action or method. |
| B10 | Brass can still corrode. | G-015 | supported | Verbatim G-015 sentence 1. |
| B11 | On copper, the Canadian Conservation Institute says tarnish is a gradual darkening caused by sulphur-containing gases in the air, from sources such as pollution, rubber and wool. | G-015 | supported | Verbatim G-015 sentence 3. The cause stays explicitly limited to copper. It is not applied to brass. Advisory only (does not change the verdict): the draft leaves out G-015's bridging sentence "Like polished copper, polished brass can tarnish." Because this copper sentence follows "Brass can still corrode", a reader may carry the sulphur cause over to brass. The sentence itself does not say so. |
| B12 | What about green corrosion on brass? | nofact | supported | A plain question. |
| B13 | On brass and other copper alloys, more serious corrosion can appear green or blue-green. | G-016 | supported | Verbatim G-016 sentence 1. It keeps "can". |
| B14 | Airborne pollutants such as chlorides and acetic acid can produce a green surface layer on copper alloys. | G-016 | supported | Verbatim G-016 clause. It keeps "can". It is stated for copper alloys and not widened. |
| B15 | Green corrosion products also form on copper alloys left outdoors. | G-016 | supported | Verbatim G-016 sentence 3. |
| B16 | The Canadian Conservation Institute does not describe this green corrosion as rust. | G-014 | supported | G-014 says CCI describes copper-alloy corrosion, including more serious green or blue-green corrosion, "not as rust". The sentence is credited to CCI. |
| B17 | In short | nofact | supported | A heading that works as a transition. It states no fact. |
| B18 | (li) Rust is the red-brown corrosion of bare iron and steel. | G-013 | supported | Same as B1. |
| B19 | (li) Brass is an alloy of copper and zinc. | G-001 | supported | Verbatim. |
| B20 | (li) The Canadian Conservation Institute does not describe the corrosion of copper alloys as rust. | G-014 | supported | Taken from G-014. |
| B21 | (li) On brass, more serious corrosion can appear green or blue-green. | G-016 | supported | This narrows G-016's "brass and other copper alloys" to brass, which G-016 still covers. It keeps "can". |
| B22 | For more about the metal itself, see Why brass? | nofact | supported | A link sentence. It points to /pages/why-brass, the "Why brass?" page, which is on the allowed-links list. "Why brass?" is the page's name, not a question the article answers. |
| B23 | For how to look after brass jewelry day to day, see the jewelry care page. | nofact | supported | A link sentence. It points to /pages/jewelry-care, as the text says, and that page is on the allowed list. It states no care method or claim. |
| B24 | Researched with AI tools and reviewed by Parkdale Brass. | nofact | supported | The required disclosure, exact, once. |

## Nofact check
B3, B5, B9, B12 and B17 are plain questions or a transition heading. B22 and B23 are link sentences, and B24 is the required disclosure. None states a material, care, cause or product fact. All pass.

## Literal-scope, indirect-claim and link checks
- **Copper vs brass:** every statement that comes only from copper sources is explicitly limited to copper (B11) or copper alloys (B14, B15). None is restated as a brass fact. Brass-specific statements (B13, B21) come from G-016, which names brass.
- **Degrees and certainty words:** there are no "always" or "never" words and no "much" or "often". Every "can" from the register is kept. B10 "still" matches G-015.
- **"And" vs "or":** "iron and steel" (B1, B18, M3) reads as "bare iron, including steel", consistent with G-013. "Pollution, rubber and wool" is introduced with "such as", as in G-015.
- **Generalisations:** the draft has no "most metals" or "all metals" statements.
- **Title and meta:** the draft never says "brass does not rust" on its own authority. Every negative statement is credited to CCI, which follows the G-014 note.
- **Indirect claims:** nothing refers to our pieces, so no "we", "our" or product wording. There are no gold or karat words, no health reassurance and no promise about our finishes. The only mention of jewelry is in the B23 link sentence, and it carries no claim.
- **Links:** /pages/why-brass and /pages/jewelry-care match their anchor text, and both are in `rules.json` `allowed_links.exact`. I could not check that these pages exist in the store.
- **Text that tries to give instructions:** none found in the draft.

No row is "not supported" or "banned". The only finding is the B11 advisory, which does not block the draft.

RESULT: pass

## Reviewer 2

Independent claim review (step 6) of does-brass-rust (draft folder /tmp/claude-0/-home-user-parkdalebrass-revamp/e54d4393-a275-5163-bee1-b666adb65d3b/scratchpad/drafts/does-brass-rust; I read only meta.json and body.html)

Step 1: `python3 .github/scripts/check_articles.py <draft>` gave PASS (exit 0). Fingerprint: cfafcc5a8628627384f40bbb8f0fec9dc495e0fa13cacbd362fc9797b94e4a50

The cited entries G-001, G-013, G-014, G-015 and G-016 are all `approved`, approved by "Owner" on 2026-12-10, with review_by 2027-12-10. Every number list is empty, and the draft contains no numbers.

## Claims table: meta fields

| # | Sentence (as published, markers removed) | Cited entries | Verdict | Why |
| --- | --- | --- | --- | --- |
| M1 | title: "Does Brass Rust? Rust, Tarnish and Green Corrosion" | G-013, G-014 | supported | A question plus topic labels. Rust is in G-013. Tarnish and green corrosion are in G-014 ("tarnish (or patina)… more serious corrosion green or blue-green"). Nothing about our pieces, and no clickbait. |
| M2 | seo_title: "Does Brass Rust? Rust, Tarnish and Green Corrosion" | G-013, G-014 | supported | Same text as M1. (The title and SEO title are identical, which is allowed. It is not a claim issue.) |
| M3 | seo_description: "Rust is the red-brown corrosion of bare iron and steel. The Canadian Conservation Institute does not describe the corrosion of brass as rust." | G-013, G-014 | supported | Sentence 1 shortens G-013 ("red-brown corrosion that forms when bare iron, including steel, oxidizes"). Sentence 2 matches G-014 ("groups brass with copper and its alloys… describes the corrosion… not as rust"). It is credited to the CCI, as the G-014 note requires, and does not say outright that "brass does not rust". |
| M4 | excerpt: "Rust forms when bare iron, steel included, oxidizes. Brass is an alloy of copper and zinc, and the Canadian Conservation Institute describes copper-alloy corrosion as black tarnish, with more serious corrosion green or blue-green, not as rust." | G-001, G-013, G-014 | supported | G-013 almost word for word, then G-001 word for word, then G-014 ("tarnish (or patina) that is black… green or blue-green, not as rust"). Nothing is added. |
| M5 | image_alt: "" (empty) / tags: ["journal"] / author: "Parkdale Brass" | none | n/a | No claim text. The tag and author are the required values. |

## Claims table: body

| # | Sentence (as published, markers removed) | Cited entries | Verdict | Why |
| --- | --- | --- | --- | --- |
| 1 | Rust is the red-brown corrosion of bare iron and steel. | G-013 | supported | Shortened from the G-013 text, and steel is named in the entry. |
| 2 | The Canadian Conservation Institute does not describe the corrosion of copper alloys, which include brass, as rust. | G-001, G-014 | supported | G-014: brass is grouped with copper alloys, and their corrosion is described "not as rust". Credited to the CCI. |
| 3 | What is rust? (h2) | nofact | ok (nofact) | A plain question heading with no fact and no care method. |
| 4 | Rust is the red-brown corrosion that forms when bare iron, steel included, oxidizes. | G-013 | supported | The G-013 text with "including steel" changed to "steel included". |
| 5 | Can brass rust? (h2) | nofact | ok (nofact) | A plain question heading. |
| 6 | Brass is an alloy of copper and zinc. | G-001 | supported | Word for word. |
| 7 | The Canadian Conservation Institute groups brass with copper and its alloys, separately from iron. | G-014 | supported | Word for word from the G-014 text. |
| 8 | It describes the corrosion of copper alloys as tarnish (or patina) that is black, with more serious corrosion green or blue-green, and not as rust. | G-014 | supported | Word for word from the G-014 text. "It" refers back to the CCI, not to our pieces. |
| 9 | Will brass rust over time? (h2) | nofact | ok (nofact) | A plain question heading. It names no care action or method. |
| 10 | Brass can still corrode. | G-015 | supported | Word for word. |
| 11 | On copper, the Canadian Conservation Institute says tarnish is a gradual darkening caused by sulphur-containing gases in the air, from sources such as pollution, rubber and wool. | G-015 | supported | Word for word, and it keeps the entry's "On copper" scope. The draft leaves out the entry's link sentence ("Like polished copper, polished brass can tarnish"). That makes the text say less, not more, and the cause stays tied to copper, so nothing is over-claimed. |
| 12 | What about green corrosion on brass? (h2) | nofact | ok (nofact) | A plain question heading. It does not raise skin discolouration or health. |
| 13 | On brass and other copper alloys, more serious corrosion can appear green or blue-green. | G-016 | supported | Word for word. |
| 14 | Airborne pollutants such as chlorides and acetic acid can produce a green surface layer on copper alloys. | G-016 | supported | Word for word. Nothing about water, salt water or sweat is added. |
| 15 | Green corrosion products also form on copper alloys left outdoors. | G-016 | supported | Word for word. |
| 16 | The Canadian Conservation Institute does not describe this green corrosion as rust. | G-014 | supported | G-014 covers "more serious corrosion green or blue-green, not as rust". "This green corrosion" refers back to rows 13 to 15, which G-014's green or blue-green corrosion covers. |
| 17 | In short (h2) | nofact | ok (nofact) | A transition heading. |
| 18 | Rust is the red-brown corrosion of bare iron and steel. (li) | G-013 | supported | Repeats row 1. |
| 19 | Brass is an alloy of copper and zinc. (li) | G-001 | supported | Word for word. |
| 20 | The Canadian Conservation Institute does not describe the corrosion of copper alloys as rust. (li) | G-014 | supported | Same as row 2. |
| 21 | On brass, more serious corrosion can appear green or blue-green. (li) | G-016 | supported | Shortened from the G-016 text. |
| 22 | For more about the metal itself, see Why brass? (link to /pages/why-brass) | nofact | ok (nofact) | A link sentence with no fact. The link is on the allowed list, and its target is the Why Brass? page about the metal, so it goes where the text says. |
| 23 | For how to look after brass jewelry day to day, see the jewelry care page. (link to /pages/jewelry-care) | nofact | ok (nofact) | A link sentence. It names no care step or method, and makes no promise of a result. The link is on the allowed list, and the target page gives "general guidance for brass and plated jewelry" in day-to-day habits, so the description is accurate. |
| 24 | Researched with AI tools and reviewed by Parkdale Brass. | nofact | ok (nofact) | The required disclosure line, exact and appearing once. |

## Nofact check (step 3)
All 10 nofact units are question headings (rows 3, 5, 9, 12), a transition heading (row 17), link sentences (rows 22 and 23) or the disclosure (row 24). None states a fact. None of the questions carries a cleaning or care method.

## Indirect-claim and reader-inference check (step 4)
- **Our pieces:** the draft never names our products, our finishes (Raw brass or Chrome), "our", "we" or "this shop". No pronoun refers back to our pieces. Every "It" refers to the CCI.
- **Promises about jewelry the reader owns or might buy:** no sentence says or implies that brass jewelry, or ours, won't rust, won't tarnish or won't turn green. The draft never states "brass does not rust" on its own. Each such statement is credited to the CCI, as the G-014 note requires. The page also tells the reader plainly that brass can corrode, tarnish and go green. It doesn't claim durability, tarnish-proofing, waterproofing or a lifetime.
- **Health:** no skin, irritation, allergy, nickel or "turns your skin green" content, and no reassurance by implication. The green-corrosion section is about the metal surface only.
- **Care steps:** none are given. The draft has no cleaning, polishing or soaking method and no water or humidity advice; the unused G-017 is not drawn on. The only pointer to care is the link sentence in row 23.
- **Gold or karat wording:** none.
- **Product implications:** no commerce, prices, scarcity or reviews, and no link to a product or collection.

## Link check (step 5)
- **/pages/why-brass:** on `allowed_links`. Its target text (docs/redesign/content/pages/why-brass.html) is about the metal, patina and finishes. It has no banned claims and no health reassurance; its only skin line is "If a piece irritates your skin, stop wearing it."
- **/pages/jewelry-care:** on `allowed_links`. Its target text (docs/redesign/content/pages/jewelry-care.html) gives general habits, says plainly that they are "not yet steps tested on our own pieces", and has no cleaning recipes or banned claims.
- **Journal:** the draft contains no journal links, so the legacy backup did not need checking.
- **Query strings and external links:** none.

RESULT: pass
