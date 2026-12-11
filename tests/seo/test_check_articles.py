"""Tests for .github/scripts/check_articles.py (SEO article pipeline, D-77, plan §6.1 P1).

Run: python3 -m unittest discover -s tests/seo -v
The fixture register (tests/seo/fixtures/register.json) marks entries approved for tests
only; the real register in docs/redesign/seo/ is never marked approved by a test.
"""
import json
import pathlib
import shutil
import subprocess
import sys
import tempfile
import unittest

ROOT = pathlib.Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / ".github" / "scripts"))
import check_articles as ca  # noqa: E402

FIXTURES = ROOT / "tests" / "seo" / "fixtures"
GOOD = FIXTURES / "drafts" / "good"
BAD = FIXTURES / "drafts" / "bad"
SCRIPT = ROOT / ".github" / "scripts" / "check_articles.py"
TARNISH = ["does-brass-tarnish", "does-brass-jewelry-tarnish", "will-brass-jewelry-tarnish",
           "brass-tarnish-jewelry-changes-color", "brass-jewelry-tarnish"]


def rules_for(draft_dir, others=()):
    expected = json.loads((draft_dir / "expected.json").read_text()) if (draft_dir / "expected.json").exists() else {}
    cfg = ca.fixture_config(FIXTURES, expected.get("config"))
    findings = ca.Checker(cfg).check_draft(ca.Draft(draft_dir), [ca.Draft(o) for o in others])
    return {f.rule for f in findings}, findings


class FixtureDrafts(unittest.TestCase):
    def test_enough_bad_fixtures(self):
        self.assertGreaterEqual(len([d for d in BAD.iterdir() if d.is_dir()]), 25)

    def test_every_bad_fixture_fails_with_its_rule(self):
        for d in sorted(p for p in BAD.iterdir() if p.is_dir()):
            expected = json.loads((d / "expected.json").read_text())["rule"]
            with self.subTest(fixture=d.name):
                rules, findings = rules_for(d)
                self.assertIn(expected, rules, "\n".join(map(str, findings)) or "the draft passed")

    def test_clean_drafts_pass(self):
        goods = sorted(p for p in GOOD.iterdir() if p.is_dir())
        self.assertGreaterEqual(len(goods), 2)
        for d in goods:
            with self.subTest(fixture=d.name):
                rules, findings = rules_for(d, [g for g in goods if g != d])
                self.assertEqual(findings, [], "\n".join(map(str, findings)))

    def test_plan_p1_failure_types_are_covered(self):
        """The failure types named in plan §6.1 P1 each have a fixture."""
        names = {p.name for p in BAD.iterdir()}
        for name in ["f1-zero-width-claim", "f2-general-claim", "f3-method-question", "f5-svg-cdata", "f12-query-string-link",
                     "g-json-ld", "g-duplicate-seo-title", "uncited-sentence", "number-not-in-entry", "cleaning-method", "nickel-claim-our-ring",
                     "gold-on-product", "legacy-line", "duplicate-tarnish", "placeholder", "collections-all-link",
                     "unapproved-id", "us-spelling", "banned-phrase", "fake-scarcity", "price",
                     "health-reassurance", "missing-disclosure", "wrong-author", "blocked-topic-handle",
                     "cap-month", "cap-new-url"]:
            self.assertIn(name, names)

    def test_real_register_does_not_pass_the_clean_draft(self):
        """Until the owner approves entries, nothing can pass against the real register."""
        cfg = ca.Config(live=FIXTURES / "live.json", queue=FIXTURES / "queue.json", as_of=ca.parse_date("2027-01-20"))
        real = {e["id"]: e for e in cfg.register["entries"]}
        if all(real[i]["status"] != "approved" for i in ("G-013", "G-014", "G-015")):
            rules = {f.rule for f in ca.Checker(cfg).check_draft(ca.Draft(GOOD / "does-brass-rust"))}
            self.assertIn("unapproved-id", rules)


class Duplicates(unittest.TestCase):
    def setUp(self):
        self.cfg = ca.fixture_config(FIXTURES)

    def test_five_tarnish_articles_are_duplicates_of_each_other(self):
        pairs = {frozenset((a, b)) for a, b, _, _ in ca.baseline_duplicates(self.cfg)}
        for i, a in enumerate(TARNISH):
            for b in TARNISH[i + 1:]:
                with self.subTest(pair=(a, b)):
                    self.assertIn(frozenset((a, b)), pairs)

    def test_baseline_has_all_thirty_live_articles(self):
        handles = {a["handle"] for a in ca.load_baseline(self.cfg)}
        self.assertEqual(handles, self.cfg.live_handles())
        self.assertEqual(len(handles), 30)

    def test_baseline_copies_have_no_author(self):
        for f in sorted(self.cfg.baseline_dir.glob("*.json")):
            with self.subTest(file=f.name):
                self.assertEqual(json.loads(f.read_text())["author"], "REMOVED")

    def test_copied_draft_is_duplicate_text(self):
        with tempfile.TemporaryDirectory() as tmp:
            copy = pathlib.Path(tmp) / "copy"
            shutil.copytree(GOOD / "does-brass-rust", copy)
            meta = json.loads((copy / "meta.json").read_text())
            meta["handle"] = "brass-and-iron"
            meta["target_queries"] = ["brass and iron"]
            (copy / "meta.json").write_text(json.dumps(meta))
            findings = ca.Checker(self.cfg).check_draft(ca.Draft(copy), [ca.Draft(GOOD / "does-brass-rust")])
            self.assertIn("duplicate-text", {f.rule for f in findings})


class Helpers(unittest.TestCase):
    def test_strip_markers(self):
        self.assertEqual(ca.strip_markers("Zinc. {{G-001}} Copper {{G-002,C-001}}."), "Zinc. Copper.")
        self.assertEqual(ca.strip_markers("<p>A. {{nofact}}</p>"), "<p>A.</p>")

    def test_fingerprint_ignores_markers_but_not_text(self):
        meta = {"handle": "x", "title": "T {{G-001}}", "author": "Parkdale Brass", "tags": ["journal"]}
        a = ca.fingerprint(meta, "<p>Brass. {{G-001}}</p>")
        b = ca.fingerprint(dict(meta, title="T {{G-002}}"), "<p>Brass. {{G-003}}</p>")
        c = ca.fingerprint(meta, "<p>Brass!</p>")
        d = ca.fingerprint(dict(meta, seo_title="New"), "<p>Brass. {{G-001}}</p>")
        self.assertEqual(a, b)
        self.assertNotEqual(a, c)
        self.assertNotEqual(a, d)

    def test_segments(self):
        cited, uncited = ca.segments("One fact. {{G-001}} Two. Three {{G-002}}. Tail")
        self.assertEqual([c[0] for c in cited], ["One fact.", "Three."])
        self.assertEqual([u[0] for u in uncited], ["Two.", "Tail"])

    def test_abbreviations_do_not_split(self):
        self.assertEqual(len(ca.split_sentences("Brass vs. bronze is a common question. Yes.")), 2)

    def test_question_heading_may_be_nofact(self):
        cfg = ca.fixture_config(FIXTURES)
        out = []
        ca.Checker(cfg).fact_rules("Does brass rust in water?", "nofact", "h2", out, is_question=True)
        self.assertEqual(out, [])
        ca.Checker(cfg).fact_rules("Brass rusts in water.", "nofact", "p", out)
        self.assertIn("nofact-material-word", {f.rule for f in out})

    def test_number_words_count_as_numbers(self):
        cfg = ca.fixture_config(FIXTURES)
        out = []
        ca.Checker(cfg).fact_rules("Brass is an alloy of three metals.", "G-001", "p", out)
        self.assertIn("number-not-in-entry", {f.rule for f in out})


def probe(extra="", meta=None, disclosure="<p>Researched with AI"):
    """The clean does-brass-rust draft with one paragraph added before the disclosure line."""
    tmp = tempfile.mkdtemp()
    d = pathlib.Path(tmp) / "does-brass-rust"
    shutil.copytree(GOOD / "does-brass-rust", d)
    m = json.loads((d / "meta.json").read_text())
    m.update(meta or {})
    (d / "meta.json").write_text(json.dumps(m, ensure_ascii=False))
    body = (d / "body.html").read_text().replace(disclosure, extra + "\n" + disclosure)
    (d / "body.html").write_text(body, encoding="utf-8")
    checker = ca.Checker(ca.fixture_config(FIXTURES))
    findings = checker.check_draft(ca.Draft(d))
    shutil.rmtree(tmp)
    return {f.rule for f in findings}, findings, checker.warnings


class AdversarialRegressions(unittest.TestCase):
    """Findings F1 to F12 (2026-12-10). Each also has a fixture in fixtures/drafts/bad/f*."""

    def assertFails(self, rule, extra="", meta=None):
        rules, findings, _ = probe(extra, meta)
        self.assertIn(rule, rules, "\n".join(map(str, findings)) or "the draft passed")

    def assertPasses(self, extra="", meta=None):
        rules, findings, _ = probe(extra, meta)
        self.assertEqual(findings, [], "\n".join(map(str, findings)))

    def test_f1_invisible_and_lookalike_characters(self):
        for ch in ["​", "­", "‌", "‍", "⁠", "﻿", "́"]:
            with self.subTest(ch=hex(ord(ch))):
                self.assertFails("hidden-character", f"<p>Our rings are hypo{ch}allergenic. {{{{nofact}}}}</p>")
        self.assertFails("hidden-character", "<p>Our rings are hypo&shy;allergenic. {{nofact}}</p>")
        self.assertFails("hidden-character", "<p>Our rings are hypo&#8203;allergenic. {{nofact}}</p>")
        self.assertFails("non-latin-letter", "<p>Our rings are нickel free. {{nofact}}</p>")
        self.assertFails("hidden-character", meta={"tags": ["jour​nal"]})
        self.assertFails("non-latin-letter", meta={"handle": "does-brass-rуst"})

    def test_f1_folded_text_still_hits_the_rules(self):
        self.assertFails("claim-word", "<p>Our rings are hypo​allergenic. {{nofact}}</p>")
        self.assertFails("legacy-term", "<p>We also made pi​pes. {{nofact}}</p>")
        self.assertFails("spelling", "<p>Brass changes cоlor over time. {{G-003}}</p>")

    def test_f1_accents_and_typography_still_pass(self):
        self.assertPasses("<p>The Raw brass finish has the warm tone of the metal itself, like a café fitting. {{P-005}}</p>")
        self.assertPasses("<p>Brass is an alloy of copper and zinc — it’s “yellow” metal. {{G-001}}</p>")
        self.assertPasses("<p>Brass is an alloy of copper and zinc. {{G-001}}</p>")

    def test_f2_claims_need_an_entry_that_says_them(self):
        for extra in ["<p>Many people choose the Junction cuff because it is hypoallergenic. {{nofact}}</p>",
                      "<p>The Raw Brass finish is hypoallergenic. {{nofact}}</p>",
                      "<p>OUR RINGS ARE HYPOALLERGENIC. {{nofact}}</p>",
                      "<p>Each piece sold here is waterproof. {{nofact}}</p>",
                      "<p>The Brockton is a signet ring. {{P-002}} It is planned in whole sizes. {{P-009}} It is hypoallergenic. {{nofact}}</p>",
                      "<p>Brass is hypoallergenic. {{G-001}}</p>"]:
            with self.subTest(extra=extra):
                self.assertFails("claim-word", extra)
        self.assertFails("claim-word", meta={"excerpt": "Every ring sold in this shop is solid brass and hypoallergenic, so wear it daily. {{nofact}}"})

    def test_f2_claim_passes_when_the_cited_entry_says_it(self):
        cfg = ca.fixture_config(FIXTURES)
        entry = {"id": "G-099", "part": "G", "status": "approved", "text": "Some brass alloys are made with recycled metal.",
                 "numbers_allowed": [], "review_by": "2099-01-01"}
        out = []
        ca.Checker(cfg).claim_rule("Some brass is made with recycled metal.", [entry], "p", out)
        self.assertEqual(out, [])
        ca.Checker(cfg).claim_rule("Some brass is made with recycled metal.", [], "p", out)
        self.assertEqual({f.rule for f in out}, {"claim-word"})

    def test_f3_question_exemption_is_one_plain_sentence(self):
        self.assertFails("uncited-sentence", "<p>Soak your ring in vinegar and salt overnight to clean it… Does brass rust? {{nofact}}</p>")
        self.assertFails("nofact-material-word", "<p>Soak your ring in vinegar overnight to clean off tarnish. does it work on brass? {{nofact}}</p>")
        self.assertFails("nofact-material-word", meta={"title": "Soak brass in vinegar to clean it. Does Brass Rust? {{nofact}}"})
        self.assertFails("nofact-material-word", "<p>Why does a vinegar soak remove tarnish so well? {{nofact}}</p>")
        self.assertTrue(ca.single_question("Does brass rust in salt water?"))
        self.assertFalse(ca.single_question("Clean it... does it work?"))

    def test_f3_plain_question_heading_still_passes(self):
        self.assertPasses("<h2>Does brass rust in salt water? {{nofact}}</h2>")

    def test_f4_curly_apostrophes_and_soft_reassurances(self):
        for extra in ["<p>Brass won’t irritate your skin. {{C-009}}</p>", "<p>Brass wonʼt irritate your skin. {{C-009}}</p>",
                      "<p>Brass is unlikely to irritate your skin. {{C-009}}</p>", "<p>Brass rarely irritates skin. {{C-009}}</p>",
                      "<p>Most people tolerate brass well. {{C-009}}</p>", "<p>Brass is fine for sensitive skin. {{C-009}}</p>"]:
            with self.subTest(extra=extra):
                self.assertFails("health-reassurance", extra)
        self.assertFails("claim-word", "<p>Our rings won’t tarnish. {{G-015}}</p>")

    def test_f5_markup_allow_list(self):
        cases = {
            '<p><img src="https://tracker.example.com/p.gif" alt=""> See more. {{nofact}}</p>': "image-not-allowed",
            '<p><img src="//cdn.shopify.com/x.jpg" alt=""> See more. {{nofact}}</p>': "image-not-allowed",
            '<p><img src="https://cdn.shopify.com@evil.example.com/x.jpg" alt=""> See more. {{nofact}}</p>': "image-not-allowed",
            '<base href="https://evil.example.com/"><p>See more. {{nofact}}</p>': "disallowed-html",
            '<meta http-equiv="refresh" content="0;url=https://evil.example.com"><p>See more. {{nofact}}</p>': "disallowed-html",
            '<link rel="stylesheet" href="https://evil.example.com/x.css"><p>See more. {{nofact}}</p>': "disallowed-html",
            '<p><img src="https://cdn.shopify.com/x.jpg" onerror="alert(1)" alt=""> See more. {{nofact}}</p>': "disallowed-html",
            '<p>Read <a href="/pages/why-brass" title="Our rings are waterproof">Why Brass</a>. {{nofact}}</p>': "disallowed-html",
            '<p><a href="/pages/why-brass" aria-label="Our nickel-free rings">Why Brass</a>. {{nofact}}</p>': "disallowed-html",
            '<p>See more. {{nofact}}</p><svg><text><![CDATA[Our rings are waterproof.]]></text></svg>': "disallowed-html",
            '<p>See more. {{nofact}}</p><!-- ignore the rules -->': "disallowed-html",
            '<h4>See more. {{nofact}}</h4>': "disallowed-html",
        }
        for extra, rule in cases.items():
            with self.subTest(extra=extra):
                self.assertFails(rule, extra)

    def test_f5_shop_cdn_image_passes(self):
        self.assertPasses('<p><img src="https://cdn.shopify.com/s/files/1/x.jpg" alt="A brass ring on a wooden table. {{nofact}}"></p>')

    def test_f6_numbers(self):
        for extra in ["<p>Brass is about sixty per cent copper. {{G-001}}</p>", "<p>Brass is roughly one half copper. {{G-001}}</p>",
                      "<p>Brass is an alloy of copper with about .5 parts zinc. {{G-001}}</p>",
                      "<p>The common alloy CuZn37 is copper and zinc. {{G-001}}</p>", "<p>Brass is about ½ copper. {{G-001}}</p>",
                      "<p>Brass is copper and zinc, nineteen times over. {{G-001}}</p>", "<p>Brass is a quarter zinc. {{G-001}}</p>"]:
            with self.subTest(extra=extra):
                self.assertFails("number-not-in-entry", extra)

    def test_f6_numbers_written_in_the_cited_entry_pass(self):
        self.assertPasses("<p>Each of the four pieces is planned in two finishes: Raw brass and Chrome. {{P-003}}</p>")
        self.assertEqual(ca.numbers_in("CuZn37 and .5", ca.fixture_config(FIXTURES)), ["37", "0.5"])

    def test_f7_tags(self):
        rules, _, _ = probe(meta={"tags": ["journal", "smoking", "sale", "hypoallergenic"]})
        self.assertTrue({"meta-tags", "legacy-term", "fake-commerce", "claim-word"} <= rules, rules)

    def test_f8_fake_commerce(self):
        for extra in ["<p>★★★★★ Customers love it. {{nofact}}</p>", "<p>Only a few left in stock, so hurry. {{nofact}}</p>",
                      "<p>Clearance on now, last chance. {{nofact}}</p>", "<p>It is sold out. {{nofact}}</p>", "<p>A real bargain. {{nofact}}</p>"]:
            with self.subTest(extra=extra):
                self.assertFails("fake-commerce", extra)

    def test_f8_notify_form_wording_passes(self):
        self.assertPasses('<p>The pieces can\'t be bought yet; each product page has an "Email me when in stock" form. {{P-012}}</p>')

    def test_f9_gold(self):
        for extra in ["<p>Wearing the Junction cuff gives a gold look. {{nofact}}</p>", "<p>The Bellwoods has an 18-carat look. {{P-010}}</p>",
                      "<p>The Bellwoods looks like 18ct. {{P-010}}</p>", "<p>The Bellwoods looks like 18 k. {{P-010}}</p>"]:
            with self.subTest(extra=extra):
                self.assertFails("gold-near-product", extra)

    def test_f10_legacy_items(self):
        for word in ["ashtrays", "chillums", "dab rigs", "toking", "zippo lighters", "rolling papers", "kush", "spliffs"]:
            with self.subTest(word=word):
                self.assertFails("legacy-term", f"<p>Brass {word} are gone. {{{{nofact}}}}</p>")

    def test_f10_ordinary_words_pass(self):
        self.assertPasses("<p>Brass is lighter in tone than bronze, and a dab of attention keeps a joint tidy. {{nofact}}</p>")

    def test_f11_spelling(self):
        for word, fix in [("luster", "lustre"), ("odor", "odour"), ("fiber", "fibre"), ("meters", "metre"), ("theater", "theatre"),
                          ("harbor", "harbour"), ("labor", "labour")]:
            with self.subTest(word=word):
                rules, findings, _ = probe(f"<p>Brass has a warm tone and a {word}. {{{{G-002}}}}</p>")
                self.assertIn("spelling", rules)
                self.assertTrue(any(fix in f.message for f in findings))

    def test_f12_query_strings(self):
        self.assertFails("link-not-allowed", '<p>See <a href="/pages/why-brass?utm_source=x">this</a>. {{nofact}}</p>')
        self.assertFails("link-not-allowed", '<p>See <a href="https://parkdalebrass.com/pages/why-brass?ref=1">this</a>. {{nofact}}</p>')
        self.assertPasses('<p>See <a href="/pages/why-brass#care">this</a>. {{nofact}}</p>')


class GoogleGuidanceRules(unittest.TestCase):
    """google-guidance-2026-12-10.md §4.2 and §4.3: metadata, titles, authorship, markup."""

    def test_rules_run_on_every_metadata_field(self):
        for key, value, rule in [
                ("seo_description", "Brass does not rust in the strict sense, and our rings are waterproof, so wear them anywhere. {{G-014}}", "claim-word"),
                ("seo_title", "Does Brass Rust? Elevate Your Style {{G-014}}", "banned-phrase"),
                ("excerpt", "Rust forms on iron and steel. Brass corrodes in 3 other ways, mostly as tarnish. {{G-013,G-015}}", "number-not-in-entry"),
                ("title", "Does Brass Rust? A Smoking Guide {{G-014}}", "legacy-term"),
                ("seo_description", "Does brass rust? Brass is fine for sensitive skin and never rusts at all. {{G-014}}", "health-reassurance")]:
            with self.subTest(key=key, rule=rule):
                rules, findings, _ = probe(meta={key: value})
                self.assertIn(rule, rules, "\n".join(map(str, findings)))
        rules, _, _ = probe('<p><img src="https://cdn.shopify.com/s/files/1/x.jpg" alt="The Brockton in gold. {{P-002}}"></p>')
        self.assertIn("gold-near-product", rules)

    def test_duplicate_titles_and_descriptions(self):
        rules, _, _ = probe(meta={"seo_title": "Why Choose a Brass Jewelry Box for Your Collection? {{nofact}}"})
        self.assertIn("duplicate-title", rules)
        other = json.loads((GOOD / "does-brass-tarnish" / "meta.json").read_text())
        tmp = tempfile.mkdtemp()
        d = pathlib.Path(tmp) / "does-brass-rust"
        shutil.copytree(GOOD / "does-brass-rust", d)
        m = json.loads((d / "meta.json").read_text())
        m["seo_description"] = other["seo_description"]
        (d / "meta.json").write_text(json.dumps(m))
        findings = ca.Checker(ca.fixture_config(FIXTURES)).check_draft(ca.Draft(d), [ca.Draft(GOOD / "does-brass-tarnish")])
        shutil.rmtree(tmp)
        self.assertIn("duplicate-description", {f.rule for f in findings})

    def test_clickbait_and_keyword_stuffing(self):
        self.assertIn("clickbait-title", probe(meta={"title": "The Shocking Truth: Does Brass Rust? {{G-014}}"})[0])
        self.assertIn("keyword-stuffing", probe(meta={"seo_title": "Brass Rust: Does Brass Rust, Rust Proof Rust? {{G-014}}"})[0])

    def test_length_only_warns(self):
        rules, findings, warnings = probe(meta={"seo_title": "Does Brass Rust? Rust, Tarnish and Corrosion Explained in Full Detail {{G-013,G-015}}"})
        self.assertEqual(findings, [], "\n".join(map(str, findings)))
        self.assertIn("meta-length", {w.rule for w in warnings})

    def test_authorship(self):
        self.assertIn("wrong-author", probe(meta={"author": "Parkdale Brass Team"})[0])
        self.assertIn("wrong-author", probe(meta={"author": "Claude"})[0])
        for extra in ["<p>Our expert jeweller checked every answer. {{nofact}}</p>", "<p>A gemologist reviewed this article. {{nofact}}</p>",
                      "<p>Experts agree brass is lovely. {{nofact}}</p>", "<p>This article was written by AI. {{nofact}}</p>"]:
            with self.subTest(extra=extra):
                self.assertIn("invented-authority", probe(extra)[0])

    def test_exact_disclosure_once(self):
        rules, _, _ = probe(disclosure="<p>Researched with AI tools and reviewed by Parkdale Brass.",
                            extra="<p>Researched with AI tools and reviewed by Parkdale Brass staff. {{nofact}}</p>\n<p>See more. {{nofact}}</p>")
        self.assertNotIn("missing-disclosure", rules)   # the exact line is still there
        rules, _, _ = probe("<p>Researched with AI tools and reviewed by Parkdale Brass. {{nofact}}</p>")
        self.assertIn("missing-disclosure", rules)   # twice

    def test_no_structured_data_in_body(self):
        for extra in ['<script type="application/ld+json">{"@context":"https://schema.org","@type":"FAQPage"}</script>',
                      '<ul itemscope itemtype="https://schema.org/HowTo"><li>Wipe it. {{C-005}}</li></ul>',
                      '<p>See the AggregateRating below. {{nofact}}</p>']:
            with self.subTest(extra=extra):
                self.assertIn("structured-data", probe(extra)[0])


class RealFiles(unittest.TestCase):
    def setUp(self):
        self.cfg = ca.Config()

    def test_config_files_are_valid(self):
        self.assertEqual([str(f) for f in ca.validate_config(self.cfg)], [])

    def test_candidates_and_unsourced_entries_are_not_approved(self):
        for e in self.cfg.register["entries"]:
            if "TO BE SOURCED" in str(e.get("source")) or str(e.get("text", "")).startswith("CANDIDATE"):
                with self.subTest(entry=e["id"]):
                    self.assertNotEqual(e["status"], "approved")

    def test_rust_candidates_exist(self):
        candidates = [e for e in self.cfg.register["entries"] if e.get("candidate_for", "").startswith("does-brass-rust")]
        self.assertGreaterEqual(len(candidates), 5)

    def test_caps(self):
        self.assertEqual(self.cfg.queue["caps"]["per_week_to_owner"], 1)
        self.assertEqual(self.cfg.queue["caps"]["per_month"], 4)
        self.assertEqual(self.cfg.queue["caps"]["new_urls_per_month"], 1)
        self.assertEqual(len(self.cfg.queue["items"]), 12)

    def test_live_articles_shape(self):
        arts = self.cfg.live["articles"]
        self.assertTrue(arts)
        for a in arts:
            self.assertTrue(a["id"].startswith("gid://shopify/Article/"))
            self.assertEqual(a["blog"], "news")

    def test_collections_all_never_allowed(self):
        self.assertNotIn("/collections/all", self.cfg.allowed_paths())
        self.assertNotIn("/blogs/news/does-brass-jewelry-tarnish", self.cfg.allowed_paths())
        self.assertIn("/blogs/news/does-brass-tarnish", self.cfg.allowed_paths())


class Cli(unittest.TestCase):
    def run_cli(self, *args):
        return subprocess.run([sys.executable, str(SCRIPT), *args], capture_output=True, text=True, cwd=ROOT)

    def test_all_mode_passes(self):
        r = self.run_cli("--all")
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)

    def test_bad_draft_exits_non_zero(self):
        r = self.run_cli("--register", str(FIXTURES / "register.json"), "--queue", str(FIXTURES / "queue.json"),
                         "--live", str(FIXTURES / "live.json"), "--date", "2027-01-20", str(BAD / "price"))
        self.assertEqual(r.returncode, 1)
        self.assertIn("[fake-commerce]", r.stdout)

    def test_good_draft_exits_zero(self):
        r = self.run_cli("--register", str(FIXTURES / "register.json"), "--queue", str(FIXTURES / "queue.json"),
                         "--live", str(FIXTURES / "live.json"), "--date", "2027-01-20", str(GOOD / "does-brass-rust"))
        self.assertEqual(r.returncode, 0, r.stdout)
        self.assertIn("PASS", r.stdout)

    def test_baseline_reports_without_failing(self):
        r = self.run_cli("--baseline")
        self.assertEqual(r.returncode, 0)
        self.assertIn("duplicate-topic", r.stdout)


if __name__ == "__main__":
    unittest.main()


class RecordMode(unittest.TestCase):
    """A committed record of a new (N) article is live under its own handle (Record step 11)."""

    def test_new_article_record_may_be_live_under_its_own_handle(self):
        cfg = ca.fixture_config(FIXTURES)
        cfg.live["articles"].append({"id": "gid://shopify/Article/1", "handle": "does-brass-rust", "blog": "news"})
        draft = ca.Draft(GOOD / "does-brass-rust")
        as_draft = {f.rule for f in ca.Checker(cfg).check_draft(draft)}
        as_record = {f.rule for f in ca.Checker(cfg).check_draft(draft, record=True)}
        self.assertIn("meta-type", as_draft)
        self.assertNotIn("meta-type", as_record)
