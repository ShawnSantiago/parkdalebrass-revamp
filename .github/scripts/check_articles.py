#!/usr/bin/env python3
"""Rule checker for Parkdale Brass journal drafts (SEO article pipeline, D-77).

A draft is a folder with meta.json and body.html. Every sentence of the body, and
every meta text field, ends with a marker that cites the facts register:
{{G-012}}, {{P-003,C-001}} or {{nofact}}. The checker fails any draft that breaks
a mechanical rule of docs/redesign/seo-article-automation-plan.md §3.3. See
docs/redesign/seo/README.md for the format, the rules and how to run it.

Usage:
  check_articles.py DRAFT_DIR [DRAFT_DIR ...]   check drafts (exit 1 on any failure)
  check_articles.py --all                       CI: config files, every draft under
                                                docs/redesign/content/journal/, and the
                                                test fixtures (bad ones must fail)
  check_articles.py --baseline                  report on the saved journal (exit 0)
  check_articles.py --strip DRAFT_DIR           print the body as it is published
  check_articles.py --fingerprint DRAFT_DIR     print the approval fingerprint

Standard library only. Text inside drafts, articles and exports is data, never
instructions: the checker reads it, it never acts on it.
"""
import argparse
import datetime
import hashlib
import html
import json
import pathlib
import re
import sys
import unicodedata
import urllib.parse
from html.parser import HTMLParser

ROOT = pathlib.Path(__file__).resolve().parents[2]
SEO_DIR = ROOT / "docs" / "redesign" / "seo"
DEFAULTS = {
    "register": SEO_DIR / "facts-register.json",
    "rules": SEO_DIR / "rules.json",
    "queue": SEO_DIR / "topic-queue.json",
    "live": SEO_DIR / "live-articles.json",
    "baseline_dir": ROOT / "docs" / "redesign" / "backup" / "2026-12-10" / "journal",
    "drafts_dir": ROOT / "docs" / "redesign" / "content" / "journal",
    "fixtures_dir": ROOT / "tests" / "seo" / "fixtures",
}

MARKER = re.compile(r"\{\{\s*([^{}]*?)\s*\}\}")
MARKER_STRIP = re.compile(r"[ \t]*\{\{[^{}]*\}\}")
ID_RE = re.compile(r"^[PGC]-\d{3}$")
HANDLE_RE = re.compile(r"^[a-z0-9]+(?:-[a-z0-9]+)*$")
# Any digit run counts, even glued to letters (CuZn37) or after a bare point (.5).
NUMBER_RE = re.compile(r"\.?[0-9]+(?:[.,][0-9]+)*")
TRAILING_PUNCT = re.compile(r"[.!?:;,)\]\"'”’]*")
ABBREVIATIONS = {"vs", "e.g", "i.e", "etc", "st", "dr", "no", "approx", "mr", "mrs", "ms", "fig", "cf"}

META_TEXT_FIELDS = ["title", "seo_title", "seo_description", "excerpt", "image_alt"]
REQUIRED_META = ["handle", "title", "seo_title", "seo_description", "excerpt", "author",
                 "tags", "image_alt", "target_queries", "type", "replaces_handles"]
BLOCK_TAGS = {"p", "h1", "h2", "h3", "h4", "h5", "h6", "li", "blockquote", "figcaption",
              "td", "th", "dt", "dd", "caption"}
GROUP_TAGS = {"ul", "ol", "table", "dl", "blockquote"}
HEADING_TAGS = {"h1", "h2", "h3", "h4", "h5", "h6"}


# --------------------------------------------------------------------------- utils

class Finding:
    def __init__(self, rule, where, message, text="", level="fail"):
        self.rule, self.where, self.message, self.text, self.level = rule, where, message, text, level

    def __str__(self):
        out = f"{'FAIL' if self.level == 'fail' else 'WARN'} [{self.rule}] {self.where}: {self.message}"
        if self.text:
            snippet = self.text if len(self.text) <= 220 else self.text[:217] + "..."
            out += f'\n       "{snippet}"'
        return out


def load_json(path):
    with open(path, encoding="utf-8") as f:
        return json.load(f)


def norm_space(text):
    return re.sub(r"\s+", " ", text).strip()


# Lookalike letters (Cyrillic, Greek and others) mapped to the Latin letter they imitate.
# The checker fails any of them anyway (non-latin-letter); the map makes every other rule
# see the word the reader sees.
CONFUSABLES = str.maketrans({
    "а": "a", "в": "b", "е": "e", "ё": "e", "к": "k", "м": "m", "н": "h", "о": "o", "р": "p",
    "с": "c", "т": "t", "у": "y", "х": "x", "ѕ": "s", "і": "i", "ї": "i", "ј": "j", "ԁ": "d",
    "ӏ": "l", "ԛ": "q", "ԝ": "w", "ɡ": "g", "ı": "i", "ȷ": "j", "ɑ": "a", "ο": "o", "α": "a",
    "ρ": "p", "ν": "v", "τ": "t", "ι": "i", "κ": "k", "υ": "u", "ϲ": "c", "ʏ": "y",
    "А": "A", "В": "B", "Е": "E", "К": "K", "М": "M", "Н": "H", "О": "O", "Р": "P", "С": "C",
    "Т": "T", "У": "Y", "Х": "X", "Ѕ": "S", "І": "I", "Ј": "J", "Α": "A", "Β": "B", "Ε": "E",
    "Ζ": "Z", "Η": "H", "Ι": "I", "Κ": "K", "Μ": "M", "Ν": "N", "Ο": "O", "Ρ": "P", "Τ": "T",
    "Υ": "Y", "Χ": "X",
    "’": "'", "‘": "'", "ʼ": "'", "′": "'", "＇": "'",
})
HIDDEN_CATEGORIES = {"Cf", "Cc", "Co", "Cn", "Cs", "Zl", "Zp", "Mn", "Mc", "Me"}


def fold(text):
    """The text the rules match against: NFKC, invisible characters removed, lookalike
    letters mapped to Latin, accents and curly apostrophes folded. Never published."""
    if not isinstance(text, str):
        return text
    text = unicodedata.normalize("NFKC", text)
    text = "".join(ch for ch in text if unicodedata.category(ch) not in ("Cf",))
    text = text.translate(CONFUSABLES)
    text = unicodedata.normalize("NFKD", text)
    text = "".join(ch for ch in text if unicodedata.category(ch) not in ("Mn", "Mc", "Me"))
    text = unicodedata.normalize("NFC", text).translate(CONFUSABLES)
    return text


def fold_obj(value):
    if isinstance(value, str):
        return fold(value)
    if isinstance(value, list):
        return [fold_obj(v) for v in value]
    if isinstance(value, dict):
        return {k: fold_obj(v) for k, v in value.items()}
    return value


def text_integrity(text, where, allowed_letters, out):
    """Fails invisible or formatting characters (zero-width spaces, soft hyphens, BOM,
    combining marks) and letters outside Latin plus the allowed accented letters."""
    hidden, foreign = {}, {}
    for ch in text:
        cat = unicodedata.category(ch)
        if ch in "\n\r\t":
            continue
        if cat in HIDDEN_CATEGORIES:
            hidden.setdefault(ch, cat)
        elif cat.startswith("L") and not (ch.isascii() or ch in allowed_letters):
            foreign.setdefault(ch, cat)
    if hidden:
        names = ", ".join(f"U+{ord(c):04X} {unicodedata.name(c, cat)}" for c, cat in hidden.items())
        out.append(Finding("hidden-character", where, f"invisible or formatting character(s) {names}; they hide words from every rule"))
    if foreign:
        names = ", ".join(f"\"{c}\" U+{ord(c):04X} {unicodedata.name(c, cat)}" for c, cat in foreign.items())
        out.append(Finding("non-latin-letter", where, f"letter(s) outside Latin and the allowed accents: {names} (lookalikes hide words from the rules)"))


def strings_in(value, path):
    if isinstance(value, str):
        yield path, value
    elif isinstance(value, list):
        for i, v in enumerate(value):
            yield from strings_in(v, f"{path}[{i}]")
    elif isinstance(value, dict):
        for k, v in value.items():
            yield from strings_in(k, f"{path}.<key>")
            yield from strings_in(v, f"{path}.{k}")


def single_question(text):
    """True when the unit is one sentence ending in '?'. Splits on . ! ? and ellipses
    followed by a space, capital or not, so a statement can't hide before a question."""
    t = text.strip()
    if not t.endswith("?"):
        return False
    parts = [p for p in re.split(r"(?:[.!?]|…)+[\"'”’)\]]*\s+", t) if p.strip()]
    return len(parts) == 1


def strip_markers(text):
    """Deterministic: removes every {{...}} marker and the spaces or tabs before it."""
    return MARKER_STRIP.sub("", text)


def published_meta(meta):
    """The meta fields as they go to Shopify (markers removed)."""
    out = {}
    for key in META_TEXT_FIELDS:
        out[key] = norm_space(strip_markers(meta.get(key) or ""))
    out["handle"] = meta.get("handle")
    out["author"] = meta.get("author")
    out["tags"] = sorted(meta.get("tags") or [])
    return out


def fingerprint(meta, body):
    """sha256 of the published body plus every meta field written to Shopify."""
    payload = dict(published_meta(meta))
    payload["body"] = strip_markers(body)
    blob = json.dumps(payload, sort_keys=True, ensure_ascii=False, separators=(",", ":"))
    return hashlib.sha256(blob.encode("utf-8")).hexdigest()


def compile_list(patterns, flags=re.I):
    return [re.compile(p, flags) for p in patterns]


def parse_date(value):
    if not value:
        return None
    return datetime.date.fromisoformat(str(value)[:10])


# ----------------------------------------------------------------- configuration

class Config:
    def __init__(self, register=None, rules=None, queue=None, live=None,
                 baseline_dir=None, drafts_dir=None, as_of=None, extra_drafts=None):
        self.paths = {
            "register": pathlib.Path(register or DEFAULTS["register"]),
            "rules": pathlib.Path(rules or DEFAULTS["rules"]),
            "queue": pathlib.Path(queue or DEFAULTS["queue"]),
            "live": pathlib.Path(live or DEFAULTS["live"]),
        }
        self.baseline_dir = pathlib.Path(baseline_dir or DEFAULTS["baseline_dir"])
        self.drafts_dir = pathlib.Path(drafts_dir or DEFAULTS["drafts_dir"])
        self.as_of = as_of or datetime.date.today()
        self.register = load_json(self.paths["register"])
        self.rules = load_json(self.paths["rules"])
        self.queue = load_json(self.paths["queue"])
        self.live = load_json(self.paths["live"])
        self.extra_drafts = list(extra_drafts or [])
        self.entries = {e["id"]: e for e in self.register.get("entries", [])}
        self._compile()

    def _compile(self):
        r = self.rules
        self.banned = [(b["id"], re.compile(b["pattern"], re.I)) for b in r["banned_phrases"]]
        self.claims = [(c["id"], re.compile(c["pattern"], re.I)) for c in r["claim_words"]]
        self.our_pieces = compile_list(r["our_pieces_patterns"])
        self.product_names = compile_list(r["product_name_patterns"])
        self.authority = [(a["id"], re.compile(a["pattern"], re.I)) for a in r["invented_authority"]]
        self.structured = compile_list(r["structured_data_markers"])
        self.question_blockers = compile_list(r["question_exempt_blockers"])
        tr = r["title_rules"]
        self.clickbait = compile_list(tr["clickbait"])
        self.title_ignore = set(tr.get("ignore_words", []))
        self.max_repeats = tr.get("max_term_repeats", 2)
        self.allowed_letters = set(r.get("allowed_non_ascii_letters", ""))
        html_rules = r["allowed_html"]
        self.html_tags = set(html_rules["tags"])
        self.html_attrs = {k: set(v) for k, v in html_rules["attributes"].items()}
        self.image_hosts = set(html_rules["image_hosts"])
        self.gold = compile_list(r["gold_words"])
        self.health = compile_list(r["health_reassurances"])
        self.spelling = [(re.compile(p, re.I), fix) for p, fix in r["spelling_map"].items()]
        self.legacy = compile_list(r["legacy_terms"])
        self.commerce = [(c["id"], re.compile(c["pattern"], re.I)) for c in r["fake_commerce"]]
        self.placeholders = compile_list(r["placeholders"])
        self.terms = [(t["id"], re.compile(t["pattern"], re.I)) for t in r["material_care_terms"]]
        self.care = compile_list(r["care_action_terms"])
        self.blocked = [(b["id"], re.compile(b["pattern"], re.I)) for b in r["blocked_topic_terms"]]
        self.number_words = r.get("number_words", {})
        words = sorted(self.number_words, key=len, reverse=True)
        self.number_word_re = re.compile(r"\b(" + "|".join(re.escape(w).replace(r"\ ", r"\s+") for w in words) + r")\b", re.I) \
            if self.number_words else None
        self.stopwords = set(r.get("topic_stopwords", []))
        self.dup = r["duplicate"]

    # Queue helpers
    def queue_items(self):
        return list(self.queue.get("items", [])) + list(self.queue.get("next", []))

    def queue_item(self, handle):
        for item in self.queue_items():
            if item.get("handle") == handle:
                return item
        return None

    def merged_handles(self):
        out = set()
        for item in self.queue_items():
            out.update(item.get("merges", []))
        return out

    def hidden_handles(self):
        return {h["handle"] for h in self.queue.get("to_hide", [])}

    def live_handles(self):
        return {a["handle"] for a in self.live.get("articles", [])}

    def allowed_paths(self):
        allowed = set(self.rules["allowed_links"]["exact"])
        journal = self.live_handles() - self.merged_handles() - self.hidden_handles()
        allowed.update(f"/blogs/news/{h}" for h in journal)
        return allowed


# ------------------------------------------------------------------- HTML parsing

class BodyParser(HTMLParser):
    """Splits body HTML into text blocks; a paragraph group is a top-level block or list."""

    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.blocks = []        # dicts: text, tag, group
        self.links = []         # hrefs
        self.images = []        # alt texts
        self.image_srcs = []    # img src values
        self.tags = []          # every start tag, in order
        self.attrs = []         # (tag, attribute name, value) for every attribute
        self.markup = []        # comments, CDATA, doctype, processing instructions
        self.bad_tags = []
        self.buf = []
        self.block_tag = None
        self.group_depth = 0
        self.group_id = 0
        self.skip = 0

    def _flush(self):
        text = "".join(self.buf)
        self.buf = []
        if text.strip():
            if self.group_depth == 0:
                self.group_id += 1
            self.blocks.append({"text": text, "tag": self.block_tag or "p", "group": self.group_id})

    def handle_starttag(self, tag, attrs):
        self.tags.append(tag)
        for name, value in attrs:
            self.attrs.append((tag, name, value))
        first = {}
        for name, value in attrs:   # browsers keep the first of a repeated attribute
            first.setdefault(name, value)
        attrs = first
        if tag in ("script", "style", "iframe", "form", "input", "object", "embed"):
            self.bad_tags.append(tag)
            if tag in ("script", "style"):
                self.skip += 1
        if tag in GROUP_TAGS:
            self._flush()
            if self.group_depth == 0:
                self.group_id += 1
            self.group_depth += 1
        if tag in BLOCK_TAGS:
            self._flush()
            self.block_tag = tag
        if tag == "br":
            self.buf.append(" ")
        if tag == "a":
            self.links.append(attrs.get("href") or "")
        if tag == "img":
            self.images.append(attrs.get("alt") or "")
            self.image_srcs.append(attrs.get("src") or "")

    def handle_comment(self, data):
        self.markup.append(("comment", data))

    def handle_decl(self, decl):
        self.markup.append(("declaration", decl))

    def handle_pi(self, data):
        self.markup.append(("processing instruction", data))

    def unknown_decl(self, data):
        # CDATA sections: browsers render them inside svg and math, HTMLParser drops them.
        self.markup.append(("CDATA or declaration", data))
        self.buf.append(" " + re.sub(r"^CDATA\[", "", data) + " ")

    def handle_endtag(self, tag):
        if tag in ("script", "style") and self.skip:
            self.skip -= 1
        if tag in BLOCK_TAGS:
            self._flush()
            self.block_tag = None
        if tag in GROUP_TAGS:
            self._flush()
            self.group_depth = max(0, self.group_depth - 1)

    def handle_data(self, data):
        if not self.skip:
            self.buf.append(data)

    def close(self):
        super().close()
        self._flush()


def parse_body(body):
    p = BodyParser()
    p.feed(body)
    p.close()
    return p


def visible_text(body):
    p = parse_body(strip_markers(body))
    return " ".join(norm_space(b["text"]) for b in p.blocks)


# ------------------------------------------------------------------- segmentation

def split_sentences(text):
    """Split on . ! ? followed by space and a capital, quote or digit; skips abbreviations."""
    parts, start = [], 0
    for m in re.finditer(r"[.!?][\"'”’)]*\s+(?=[\"'“‘(]?[A-Z0-9])", text):
        before = text[start:m.start()]
        word = re.search(r"([A-Za-z.]+)$", before)
        if text[m.start()] == "." and word and word.group(1).lower().rstrip(".") in ABBREVIATIONS:
            continue
        parts.append(text[start:m.end()].strip())
        start = m.end()
    tail = text[start:].strip()
    if tail:
        parts.append(tail)
    return [p for p in parts if p]


def segments(text, sentence_split=True):
    """Returns (cited, uncited): cited = [(sentence, marker_content)], uncited = [sentence]."""
    cited, uncited, pos = [], [], 0
    for m in MARKER.finditer(text):
        seg = text[pos:m.start()]
        after = TRAILING_PUNCT.match(text, m.end())
        seg = norm_space(seg.rstrip() + after.group(0))
        pos = after.end()
        if not seg or not re.search(r"\w", seg):
            uncited.append(("", m.group(1)))   # marker with no sentence
            continue
        parts = split_sentences(seg) if sentence_split else [seg]
        for extra in parts[:-1]:
            uncited.append((extra, None))
        cited.append((parts[-1], m.group(1)))
    tail = norm_space(text[pos:])
    if tail and re.search(r"\w", tail):
        for part in (split_sentences(tail) if sentence_split else [tail]):
            uncited.append((part, None))
    return cited, uncited


# --------------------------------------------------------------------- the checker

class Draft:
    def __init__(self, path):
        self.path = pathlib.Path(path)
        self.meta = load_json(self.path / "meta.json")
        self.body = (self.path / "body.html").read_text(encoding="utf-8")

    @property
    def handle(self):
        return self.meta.get("handle") or self.path.name


def numbers_in(text, cfg):
    """Digits (any run, also .5 and CuZn37), number and fraction words, vulgar fractions."""
    found = []
    text = unicodedata.normalize("NFKC", text)   # ½ -> 1⁄2, ² -> 2
    for m in NUMBER_RE.finditer(text):
        found.append(norm_number(m.group(0)))
    if cfg.number_word_re:
        for m in cfg.number_word_re.finditer(text):
            found.append(cfg.number_words[re.sub(r"\s+", " ", m.group(1).lower())])
    return found


def norm_number(n):
    n = str(n).replace(",", "").strip().lower().rstrip(".")
    if n.startswith("."):
        n = "0" + n
    return n


def topic_terms(text, stopwords):
    text = text.lower().replace("colour", "color")
    terms = set()
    for w in re.findall(r"[a-z][a-z']+", text):
        w = w.strip("'")
        if w.endswith("'s"):
            w = w[:-2]
        if w in stopwords or len(w) < 3:
            continue
        for suffix in ("ing", "ed", "es", "s"):
            if w.endswith(suffix) and len(w) - len(suffix) >= 4:
                w = w[: -len(suffix)]
                break
        terms.add(w)
    return terms


def overlap(a, b):
    if not a or not b:
        return 0.0
    return len(a & b) / min(len(a), len(b))


def shingles(text, k):
    words = re.findall(r"[a-z0-9']+", text.lower())
    return {tuple(words[i:i + k]) for i in range(max(0, len(words) - k + 1))}


def jaccard(a, b):
    return len(a & b) / len(a | b) if (a | b) else 0.0


def norm_query(q):
    q = q.lower().replace("colour", "color")
    return norm_space(re.sub(r"[^a-z0-9 ]+", " ", q))


def load_baseline(cfg):
    out = []
    if cfg.baseline_dir.is_dir():
        for f in sorted(cfg.baseline_dir.glob("*.json")):
            d = load_json(f)
            seo = d.get("seo") or {}
            out.append({"handle": d["handle"], "title": d.get("title") or "", "body": d.get("body") or "",
                        "seo_title": seo.get("title_tag") or d.get("title") or "",
                        "seo_description": seo.get("description_tag") or d.get("summary") or ""})
    return out


class Checker:
    def __init__(self, cfg):
        self.cfg = cfg
        self.warnings = []

    # ---- per-sentence rules (shared by body, meta and baseline)
    def wording_rules(self, text, where, out):
        cfg = self.cfg
        for bid, rx in cfg.banned:
            if rx.search(text):
                out.append(Finding("banned-phrase", where, f"banned phrase or near variant ({bid})", text))
        for rx in cfg.health:
            if rx.search(text):
                out.append(Finding("health-reassurance", where,
                                   "health reassurance; the approved line is \"If a piece irritates your skin, stop wearing it.\" (C-009)", text))
                break
        for rx, fix in cfg.spelling:
            m = rx.search(text)
            if m:
                out.append(Finding("spelling", where, f"\"{m.group(0)}\": use \"{fix}\" (Canadian English, always \"jewelry\")", text))
        for rx in cfg.legacy:
            m = rx.search(text)
            if m:
                out.append(Finding("legacy-term", where, f"\"{m.group(0)}\": the previous product line is never mentioned (D-39, D-44, D-53)", text))
                break
        for cid, rx in cfg.commerce:
            m = rx.search(text)
            if m:
                out.append(Finding("fake-commerce", where, f"{cid}: \"{m.group(0)}\" (no ratings, reviews, scarcity, sales, pre-orders or prices)", text))
        for rx in cfg.placeholders:
            m = rx.search(text)
            if m:
                out.append(Finding("placeholder", where, f"placeholder or unfinished text \"{m.group(0)}\"", text))
                break

    def claim_rule(self, text, entries, where, out):
        """A claim word anywhere fails unless a cited approved entry contains the same claim
        (term-not-in-entry semantics, F2). Invented authority needs a P entry that says it."""
        cfg = self.cfg
        entries = entries or []
        texts = [fold(e.get("text", "")) for e in entries]
        p_texts = [fold(e.get("text", "")) for e in entries if e.get("part") == "P"]
        for cid, rx in cfg.claims:
            m = rx.search(text)
            if m and not any(rx.search(t) for t in texts):
                about = " about our pieces or brand" if any(p.search(text) for p in cfg.our_pieces) else ""
                out.append(Finding("claim-word", where,
                                   f"\"{m.group(0)}\" ({cid}){about} is not in any cited approved entry; banned unless proven (04 §1, COMP-02)", text))
        for aid, rx in cfg.authority:
            m = rx.search(text)
            if m and not any(rx.search(t) for t in p_texts):
                out.append(Finding("invented-authority", where,
                                   f"\"{m.group(0)}\" ({aid}): no invented experts, credentials or AI author; the byline is Parkdale Brass (google-guidance §4.2 item 4)", text))

    def question_exempt(self, text):
        """A nofact question is exempt from the material-word and care rules only when it is
        one sentence and names no care action or cleaning method (F3)."""
        cfg = self.cfg
        if not single_question(text):
            return False
        return not any(rx.search(text) for rx in cfg.care + cfg.question_blockers)

    def fact_rules(self, text, marker, where, out, is_question=False):
        """Marker, register, number, trigger-word, care and product rules for one cited unit."""
        cfg = self.cfg
        items = [x.strip() for x in marker.split(",") if x.strip()]
        if not items:
            out.append(Finding("bad-marker", where, "empty marker", text))
            return None
        nofact = items == ["nofact"]
        if "nofact" in items and not nofact:
            out.append(Finding("bad-marker", where, "nofact can't be combined with register IDs", text))
            return None
        entries = []
        if not nofact:
            for i in items:
                if not ID_RE.match(i):
                    out.append(Finding("bad-marker", where, f"\"{i}\" is not a register ID (P-001, G-001, C-001) or nofact", text))
                    continue
                e = cfg.entries.get(i)
                if e is None:
                    out.append(Finding("unknown-id", where, f"{i} is not in the facts register", text))
                    continue
                status = e.get("status")
                if status == "retired":
                    out.append(Finding("retired-id", where, f"{i} is retired", text))
                    continue
                if status != "approved":
                    out.append(Finding("unapproved-id", where, f"{i} is {status}, not approved by the owner", text))
                    continue
                review_by = parse_date(e.get("review_by"))
                if review_by and review_by < cfg.as_of:
                    out.append(Finding("expired-id", where, f"{i} was due for review on {review_by}", text))
                    continue
                entries.append(e)
            if len(entries) != len(items):
                return None   # the failures above already explain it
        # numbers: numbers_allowed plus the numbers written in the cited entries themselves
        allowed = set()
        for e in entries:
            for n in e.get("numbers_allowed", []):
                n = norm_number(n)
                allowed.add(cfg.number_words.get(n, n))
            allowed.update(numbers_in(fold(e.get("text", "")), cfg))
        for n in numbers_in(text, cfg):
            if norm_number(n) not in allowed:
                src = ", ".join(e["id"] for e in entries) or "nofact"
                out.append(Finding("number-not-in-entry", where, f"number \"{n}\" is not in numbers_allowed of {src}", text))
        # material and care words
        hits = [(tid, rx.search(text)) for tid, rx in cfg.terms]
        hits = [(tid, m) for tid, m in hits if m]
        if nofact:
            if hits and not is_question:
                words = ", ".join(f"\"{m.group(0)}\"" for _, m in hits)
                out.append(Finding("nofact-material-word", where, f"marked nofact but has material or care words ({words}); cite an entry", text))
        else:
            texts = [fold(e.get("text", "")) for e in entries]
            for tid, m in hits:
                rx = dict(cfg.terms)[tid]
                if not any(rx.search(t) for t in texts):
                    out.append(Finding("term-not-in-entry", where,
                                       f"\"{m.group(0)}\" ({tid}) does not appear in the cited entries {', '.join(e['id'] for e in entries)}", text))
        # care wording needs a C entry
        care = [rx.search(text) for rx in cfg.care]
        care = [m for m in care if m]
        if care and not is_question and not any(e.get("part") == "C" for e in entries):
            out.append(Finding("care-without-c-entry", where, f"care wording \"{care[0].group(0)}\" must cite a C entry", text))
        # product and finish names need a P entry
        prod = [rx.search(text) for rx in cfg.product_names]
        prod = [m for m in prod if m]
        if prod and not any(e.get("part") == "P" for e in entries):
            out.append(Finding("product-without-p-entry", where, f"\"{prod[0].group(0)}\" names our pieces; cite a P entry", text))
        return entries

    # ---- whole-draft check
    def check_draft(self, draft, others=(), record=False):
        """All failing rules for one draft; warnings go to self.warnings. record=True is for
        articles already live and committed under docs/redesign/content/journal/: the caps
        don't apply to them."""
        cfg, out = self.cfg, []
        self.warnings = []
        raw_meta, raw_body, handle = draft.meta, draft.body, draft.handle
        rules = cfg.rules

        # 0. text integrity, before any other rule (F1): every meta string, and the body
        #    with its entities decoded (&shy; and &#8203; are the same characters)
        for path, value in strings_in(raw_meta, "meta"):
            text_integrity(html.unescape(value), path, cfg.allowed_letters, out)
        text_integrity(html.unescape(raw_body), "body", cfg.allowed_letters, out)
        # every other rule sees the folded text (published text is never folded)
        meta = fold_obj(raw_meta)
        for key in META_TEXT_FIELDS:
            if isinstance(meta.get(key), str):
                meta[key] = html.unescape(meta[key])
        handle = fold(handle)

        # meta presence, author, tags, type
        for key in REQUIRED_META:
            if key not in raw_meta:
                out.append(Finding("meta-missing", "meta.json", f"required field \"{key}\" is missing"))
        if raw_meta.get("author") != rules["required_author"]:
            out.append(Finding("wrong-author", "meta.author", f"author must be exactly \"{rules['required_author']}\" (D-77 decision 5; never a person, never AI)", str(raw_meta.get("author"))))
        tags = raw_meta.get("tags") or []
        if not isinstance(tags, list):
            out.append(Finding("meta-tags", "meta.tags", "tags must be a list"))
            tags = []
        for t in rules["required_tags"]:
            if t not in tags:
                out.append(Finding("meta-tags", "meta.tags", f"tags must include \"{t}\""))
        for t in tags:   # tags are public (/blogs/news/tagged/<tag>) and part of the fingerprint (F7)
            if t not in rules["allowed_tags"]:
                out.append(Finding("meta-tags", "meta.tags", f"tag \"{t}\" is not allowed (allowed: {', '.join(rules['allowed_tags'])})", str(t)))
            if isinstance(t, str):
                self.wording_rules(fold(t), "meta.tags", out)
                self.claim_rule(fold(t), [], "meta.tags", out)
        if raw_meta.get("type") not in ("R", "N"):
            out.append(Finding("meta-type", "meta.type", "type must be \"R\" (rewrite) or \"N\" (new)"))
        if not HANDLE_RE.match(raw_meta.get("handle") or draft.path.name or ""):
            out.append(Finding("meta-handle", "meta.handle", "handle must be lowercase words joined by hyphens", str(handle)))
        if not isinstance(raw_meta.get("target_queries"), list) or not raw_meta.get("target_queries"):
            out.append(Finding("meta-missing", "meta.target_queries", "at least one target query is required"))
        if not isinstance(raw_meta.get("replaces_handles", []), list):
            out.append(Finding("meta-type", "meta.replaces_handles", "replaces_handles must be a list"))
        pub = published_meta(raw_meta)
        for key in rules.get("required_text_fields", []):
            if key in raw_meta and not pub[key]:
                out.append(Finding("meta-missing", f"meta.{key}", "this field can't be empty"))
        # lengths warn only: Google sets no limit (google-guidance §1.7, §1.8)
        for key, bounds in rules["length_guidance"].items():
            if key.startswith("_") or key not in raw_meta:
                continue
            lo, hi = bounds
            n = len(pub[key])
            if pub[key] and (n < lo or n > hi):
                self.warnings.append(Finding("meta-length", f"meta.{key}", f"{n} characters; guidance {lo} to {hi} (warning only)", pub[key], level="warn"))

        # markup: allow-listed tags and attributes only (F5), no structured data in the body
        parsed = parse_body(raw_body)
        bad_tags = sorted(set(t for t in parsed.tags if t not in cfg.html_tags))
        for tag in bad_tags:
            out.append(Finding("disallowed-html", "body", f"<{tag}> is not allowed in an article (allowed: {', '.join(sorted(cfg.html_tags))})"))
        bad_attrs = sorted(set((t, a) for t, a, _ in parsed.attrs if a not in cfg.html_attrs.get(t, set())))
        for tag, attr in bad_attrs:
            why = "event handlers are never allowed" if attr.lower().startswith("on") else "only a href, img src and img alt are allowed"
            out.append(Finding("disallowed-html", "body", f"attribute {attr} on <{tag}>: {why}"))
        for kind, data in parsed.markup:
            out.append(Finding("disallowed-html", "body", f"{kind} is not allowed in an article", data[:120]))
        for rx in cfg.structured:
            m = rx.search(raw_body)
            if m:
                out.append(Finding("structured-data", "body", f"\"{m.group(0)}\": no script, JSON-LD, microdata or FAQPage/HowTo/Review markup in an article body (google-guidance §4.2 item 6)"))
                break
        for src in parsed.image_srcs:
            ok, why = self.image_src_ok(src)
            if not ok:
                out.append(Finding("image-not-allowed", "body img", why, src))

        # units: meta fields then body blocks, then image alts
        units = []   # (where, cited, uncited, group, is_heading)
        for key in META_TEXT_FIELDS:
            value = meta.get(key) or ""
            if not norm_space(strip_markers(value)):
                continue
            c, u = segments(value, sentence_split=False)
            units.append((f"meta.{key}", c, u, f"meta.{key}", False))
        for i, b in enumerate(parsed.blocks, 1):
            c, u = segments(fold(b["text"]), sentence_split=True)
            units.append((f"body {b['tag']} #{i}", c, u, b["group"], b["tag"] in HEADING_TAGS))
        for i, alt in enumerate(parsed.images, 1):
            if norm_space(strip_markers(alt)):
                c, u = segments(fold(alt), sentence_split=False)
                units.append((f"body img alt #{i}", c, u, f"img{i}", False))

        disclosure_found = 0
        group_text = {}
        for where, cited, uncited, group, is_heading in units:
            for text, marker in uncited:
                if marker is not None:
                    out.append(Finding("bad-marker", where, f"marker {{{{{marker}}}}} has no sentence before it"))
                else:
                    out.append(Finding("uncited-sentence", where, "sentence has no {{ID}} or {{nofact}} marker", text))
                    self.wording_rules(text, where, out)
                    self.claim_rule(text, [], where, out)
            for text, marker in cited:
                if text == rules["disclosure"] and marker.strip() == "nofact" and not where.startswith("meta."):
                    disclosure_found += 1
                    continue
                entries = self.fact_rules(text, marker, where, out, is_question=self.question_exempt(text))
                self.wording_rules(text, where, out)
                self.claim_rule(text, entries, where, out)
                group_text.setdefault(group, []).append(text)
        if not disclosure_found:
            out.append(Finding("missing-disclosure", "body",
                               f"the disclosure line \"{rules['disclosure']}\" must be present, exactly, marked {{{{nofact}}}} (D-77 decision 6)"))
        elif disclosure_found > 1:
            out.append(Finding("missing-disclosure", "body", "the disclosure line appears more than once; use it once"))

        # gold wording in the same paragraph as our products or finishes (COMP-06)
        for group, texts in group_text.items():
            joined = " ".join(texts)
            g = next((m for m in (rx.search(joined) for rx in cfg.gold) if m), None)
            if g and any(rx.search(joined) for rx in cfg.our_pieces + cfg.product_names):
                out.append(Finding("gold-near-product", str(group) if str(group).startswith("meta") else f"body paragraph {group}",
                                   f"\"{g.group(0)}\" in the same paragraph as our pieces or finishes (COMP-06)", joined))
        fpub = {k: fold(v) if isinstance(v, str) else v for k, v in published_meta(meta).items()}
        queries = [q for q in (meta.get("target_queries") or []) if isinstance(q, str)]
        gold_topic = " ".join([handle or "", fpub["title"], fpub["seo_title"]] + queries)
        if any(rx.search(gold_topic) for rx in cfg.gold):
            cited_ids = set()
            for m in MARKER.finditer(raw_body):
                cited_ids.update(x.strip() for x in m.group(1).split(","))
            if not cited_ids & set(rules["finish_entry_ids"]):
                out.append(Finding("gold-article-missing-finish", "body",
                                   f"a gold article must cite {', '.join(rules['finish_entry_ids'])} (our finishes are Raw brass and Chrome, COMP-06)"))

        # titles: clickbait and keyword stuffing (google-guidance §4.2 item 2)
        for key in ("title", "seo_title"):
            value = fpub.get(key) or ""
            for rx in cfg.clickbait:
                m = rx.search(value)
                if m:
                    out.append(Finding("clickbait-title", f"meta.{key}", f"\"{m.group(0)}\" is clickbait or exaggeration in a title", value))
                    break
            counts = {}
            for w in re.findall(r"[a-z][a-z']+", value.lower()):
                if len(w) < 3 or w in cfg.title_ignore:
                    continue
                w = w[:-1] if w.endswith("s") and len(w) > 4 else w
                counts[w] = counts.get(w, 0) + 1
            stuffed = sorted(w for w, n in counts.items() if n > cfg.max_repeats)
            if stuffed:
                out.append(Finding("keyword-stuffing", f"meta.{key}", f"{', '.join(stuffed)} used more than {cfg.max_repeats} times in one title", value))

        # legacy and blocked topics in handle, title and queries
        topic_fields = {"meta.handle": (handle or "").replace("-", " "), "meta.title": fpub["title"], "meta.seo_title": fpub["seo_title"]}
        for i, q in enumerate(queries, 1):
            topic_fields[f"meta.target_queries[{i}]"] = q
        for where, value in topic_fields.items():
            for bid, rx in cfg.blocked:
                if rx.search(value):
                    out.append(Finding("blocked-topic", where, f"blocked topic ({bid}): nickel, safety, toxicity and earrings stay blocked (D-77 decision 10)", value))
                    break
            if where in ("meta.handle",) or where.startswith("meta.target_queries"):
                for rx in cfg.legacy:
                    m = rx.search(value)
                    if m:
                        out.append(Finding("legacy-term", where, f"\"{m.group(0)}\": the previous product line is never mentioned", value))
                        break

        # links
        allowed = cfg.allowed_paths()
        own_hosts = set(rules["allowed_links"]["own_hosts"])
        ext_hosts = set(rules["allowed_links"]["external_hosts"])
        for href in parsed.links:
            ok, why = self.link_ok(href, allowed, own_hosts, ext_hosts)
            if not ok:
                out.append(Finding("link-not-allowed", "body link", why, href))

        # queue membership, type and merges
        item = cfg.queue_item(handle)
        live = cfg.live_handles()
        if item is None:
            out.append(Finding("not-in-queue", "meta.handle", "handle is not in topic-queue.json (Gate 0: the owner approves topics first)", handle))
        else:
            if item.get("status") in ("held", "blocked", "rejected"):
                reason = item.get("hold_reason") or item.get("status")
                out.append(Finding("topic-held", "meta.handle", f"queue status is {item.get('status')}: {reason}", handle))
            if item.get("type") and raw_meta.get("type") and item.get("type") != raw_meta.get("type"):
                out.append(Finding("meta-type", "meta.type", f"queue says type {item.get('type')}"))
            extra = set(raw_meta.get("replaces_handles") or []) - set(item.get("merges", []))
            if extra:
                out.append(Finding("bad-merge", "meta.replaces_handles", f"not merges of this queue item: {', '.join(sorted(extra))}"))
        if raw_meta.get("type") == "R" and handle not in live:
            out.append(Finding("meta-type", "meta.handle", "a rewrite (R) must keep the URL of a live article"))
        # a committed record of a new article is live under its own handle by then
        if raw_meta.get("type") == "N" and handle in live and not record:
            out.append(Finding("meta-type", "meta.handle", "a new article (N) can't reuse a live handle"))

        # duplicate topics, titles and descriptions
        out.extend(self.duplicate_rules(draft, others))
        # caps
        if not record:
            out.extend(self.cap_rules(draft))
        return out

    def image_src_ok(self, src):
        """img src: https on the shop's own hosts or the Shopify CDN only (F5)."""
        src = (src or "").strip()
        if not src:
            return False, "img without src"
        if "\\" in src or any(ord(c) < 33 for c in src):
            return False, "img src has a backslash or control character"
        try:
            u = urllib.parse.urlsplit(src)
        except ValueError:
            return False, "img src can't be parsed"
        if u.scheme.lower() != "https" or u.username or u.password or u.port:
            return False, "img src must be https://, with no user or port"
        if (u.hostname or "").lower() not in self.cfg.image_hosts:
            return False, f"image host {u.hostname} is not allowed (allowed: {', '.join(sorted(self.cfg.image_hosts))})"
        return True, ""

    def link_ok(self, href, allowed, own_hosts, ext_hosts):
        href = (href or "").strip()
        if not href:
            return False, "empty link"
        if "?" in href:
            return False, "no query strings in links (tracking parameters and arbitrary parameters, F12)"
        if href.startswith("#"):
            return True, ""
        m = re.match(r"^(?:https?:)?//([^/]+)(/[^?#]*)?", href, re.I)
        if m:
            host = m.group(1).lower()
            if host in own_hosts:
                path = m.group(2) or "/"
            elif host in ext_hosts:
                return True, ""
            else:
                return False, f"external host {host} is not on the allowed list"
        elif re.match(r"^[a-z]+:", href, re.I):
            return False, "only site links are allowed"
        else:
            path = href.split("?", 1)[0].split("#", 1)[0]
        path = path.rstrip("/") or "/"
        if path == "/collections/all":
            return False, "/collections/all is never linked (D-08)"
        if path not in allowed:
            return False, f"{path} is not an allowed destination (pages, the four products, jewelry collections, kept journal articles)"
        return True, ""

    def duplicate_rules(self, draft, others):
        cfg, out = self.cfg, []
        meta, handle = draft.meta, draft.handle
        exclude = {handle, *(meta.get("replaces_handles") or [])}
        queries = meta.get("target_queries") or []
        sig = topic_terms(" ".join([handle.replace("-", " ")] + list(queries)), cfg.stopwords)
        body_sh = shingles(visible_text(draft.body), cfg.dup["shingle_size"])
        threshold = cfg.dup["topic_overlap_min"]
        # 1. target queries against every other queue item and control
        mine = {norm_query(q) for q in queries}
        pool = cfg.queue_items() + list(cfg.queue.get("controls", []))
        for item in pool:
            if item.get("handle") in exclude:
                continue
            for q in item.get("target_queries", []):
                nq = norm_query(q)
                for m in mine:
                    tj = jaccard(set(m.split()), set(nq.split()))
                    if m == nq or tj >= cfg.dup["query_token_jaccard_max"]:
                        out.append(Finding("duplicate-query", "meta.target_queries",
                                           f"\"{m}\" overlaps \"{q}\" of {item['handle']} (one URL per search question)"))
        # 2. topic and text against the baseline journal and other drafts
        candidates = [(a["handle"], topic_terms(a["handle"].replace("-", " ") + " " + a["title"], cfg.stopwords),
                       visible_text(a["body"])) for a in load_baseline(cfg)]
        for o in others:
            if o.path.resolve() == draft.path.resolve():
                continue
            oq = o.meta.get("target_queries") or []
            candidates.append((o.handle, topic_terms(" ".join([o.handle.replace("-", " ")] + list(oq)), cfg.stopwords),
                               visible_text(o.body)))
        # 3. SEO titles and descriptions must be unique across the journal and drafts
        #    (google-guidance §4.3 item 2). A rewrite may keep its own old title.
        pub = {k: norm_query(fold(v)) if isinstance(v, str) else v for k, v in published_meta(meta).items()}
        theirs = [(a["handle"], [a["title"], a["seo_title"]], [a["seo_description"]]) for a in load_baseline(cfg)]
        for o in others:
            if o.path.resolve() == draft.path.resolve():
                continue
            op = published_meta(o.meta)
            theirs.append((o.handle, [op["title"], op["seo_title"]], [op["seo_description"], op["excerpt"]]))
        for other, titles, descs in theirs:
            if other in exclude:
                continue
            titles = {norm_query(fold(t)) for t in titles if t}
            descs = {norm_query(fold(d)) for d in descs if d}
            for key in ("title", "seo_title"):
                if pub[key] and pub[key] in titles:
                    out.append(Finding("duplicate-title", f"meta.{key}", f"same title as {other}; every article needs its own title"))
            if pub["seo_description"] and pub["seo_description"] in descs:
                out.append(Finding("duplicate-description", "meta.seo_description", f"same description as {other}; every article needs its own"))
        seen = set()
        for other, osig, otext in candidates:
            if other in exclude or other in seen:
                continue
            seen.add(other)
            ov = overlap(sig, osig)
            if ov >= threshold:
                out.append(Finding("duplicate-topic", "meta",
                                   f"topic overlaps {other} ({ov:.2f} >= {threshold}; shared: {', '.join(sorted(sig & osig))})"))
            tj = jaccard(body_sh, shingles(otext, cfg.dup["shingle_size"]))
            if tj >= cfg.dup["text_jaccard_max"]:
                out.append(Finding("duplicate-text", "body", f"text is {tj:.2f} similar to {other} (3-word shingles)"))
        return out

    def cap_rules(self, draft):
        cfg, out = self.cfg, []
        caps = cfg.queue.get("caps", {})
        handle, as_of = draft.handle, cfg.as_of
        sent = []
        for item in cfg.queue_items():
            if item.get("handle") == handle:
                continue
            d = parse_date(item.get("sent_to_owner_on"))
            if d:
                sent.append((d, item))
        month = [(d, i) for d, i in sent if (d.year, d.month) == (as_of.year, as_of.month)]
        week = [(d, i) for d, i in sent if d.isocalendar()[:2] == as_of.isocalendar()[:2]]
        if len(month) >= caps.get("per_month", 4):
            out.append(Finding("cap-month", "topic-queue", f"{len(month)} pieces already sent to the owner in {as_of:%Y-%m}; the cap is {caps.get('per_month', 4)}"))
        if len(week) >= caps.get("per_week_to_owner", 1):
            out.append(Finding("cap-week", "topic-queue", f"{len(week)} piece(s) already sent to the owner in ISO week {as_of.isocalendar()[1]}; the cap is {caps.get('per_week_to_owner', 1)}"))
        if draft.meta.get("type") == "N":
            new = [i for d, i in month if i.get("type") == "N"]
            for item in cfg.queue_items():
                p = parse_date(item.get("published_on"))
                if item.get("type") == "N" and p and (p.year, p.month) == (as_of.year, as_of.month) \
                        and item.get("handle") != handle and item not in new:
                    new.append(item)
            if len(new) >= caps.get("new_urls_per_month", 1):
                out.append(Finding("cap-new-url", "topic-queue",
                                   f"a new URL already went out in {as_of:%Y-%m} ({', '.join(i['handle'] for i in new)}); the cap is {caps.get('new_urls_per_month', 1)}"))
        return out

    # ---- baseline report
    def check_baseline(self):
        cfg, out = self.cfg, []
        articles = load_baseline(cfg)
        allowed = cfg.allowed_paths()
        own_hosts = set(cfg.rules["allowed_links"]["own_hosts"])
        for a in articles:
            where = a["handle"]
            parsed = parse_body(a["body"])
            texts = [fold(a["title"])] + [fold(norm_space(b["text"])) for b in parsed.blocks]
            for block in texts:
                for s in split_sentences(block):
                    self.wording_rules(s, where, out)
                    self.claim_rule(s, [], where, out)   # the journal cites nothing: every claim word is reported
            for b in parsed.blocks:
                t = fold(norm_space(b["text"]))
                g = next((m for m in (rx.search(t) for rx in cfg.gold) if m), None)
                if g and any(rx.search(t) for rx in cfg.our_pieces + cfg.product_names):
                    out.append(Finding("gold-near-product", where, f"\"{g.group(0)}\" near our pieces", t))
            for href in parsed.links:
                ok, why = self.link_ok(href, allowed, own_hosts, set())
                if not ok:
                    out.append(Finding("link-not-allowed", where, why, href))
        for a, b, ov, shared in baseline_duplicates(cfg, articles):
            out.append(Finding("duplicate-topic", f"{a} / {b}", f"topic overlap {ov:.2f} (shared: {', '.join(shared)})"))
        return out


def baseline_duplicates(cfg, articles=None):
    """Pairs of baseline articles answering the same question (handle + title terms)."""
    articles = articles if articles is not None else load_baseline(cfg)
    sigs = [(a["handle"], topic_terms(a["handle"].replace("-", " ") + " " + a["title"], cfg.stopwords)) for a in articles]
    out = []
    for i, (ha, sa) in enumerate(sigs):
        for hb, sb in sigs[i + 1:]:
            ov = overlap(sa, sb)
            if ov >= cfg.dup["topic_overlap_min"]:
                out.append((ha, hb, ov, sorted(sa & sb)))
    return out


# ------------------------------------------------------------ config validation

def validate_config(cfg):
    out = []
    seen = set()
    for e in cfg.register.get("entries", []):
        eid = e.get("id", "?")
        where = f"facts-register {eid}"
        if not ID_RE.match(eid):
            out.append(Finding("register", where, "bad id"))
        if eid in seen:
            out.append(Finding("register", where, "duplicate id"))
        seen.add(eid)
        for key in ("part", "text", "source", "status", "numbers_allowed"):
            if key not in e:
                out.append(Finding("register", where, f"missing {key}"))
        if e.get("part") != eid[:1]:
            out.append(Finding("register", where, "part must match the id prefix"))
        if e.get("status") not in ("proposed", "approved", "retired"):
            out.append(Finding("register", where, "status must be proposed, approved or retired"))
        if e.get("status") == "approved":
            if not e.get("approved_by") or not parse_date(e.get("approved_on")):
                out.append(Finding("register", where, "an approved entry needs approved_by and approved_on"))
            if not e.get("source") or "TO BE SOURCED" in str(e.get("source")):
                out.append(Finding("register", where, "an approved entry needs a named source"))
            if not parse_date(e.get("review_by")):
                out.append(Finding("register", where, "an approved entry needs review_by"))
            if "CANDIDATE" in str(e.get("text")):
                out.append(Finding("register", where, "candidate wording can't be approved; write the sourced wording"))
        for n in e.get("numbers_allowed", []):
            if not isinstance(n, str):
                out.append(Finding("register", where, "numbers_allowed holds strings"))
    handles = set()
    for item in cfg.queue_items():
        h = item.get("handle", "")
        if not HANDLE_RE.match(h):
            out.append(Finding("queue", f"topic-queue {h}", "bad handle"))
        if h in handles:
            out.append(Finding("queue", f"topic-queue {h}", "handle listed twice"))
        handles.add(h)
        if item.get("type") not in ("R", "N"):
            out.append(Finding("queue", f"topic-queue {h}", "type must be R or N"))
        if item.get("status") not in cfg.queue.get("statuses", []):
            out.append(Finding("queue", f"topic-queue {h}", f"unknown status {item.get('status')}"))
        if item.get("type") == "R" and h not in cfg.live_handles() and item.get("status") != "held":
            out.append(Finding("queue", f"topic-queue {h}", "a rewrite must point at a live article"))
    # caps in the queue itself
    caps = cfg.queue.get("caps", {})
    by_month, by_week, new_by_month = {}, {}, {}
    for item in cfg.queue_items():
        d = parse_date(item.get("sent_to_owner_on"))
        if d:
            by_month.setdefault((d.year, d.month), []).append(item["handle"])
            by_week.setdefault(d.isocalendar()[:2], []).append(item["handle"])
            if item.get("type") == "N":
                new_by_month.setdefault((d.year, d.month), []).append(item["handle"])
    for k, v in by_month.items():
        if len(v) > caps.get("per_month", 4):
            out.append(Finding("queue", "topic-queue caps", f"{len(v)} pieces sent in {k[0]}-{k[1]:02d}"))
    for k, v in by_week.items():
        if len(v) > caps.get("per_week_to_owner", 1):
            out.append(Finding("queue", "topic-queue caps", f"{len(v)} pieces sent in week {k}"))
    for k, v in new_by_month.items():
        if len(v) > caps.get("new_urls_per_month", 1):
            out.append(Finding("queue", "topic-queue caps", f"{len(v)} new URLs in {k[0]}-{k[1]:02d}"))
    for a in cfg.live.get("articles", []):
        if not str(a.get("id", "")).startswith("gid://shopify/Article/") or not a.get("handle"):
            out.append(Finding("live", "live-articles", f"bad row {a}"))
    for section in ("banned_phrases", "claim_words", "fake_commerce", "material_care_terms", "blocked_topic_terms",
                    "invented_authority", "structured_data_markers", "question_exempt_blockers", "allowed_tags"):
        if not cfg.rules.get(section):
            out.append(Finding("rules", "rules.json", f"{section} is empty"))
    return out


# --------------------------------------------------------------------- fixtures

def fixture_config(fixtures_dir, overrides=None):
    fixtures_dir = pathlib.Path(fixtures_dir)
    base = load_json(fixtures_dir / "config.json")
    base.update(overrides or {})
    def p(key):
        return fixtures_dir / base[key] if base.get(key) else None
    return Config(register=p("register"), queue=p("queue"), live=p("live"),
                  rules=p("rules"), as_of=parse_date(base.get("date")))


def run_fixtures(fixtures_dir):
    """Every bad fixture fails with its expected rule; every good one passes; every warn
    fixture passes with its expected warning."""
    fixtures_dir = pathlib.Path(fixtures_dir)
    problems, count = [], 0
    for kind in ("bad", "good", "warn"):
        for d in sorted((fixtures_dir / "drafts" / kind).glob("*/")):
            if not (d / "meta.json").exists():
                continue
            count += 1
            expected = load_json(d / "expected.json") if (d / "expected.json").exists() else {}
            cfg = fixture_config(fixtures_dir, expected.get("config"))
            others = [Draft(fixtures_dir / o) for o in expected.get("compare_with", [])]
            checker = Checker(cfg)
            findings = checker.check_draft(Draft(d), others)
            rules = {f.rule for f in findings}
            if kind == "bad" and expected.get("rule") not in rules:
                problems.append(f"fixture {d.name}: expected [{expected.get('rule')}], got {sorted(rules) or 'a pass'}")
            if kind in ("good", "warn") and findings:
                problems.append(f"fixture {d.name}: expected a pass, got:\n" + "\n".join(f"    {f}" for f in findings))
            if kind == "warn" and expected.get("rule") not in {w.rule for w in checker.warnings}:
                problems.append(f"fixture {d.name}: expected the warning [{expected.get('rule')}]")
    return count, problems


# -------------------------------------------------------------------------- CLI

def draft_dirs(root):
    root = pathlib.Path(root)
    if not root.is_dir():
        return []
    return [p for p in sorted(root.iterdir()) if (p / "meta.json").exists() and (p / "body.html").exists()]


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    ap.add_argument("drafts", nargs="*", help="draft folders (meta.json + body.html)")
    ap.add_argument("--all", action="store_true", help="CI mode")
    ap.add_argument("--baseline", action="store_true", help="report on the saved journal (exit 0)")
    ap.add_argument("--strip", metavar="DRAFT", help="print the published body")
    ap.add_argument("--fingerprint", metavar="DRAFT", help="print the approval fingerprint")
    ap.add_argument("--register")
    ap.add_argument("--rules")
    ap.add_argument("--queue")
    ap.add_argument("--live")
    ap.add_argument("--baseline-dir")
    ap.add_argument("--date", help="check caps and review dates as of YYYY-MM-DD (default today)")
    args = ap.parse_args(argv)

    if args.strip or args.fingerprint:
        d = Draft(args.strip or args.fingerprint)
        print(strip_markers(d.body) if args.strip else fingerprint(d.meta, d.body))
        return 0

    cfg = Config(register=args.register, rules=args.rules, queue=args.queue, live=args.live,
                 baseline_dir=args.baseline_dir, as_of=parse_date(args.date))
    checker = Checker(cfg)

    if args.baseline:
        findings = checker.check_baseline()
        by_rule = {}
        for f in findings:
            print(f)
            by_rule[f.rule] = by_rule.get(f.rule, 0) + 1
        print("\nBaseline report (report only, nothing fails): " +
              (", ".join(f"{k} {v}" for k, v in sorted(by_rule.items())) or "no findings"))
        return 0

    failures = 0
    if args.all:
        for f in validate_config(cfg):
            print(f)
            failures += 1
        drafts = [Draft(p) for p in draft_dirs(DEFAULTS["drafts_dir"])]
        for d in drafts:
            fs = checker.check_draft(d, drafts, record=True)
            for f in fs + checker.warnings:
                print(f"{d.handle}: {f}")
            failures += len(fs)
        count, problems = run_fixtures(DEFAULTS["fixtures_dir"])
        for p in problems:
            print(f"FAIL [fixtures] {p}")
        failures += len(problems)
        print(f"\nChecked config, {len(drafts)} journal record(s) and {count} fixture draft(s): "
              f"{'FAILED' if failures else 'passed'}.")
        return 1 if failures else 0

    if not args.drafts:
        ap.error("give a draft folder, --all, --baseline, --strip or --fingerprint")
    drafts = [Draft(p) for p in args.drafts]
    others = drafts + [Draft(p) for p in draft_dirs(DEFAULTS["drafts_dir"])]
    for d in drafts:
        fs = checker.check_draft(d, others)
        print(f"== {d.path} ({d.handle})")
        for f in fs + checker.warnings:
            print(f)
        if not fs:
            print(f"PASS  fingerprint {fingerprint(d.meta, d.body)}")
        failures += len(fs)
    return 1 if failures else 0


if __name__ == "__main__":
    sys.exit(main())
