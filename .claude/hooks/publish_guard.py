#!/usr/bin/env python3
"""Publish guard: a Claude Code PreToolUse hook for the Parkdale Brass journal.

Plan: docs/redesign/seo-article-automation-plan.md section 3.3 (decision D-77).
Docs: docs/redesign/seo/README.md, section "Publish guard".

What it does, in short:
  DENY  articleDelete, blogDelete, themePublish (GraphQL, the Shopify theme_publish
        tool, `shopify theme publish` or `theme push --publish`), SHOPIFY_FLAG_PUBLISH /
        LIVE / ALLOW_LIVE, writes to the live or a protected theme (themes.json), and
        articleCreate unless the article input sets isPublished to the literal boolean false.
  ASK   any mutation that sets isPublished to anything but false, or sets a
        publishDate / publishedAt; articleUpdate on a live article; any urlRedirect*
        mutation; metafield writes on a live article; themeDelete; product
        publishing; and anything about articles, redirects, themes or publishing
        that cannot be parsed with confidence.
  PASS  everything else (no output), so read-only queries and unrelated mutations
        go through Claude Code's normal permission flow untouched.

Hook contract, quoted from https://code.claude.com/docs/en/hooks (read 2026-12-10):
  - Input on stdin, e.g. {"hook_event_name": "PreToolUse", "tool_name": "Bash",
    "tool_input": {"command": "npm test", ...}, "cwd": ..., "permission_mode": ...}.
  - "PreToolUse returns its decision inside a `hookSpecificOutput` object."
    {"hookSpecificOutput": {"hookEventName": "PreToolUse",
     "permissionDecision": "deny", "permissionDecisionReason": "..."}}
  - "`"deny"` prevents the tool call. `"ask"` prompts the user to confirm."
  - permissionDecisionReason: "For `"ask"`, shown to the user in the permission
    prompt. When Claude Code denies the call in a `-p` run where no one can answer
    that prompt, Claude reads the reason in the tool result instead. For `"deny"`,
    shown to Claude."
  - "Exit code 0 with no output means the hook has no decision to report, so the
    tool call continues through the normal permission flow."
  - "When multiple PreToolUse hooks return different decisions, precedence is
    `deny` > `defer` > `ask` > `allow`."
  - "`${CLAUDE_PROJECT_DIR}`: the project root where the session started."

Fail closed: any internal error prints an "ask" decision. Python standard library only.
"""
import json
import os
import re
import shlex
import sys

# Theme IDs come from docs/redesign/seo/themes.json (PB_THEMES overrides the path).
# The live theme changed on launch (168071168322 is now the unpublished Craft
# rollback), so nothing is hard-coded: a missing file means every theme is unknown.

MAX_SHOWN = 1500  # characters of the mutation shown in a reason

DENY, ASK, PASS = "deny", "ask", None
_RANK = {DENY: 2, ASK: 1, PASS: 0}


class Verdict:
    def __init__(self):
        self.decision = PASS
        self.reasons = []

    def add(self, decision, reason):
        if _RANK[decision] > _RANK[self.decision]:
            self.decision = decision
        if decision and reason not in self.reasons:
            self.reasons.append(reason)


# --------------------------------------------------------------------------- live articles

def project_dir():
    env = os.environ.get("CLAUDE_PROJECT_DIR")
    if env:
        return env
    return os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))


def load_live_ids():
    """Numeric IDs of live articles, or None meaning "unknown: treat every article as live"."""
    path = os.environ.get("PB_LIVE_ARTICLES") or os.path.join(
        project_dir(), "docs", "redesign", "seo", "live-articles.json")
    try:
        with open(path, encoding="utf-8") as f:
            data = json.load(f)
        ids = set()
        for art in data["articles"]:
            num = gid_number(art["id"])
            if num is None:
                return None
            ids.add(num)
        return ids
    except Exception:
        return None


def gid_number(value):
    """The numeric part of a GID or ID, without leading zeros (Shopify ignores them)."""
    if isinstance(value, bool) or value is None:
        return None
    if isinstance(value, int):
        return str(value) if value >= 0 else None
    if not isinstance(value, str):
        return None
    m = re.fullmatch(r"\s*(?:gid://shopify/[A-Za-z]+/)?([0-9]+)(?:\?.*)?\s*", value, re.ASCII)
    return str(int(m.group(1))) if m else None


def load_themes():
    """{'live': set, 'protected': set, 'preview': set} or None (unknown: fail closed)."""
    path = os.environ.get("PB_THEMES") or os.path.join(
        project_dir(), "docs", "redesign", "seo", "themes.json")
    try:
        with open(path, encoding="utf-8") as f:
            data = json.load(f)
        out = {}
        for key, name in (("live", "live_theme_ids"), ("protected", "protected_theme_ids"),
                          ("preview", "preview_theme_ids")):
            ids = set()
            for raw in data[name]:
                num = gid_number(raw)
                if num is None:
                    return None
                ids.add(num)
            out[key] = ids
        if not out["live"]:
            return None
        out["preview"] -= out["live"] | out["protected"]
        return out
    except Exception:
        return None


def theme_class(value, themes):
    """'live', 'protected', 'preview' or 'unknown' for a theme ID, GID or name."""
    num = gid_number(value) if not isinstance(value, Unresolved) else None
    if num is None or themes is None:
        return "unknown"
    for key in ("live", "protected", "preview"):
        if num in themes[key]:
            return key
    return "unknown"


def theme_verdict(value, verdict, what, unknown=None, live=None):
    """Deny writes to the live or a protected theme; ask for any theme not known to be a preview."""
    themes = load_themes()
    cls = theme_class(value, themes)
    if cls in ("live", "protected"):
        verdict.add(live or DENY, f"{what}: theme {value!r} is the {cls} theme (docs/redesign/seo/themes.json); never allowed")
    elif cls == "unknown":
        why = "themes.json is missing or unreadable" if themes is None else "not a known preview theme"
        verdict.add(unknown or ASK, f"{what}: theme {value!r} is {why} (it may be live); the owner decides")


def gid_type(value):
    if not isinstance(value, str):
        return None
    m = re.match(r"\s*gid://shopify/([A-Za-z]+)/", value)
    return m.group(1) if m else None


# --------------------------------------------------------------------------- GraphQL parsing

class ParseError(Exception):
    pass


class Unresolved:
    """A value the guard cannot know (a variable that is missing, or not a literal)."""

    def __init__(self, why):
        self.why = why

    def __repr__(self):
        return f"<unresolved: {self.why}>"


_PUNCT = set("!$&():=@[]{}|")


def tokenize(src):
    tokens = []
    i, n = 0, len(src)
    while i < n:
        c = src[i]
        if c in " \t\r\n,﻿":
            i += 1
        elif c == "#":
            while i < n and src[i] not in "\r\n":
                i += 1
        elif src.startswith("...", i):
            tokens.append(("punct", "..."))
            i += 3
        elif c in _PUNCT:
            tokens.append(("punct", c))
            i += 1
        elif src.startswith('"""', i):
            j = i + 3
            buf = []
            while True:
                if j >= n:
                    raise ParseError("unterminated block string")
                if src.startswith('\\"""', j):
                    buf.append('"""')
                    j += 4
                elif src.startswith('"""', j):
                    j += 3
                    break
                else:
                    buf.append(src[j])
                    j += 1
            tokens.append(("string", "".join(buf)))
            i = j
        elif c == '"':
            j = i + 1
            buf = []
            while True:
                if j >= n or src[j] in "\r\n":
                    raise ParseError("unterminated string")
                ch = src[j]
                if ch == '"':
                    j += 1
                    break
                if ch == "\\":
                    if j + 1 >= n:
                        raise ParseError("bad escape")
                    e = src[j + 1]
                    simple = {'"': '"', "\\": "\\", "/": "/", "b": "\b", "f": "\f",
                              "n": "\n", "r": "\r", "t": "\t"}
                    if e in simple:
                        buf.append(simple[e])
                        j += 2
                    elif e == "u":
                        m = re.match(r"\{([0-9A-Fa-f]+)\}|([0-9A-Fa-f]{4})", src[j + 2:])
                        if not m:
                            raise ParseError("bad unicode escape")
                        buf.append(chr(int(m.group(1) or m.group(2), 16)))
                        j += 2 + m.end()
                    else:
                        raise ParseError("bad escape")
                else:
                    buf.append(ch)
                    j += 1
            tokens.append(("string", "".join(buf)))
            i = j
        elif c.isalpha() or c == "_":
            m = re.compile(r"[_A-Za-z][_0-9A-Za-z]*").match(src, i)
            tokens.append(("name", m.group(0)))
            i = m.end()
        elif c.isdigit() or c == "-":
            m = re.compile(r"-?\d+(\.\d+)?([eE][+-]?\d+)?").match(src, i)
            if not m:
                raise ParseError("bad number")
            text = m.group(0)
            tokens.append(("number", float(text) if (m.group(1) or m.group(2)) else int(text)))
            i = m.end()
        else:
            raise ParseError(f"unexpected character {c!r}")
    return tokens


class Parser:
    def __init__(self, src):
        self.toks = tokenize(src)
        self.i = 0

    def peek(self, k=0):
        j = self.i + k
        return self.toks[j] if j < len(self.toks) else ("eof", None)

    def take(self):
        t = self.peek()
        if t[0] == "eof":
            raise ParseError("unexpected end of document")
        self.i += 1
        return t

    def expect(self, kind, value=None):
        t = self.take()
        if t[0] != kind or (value is not None and t[1] != value):
            raise ParseError(f"expected {value or kind}, got {t[1]!r}")
        return t

    def at(self, kind, value=None):
        t = self.peek()
        return t[0] == kind and (value is None or t[1] == value)

    # document
    def document(self):
        ops, frags = [], {}
        if not self.toks:
            raise ParseError("empty document")
        while not self.at("eof"):
            if self.at("punct", "{"):
                ops.append({"type": "query", "name": None, "vars": {}, "sel": self.selection_set()})
            elif self.at("name", "fragment"):
                self.take()
                name = self.expect("name")[1]
                self.expect("name", "on")
                cond = self.expect("name")[1]
                self.directives()
                frags[name] = {"on": cond, "sel": self.selection_set()}
            elif self.at("name") and self.peek()[1] in ("query", "mutation", "subscription"):
                op_type = self.take()[1]
                name = self.take()[1] if self.at("name") else None
                var_defs = self.variable_definitions() if self.at("punct", "(") else {}
                self.directives()
                ops.append({"type": op_type, "name": name, "vars": var_defs,
                            "sel": self.selection_set()})
            else:
                raise ParseError(f"unexpected {self.peek()[1]!r} at top level")
        return ops, frags

    def variable_definitions(self):
        defs = {}
        self.expect("punct", "(")
        while not self.at("punct", ")"):
            self.expect("punct", "$")
            name = self.expect("name")[1]
            self.expect("punct", ":")
            self.type_ref()
            default = None
            has_default = False
            if self.at("punct", "="):
                self.take()
                default = self.value(const=True)
                has_default = True
            self.directives()
            defs[name] = (has_default, default)
        self.take()
        return defs

    def type_ref(self):
        if self.at("punct", "["):
            self.take()
            self.type_ref()
            self.expect("punct", "]")
        else:
            self.expect("name")
        if self.at("punct", "!"):
            self.take()

    def directives(self):
        while self.at("punct", "@"):
            self.take()
            self.expect("name")
            if self.at("punct", "("):
                self.arguments()

    def selection_set(self):
        self.expect("punct", "{")
        sels = []
        while not self.at("punct", "}"):
            if self.at("punct", "..."):
                self.take()
                if self.at("name") and self.peek()[1] != "on":
                    name = self.take()[1]
                    self.directives()
                    sels.append({"kind": "spread", "name": name})
                else:
                    cond = None
                    if self.at("name", "on"):
                        self.take()
                        cond = self.expect("name")[1]
                    self.directives()
                    sels.append({"kind": "inline", "on": cond, "sel": self.selection_set()})
            else:
                first = self.expect("name")[1]
                alias, name = None, first
                if self.at("punct", ":"):
                    self.take()
                    alias, name = first, self.expect("name")[1]
                args = self.arguments() if self.at("punct", "(") else []
                self.directives()
                sub = self.selection_set() if self.at("punct", "{") else []
                sels.append({"kind": "field", "alias": alias, "name": name, "args": args, "sel": sub})
        self.take()
        if not sels:
            raise ParseError("empty selection set")
        return sels

    def arguments(self):
        self.expect("punct", "(")
        args = []
        while not self.at("punct", ")"):
            name = self.expect("name")[1]
            self.expect("punct", ":")
            args.append((name, self.value()))
        self.take()
        return args

    def value(self, const=False):
        t = self.take()
        kind, val = t
        if kind == "punct" and val == "$":
            if const:
                raise ParseError("variable in constant value")
            return ("var", self.expect("name")[1])
        if kind in ("string", "number"):
            return ("lit", val)
        if kind == "name":
            if val == "true":
                return ("lit", True)
            if val == "false":
                return ("lit", False)
            if val == "null":
                return ("lit", None)
            return ("enum", val)
        if kind == "punct" and val == "[":
            items = []
            while not self.at("punct", "]"):
                items.append(self.value(const))
            self.take()
            return ("list", items)
        if kind == "punct" and val == "{":
            pairs = []
            while not self.at("punct", "}"):
                k = self.expect("name")[1]
                self.expect("punct", ":")
                pairs.append((k, self.value(const)))
            self.take()
            return ("obj", pairs)
        raise ParseError(f"unexpected value {val!r}")


class Obj:
    """A resolved input object. Keeps every value of a repeated key."""

    def __init__(self, pairs):
        self.pairs = pairs

    def get_all(self, key):
        return [v for k, v in self.pairs if k.lower() == key.lower()]


def resolve(node, variables, var_defs):
    kind = node[0]
    if kind == "lit":
        return node[1]
    if kind == "enum":
        return node[1]
    if kind == "list":
        return [resolve(x, variables, var_defs) for x in node[1]]
    if kind == "obj":
        return Obj([(k, resolve(v, variables, var_defs)) for k, v in node[1]])
    if kind == "var":
        name = node[1]
        if isinstance(variables, dict) and name in variables:
            return from_json(variables[name])
        if name in var_defs and var_defs[name][0]:
            return resolve(var_defs[name][1], variables, var_defs)
        if name in var_defs:
            return None  # declared, not provided, no default: GraphQL null
        return Unresolved(f"${name} is not declared")
    return Unresolved("unknown value")


def from_json(value):
    if isinstance(value, dict):
        return Obj([(k, from_json(v)) for k, v in value.items()])
    if isinstance(value, list):
        return [from_json(v) for v in value]
    return value


def walk_keys(value, depth=0):
    """Yield (key, value) for every key of every input object nested in value."""
    if depth > 50:
        yield ("<too deep>", Unresolved("nesting too deep"))
        return
    if isinstance(value, Obj):
        for k, v in value.pairs:
            yield (k, v)
            yield from walk_keys(v, depth + 1)
    elif isinstance(value, list):
        for v in value:
            yield from walk_keys(v, depth + 1)


def root_fields(sels, frags, seen=None, depth=0):
    """Root fields of an operation, following fragment spreads and inline fragments."""
    if depth > 20:
        raise ParseError("fragments nested too deep")
    seen = seen or set()
    out = []
    for s in sels:
        if s["kind"] == "field":
            out.append(s)
        elif s["kind"] == "inline":
            out.extend(root_fields(s["sel"], frags, seen, depth + 1))
        else:
            name = s["name"]
            if name not in frags:
                raise ParseError(f"unknown fragment {name}")
            if name in seen:
                raise ParseError(f"fragment cycle at {name}")
            out.extend(root_fields(frags[name]["sel"], frags, seen | {name}, depth + 1))
    return out


# --------------------------------------------------------------------------- GraphQL rules

SENSITIVE_WORDS = re.compile(r"article|blog|redirect|theme|publish|metafield", re.I)
PUBLISH_KEYS = ("publishdate", "publishedat", "publishon", "publish_date", "published_at")


def is_false(v):
    return v is False


def show(query, variables):
    text = " ".join(query.split())
    if variables:
        try:
            text += " | variables: " + json.dumps(variables, sort_keys=True)
        except Exception:
            text += " | variables: <not JSON>"
    if len(text) > MAX_SHOWN:
        text = text[:MAX_SHOWN] + " ...[truncated]"
    return text


def check_field(field, args, verdict, live_ids, label):
    name = field["name"]
    lname = name.lower()
    shown = f"{label}{name}"

    # Publishing flags anywhere in the input of any mutation.
    for key, val in walk_keys(list(args.values())):
        kl = key.lower()
        if kl == "ispublished" and not is_false(val):
            verdict.add(ASK, f"{shown} sets isPublished to {val!r} (only the literal false is silent)")
        if kl in PUBLISH_KEYS:
            verdict.add(ASK, f"{shown} sets {key} (a scheduled or explicit publish date)")
        if kl == "<too deep>":
            verdict.add(ASK, f"{shown}: input nested too deep to check")

    if re.fullmatch(r"article\w*delete", lname) or re.fullmatch(r"blog\w*delete", lname):
        verdict.add(DENY, f"{shown}: deleting articles or blogs is never allowed (plan 3.3; hide instead)")
        return
    if lname == "themepublish" or re.fullmatch(r"theme\w*publish\w*", lname):
        verdict.add(DENY, f"{shown}: publishing a theme is never allowed (AGENTS.md hard rule)")
        return
    if lname == "articlecreate":
        article_inputs = args.get("article", [])
        if not article_inputs:
            verdict.add(DENY, f"{shown}: no article input, so isPublished: false is not set")
        for art in article_inputs:
            if not isinstance(art, Obj):
                verdict.add(DENY, f"{shown}: the article input can't be read ({art!r}), so isPublished: false is not proven")
                continue
            flags = art.get_all("isPublished")
            if not flags or not all(is_false(f) for f in flags):
                verdict.add(DENY, f"{shown}: every articleCreate must set isPublished: false explicitly (got {flags or 'nothing'})")
        return
    if lname == "articleupdate":
        ids = args.get("id", [])
        if not ids:
            verdict.add(ASK, f"{shown}: no article id, can't tell whether it is live")
        for i in ids:
            num = gid_number(i)
            if num is None:
                verdict.add(ASK, f"{shown}: article id {i!r} can't be read, treated as live")
            elif live_ids is None:
                verdict.add(ASK, f"{shown}: live-articles.json is missing or unreadable, so every article is treated as live")
            elif num in live_ids:
                verdict.add(ASK, f"{shown}: article {num} is live (docs/redesign/seo/live-articles.json)")
        return
    if lname.startswith("urlredirect"):
        verdict.add(ASK, f"{shown}: redirects are public changes")
        return
    if lname == "themedelete" or (lname.startswith("theme") and "delete" in lname and not lname.startswith("themefiles")):
        verdict.add(ASK, f"{shown}: deleting a theme")
        for tid in args.get("id", []):
            if theme_class(tid, load_themes()) in ("live", "protected"):
                verdict.add(DENY, f"{shown}: deleting the live or a protected theme is never allowed")
        return
    if lname.startswith("themefiles"):
        tids = args.get("themeId", [])
        if not tids:
            verdict.add(ASK, f"{shown}: no theme id, can't tell whether it is live")
        for tid in tids:
            theme_verdict(tid, verdict, f"{shown}")
        return
    if lname in ("metafieldsset", "metafieldsdelete"):
        for lst in args.get("metafields", []):
            items = lst if isinstance(lst, list) else [lst]
            for item in items:
                owners = item.get_all("ownerId") if isinstance(item, Obj) else []
                if not owners:
                    verdict.add(ASK, f"{shown}: owner can't be read, treated as a live article")
                for owner in owners:
                    check_owner(owner, shown, verdict, live_ids)
        if not args.get("metafields"):
            verdict.add(ASK, f"{shown}: metafields input can't be read")
        return
    if lname == "metafielddelete":
        verdict.add(ASK, f"{shown}: the metafield's owner can't be known from its id, treated as a live article")
        return
    if lname.startswith("publishable") and "publish" in lname and "unpublish" not in lname:
        verdict.add(ASK, f"{shown}: publishes a resource to a sales channel (public)")
        return
    if lname == "bulkoperationrunmutation":
        inner = args.get("mutation", [])
        for m in inner:
            if not isinstance(m, str):
                verdict.add(ASK, f"{shown}: the bulk mutation text can't be read")
                continue
            check_graphql(m, Unresolved("bulk variables come from a staged file"), verdict, live_ids,
                          label=f"{shown} > ")
        return


def check_owner(owner, shown, verdict, live_ids):
    if isinstance(owner, Unresolved) or not isinstance(owner, str):
        verdict.add(ASK, f"{shown}: owner {owner!r} can't be read, treated as a live article")
        return
    typ = gid_type(owner)
    if typ is None:
        verdict.add(ASK, f"{shown}: owner {owner!r} isn't a Shopify GID, treated as a live article")
        return
    if "article" not in typ.lower():   # Article and OnlineStoreArticle are the same record
        return
    num = gid_number(owner)
    if num is None or live_ids is None or num in live_ids:
        verdict.add(ASK, f"{shown}: writes a metafield on live article {owner}")


def check_graphql(query, variables, verdict, live_ids, label="", strict=True):
    try:
        ops, frags = Parser(query).document()
        for op in ops:
            fields = root_fields(op["sel"], frags)
            for f in fields:
                args = {}
                for k, v in f["args"]:
                    if isinstance(variables, Unresolved):
                        val = resolve_bulk(v)
                    else:
                        val = resolve(v, variables, op["vars"])
                    args.setdefault(k, []).append(val)
                check_field(f, args, verdict, live_ids, label)
    except ParseError as e:
        if (strict or re.search(r"\bmutation\b", query)) and SENSITIVE_WORDS.search(query):
            verdict.add(ASK, f"{label}GraphQL can't be parsed with confidence ({e}) and mentions an article, blog, redirect, theme, metafield or publishing")
    except RecursionError:
        verdict.add(ASK, f"{label}GraphQL nested too deep to check")


def resolve_bulk(node):
    """Resolve an argument whose variables are unknown (bulk mutations)."""
    kind = node[0]
    if kind == "var":
        return Unresolved(f"${node[1]} comes from the bulk file")
    if kind == "list":
        return [resolve_bulk(x) for x in node[1]]
    if kind == "obj":
        return Obj([(k, resolve_bulk(v)) for k, v in node[1]])
    return node[1]


# --------------------------------------------------------------------------- MCP tools

def short_tool(name):
    return name.rsplit("__", 1)[-1] if name.startswith("mcp__") else name


def check_mcp(tool_name, tool_input, verdict, live_ids):
    tool = short_tool(tool_name).lower().replace("-", "_")
    if tool in ("graphql_mutation", "graphql_query") or "graphql" in tool:
        query = tool_input.get("query") if isinstance(tool_input, dict) else None
        variables = tool_input.get("variables") if isinstance(tool_input, dict) else None
        if isinstance(variables, str):
            try:
                variables = json.loads(variables) if variables.strip() else {}
            except Exception:
                variables = Unresolved("variables are not valid JSON")
        if variables is None:
            variables = {}
        if not isinstance(query, str):
            verdict.add(ASK, f"{tool_name}: no query string to check")
            return
        if isinstance(variables, Unresolved):
            verdict.add(ASK, f"{tool_name}: variables can't be read")
            variables = {}
        check_graphql(query, variables, verdict, live_ids, strict=(tool != "graphql_query"))
        if verdict.decision:
            verdict.reasons.append("Operation: " + show(query, variables if isinstance(variables, dict) else None))
        return
    if tool == "theme_publish":
        verdict.add(DENY, f"{tool_name}: publishing a theme is never allowed (AGENTS.md hard rule)")
        return
    if tool == "theme_commit":
        theme_verdict((tool_input or {}).get("themeId"), verdict, f"{tool_name}: commit")
        return
    if tool == "import_mock_shop_catalog":
        if not (tool_input or {}).get("store"):
            verdict.add(DENY, f"{tool_name}: imports and publishes sample products into the real store (no fake commerce)")
        return
    if tool == "publish_digital_product":
        verdict.add(ASK, f"{tool_name}: puts a product live (public)")
        return
    # Other Shopify tools that read or only stage changes pass through.
    if re.search(r"publish|delete|remove", tool) and tool not in ("unpublish",):
        verdict.add(ASK, f"{tool_name}: unknown Shopify tool that may publish or delete")


# --------------------------------------------------------------------------- Bash
#
# Best effort. Bash can't be fully parsed (variables, script files, data files,
# aliases), so these rules err towards "ask". The real boundary is the credential
# scope and the network allowlist: see docs/redesign/seo/README.md section 7, "Limits".

SHOPIFY_WORD = re.compile(r"^(?:.*/)?(?:shopify|@shopify/cli(?:@[\w.\-]+)?)$", re.I)
THEME_SUBS = {"publish", "delete", "push", "pull", "dev", "list", "info", "init", "check", "package",
              "share", "open", "rename", "console", "language-server", "duplicate", "metafields", "profile"}
SEPARATORS = {";", "&&", "||", "|", "&", ";;", "\n"}
SHELLS = {"sh", "bash", "zsh", "dash", "ksh", "fish", "busybox"}
SHELL_C_FLAG = re.compile(r"^-[a-zA-Z]*c[a-zA-Z]*$")
# Hosts that reach the store: the Theme Access proxy (it injects the password,
# AGENTS.md), the Admin API and the admin.
ADMIN_API = re.compile(r"theme-kit-access\.shopifyapps\.com|myshopify\.com|/admin/api|admin\.shopify\.com", re.I)
NET_TOOLS = re.compile(r"(?:^|[\s;&|(`$/])(?:curl|wget|https?|httpie|xh|nc|ncat|socat|openssl|telnet|"
                       r"python[0-9.]*|node|deno|bun|ruby|perl|php|pwsh|powershell|fetch|aria2c)(?=$|[\s;&|)`])", re.I)
PIPE_TO_SHELL = re.compile(r"\|\s*(?:\w+=\S*\s+)*(?:(?:sudo|env|command|exec|nohup|time)\s+)*(?:\S*/)?"
                           r"(?:sh|bash|zsh|dash|ksh|fish|xargs|source|eval|parallel)\b", re.I)
SHELL_INPUT = re.compile(r"<<|<\(|\$'|\bsource\s|(?:^|[;&|]\s*)\.\s+\S")
FLAG_ENV = re.compile(r"\bSHOPIFY_FLAG_([A-Z_]+)\s*=\s*(\S*)")
DANGEROUS_FLAG_ENV = {"PUBLISH", "LIVE", "ALLOW_LIVE"}


def split_commands(cmd):
    lex = shlex.shlex(cmd, posix=True, punctuation_chars=";&|()<>")
    lex.whitespace_split = True
    lex.commenters = ""
    words = list(lex)
    commands, cur = [], []
    for w in words:
        if w in SEPARATORS or (set(w) <= set(";&|") and w):
            if cur:
                commands.append(cur)
            cur = []
        elif set(w) <= set("()<>"):
            continue  # subshells and redirections: transparent
        else:
            cur.append(w)
    if cur:
        commands.append(cur)
    return commands


def clean(word):
    return word.strip("$`(){}'\"")


def theme_flags(words):
    """Flags of a `shopify theme <sub>` command, with bundled (-up) and attached (-t123, -t=123) forms."""
    flags = {"live": False, "unpublished": False, "development": False, "themes": [],
             "allow_live": False, "publish": False}
    letters = {"l": "live", "a": "allow_live", "u": "unpublished", "d": "development", "p": "publish"}
    longs = {"--live": "live", "--allow-live": "allow_live", "--unpublished": "unpublished",
             "--development": "development", "--publish": "publish"}
    idx = 0
    while idx < len(words):
        w = words[idx]
        lw = w.lower()
        name = lw.split("=", 1)[0]
        if name in longs:
            val = lw.split("=", 1)[1] if "=" in lw else "true"
            flags[longs[name]] = val not in ("false", "0", "no")
        elif name == "--theme":
            if "=" in w:
                flags["themes"].append(w.split("=", 1)[1])
            elif idx + 1 < len(words):
                flags["themes"].append(words[idx + 1])
                idx += 1
            else:
                flags["themes"].append(Unresolved("--theme without a value"))
        elif w.startswith("-t") and len(w) > 2 and not w.startswith("--") and not w[2:].isalpha():
            flags["themes"].append(w[2:].lstrip("="))
        elif re.fullmatch(r"-[a-zA-Z]+", w):
            for ch in w[1:]:
                if ch in letters:
                    flags[letters[ch]] = True
            if "t" in w[1:]:
                if idx + 1 < len(words):
                    flags["themes"].append(words[idx + 1])
                    idx += 1
                else:
                    flags["themes"].append(Unresolved("-t without a value"))
        idx += 1
    return flags


def expand_colon(words):
    """oclif's colon form: `theme:publish` is `theme publish`."""
    out = []
    for w in words:
        if re.fullmatch(r"theme:[\w:-]+", clean(w), re.I):
            out.extend(clean(w).split(":"))
        else:
            out.append(w)
    return out


def check_flag_env(cmd, verdict):
    """SHOPIFY_FLAG_* assignments: the Shopify CLI reads every flag from the environment."""
    for m in FLAG_ENV.finditer(cmd):
        name, value = m.group(1), m.group(2).strip("'\";")
        if name in DANGEROUS_FLAG_ENV:
            verdict.add(DENY, f"Bash: SHOPIFY_FLAG_{name} makes the Shopify CLI publish or write to the live theme: {cmd[:300]}")
        elif name in ("THEME_ID", "THEME"):
            theme_verdict(value, verdict, f"Bash: SHOPIFY_FLAG_{name}")
        else:
            verdict.add(ASK, f"Bash: sets SHOPIFY_FLAG_{name}, which changes what the Shopify CLI does: {cmd[:300]}")


def check_cli_command(words, verdict, raw, depth=0):
    if depth > 5:
        verdict.add(ASK, "Bash: shell nesting too deep to check")
        return True
    cleaned = [clean(w) for w in words]
    # Nested shells: sh -c "...", bash -lc "...", eval "...".
    # Only the script of a shell's -c flag and the words after `eval` are shell code.
    # Other quoted words (commit messages, prompts) are data and are not re-parsed.
    for idx, w in enumerate(cleaned):
        inner_words = []
        if SHELL_C_FLAG.match(w) and idx > 0 and cleaned[idx - 1].lower().rsplit("/", 1)[-1] in SHELLS:
            inner_words = words[idx + 1:idx + 2]
        elif w.lower() == "eval":
            inner_words = [" ".join(words[idx + 1:])]
        for inner in inner_words:
            check_bash(inner, verdict, depth + 1)
    for idx, w in enumerate(cleaned):
        if not SHOPIFY_WORD.match(w):
            continue
        rest_raw = expand_colon(words[idx + 1:])
        rest = [clean(r) for r in rest_raw]
        lrest = [r.lower() for r in rest]
        if "theme" not in lrest[:6]:
            if any(r.startswith("$") or "`" in r for r in rest_raw[:3]):
                verdict.add(ASK, f"Bash: Shopify CLI command whose topic is set at runtime: {raw[:300]}")
            continue
        t = lrest.index("theme")
        after_raw, after = rest_raw[t + 1:], rest[t + 1:]
        sub_raw = next((a for a in after_raw if not a.startswith("-")), None)
        sub = clean(sub_raw).lower() if sub_raw is not None else None
        flags = theme_flags(after)
        if sub_raw is None or "$" in sub_raw or "`" in sub_raw or sub not in THEME_SUBS:
            verdict.add(ASK, f"Bash: `shopify theme` with a subcommand that isn't a literal known word ({sub_raw!r}): {raw[:300]}")
        if sub == "publish" or (sub == "push" and flags["publish"]):
            verdict.add(DENY, f"Bash: `shopify theme publish` and `theme push --publish` are never allowed (AGENTS.md hard rule): {raw[:300]}")
        elif sub == "delete":
            verdict.add(ASK, f"Bash: `shopify theme delete`: {raw[:300]}")
            for th in flags["themes"]:
                if theme_class(th, load_themes()) in ("live", "protected"):
                    verdict.add(DENY, f"Bash: deleting the live or a protected theme: {raw[:300]}")
        elif sub == "push":
            if flags["live"] or flags["allow_live"]:
                verdict.add(DENY, f"Bash: `shopify theme push` to the live theme is never allowed (AGENTS.md): {raw[:300]}")
            for th in flags["themes"]:
                theme_verdict(th, verdict, "Bash: `shopify theme push`")
            if not (flags["unpublished"] or flags["development"] or flags["themes"]):
                verdict.add(ASK, f"Bash: `shopify theme push` without --unpublished, --development or a preview theme: {raw[:300]}")
        return True
    return False


def check_bash(cmd, verdict, depth=0):
    if not isinstance(cmd, str):
        verdict.add(ASK, "Bash: command is not a string")
        return
    low = re.sub(r"[\"'\\]", "", cmd).lower()  # shop""ify and sh\opify still say shopify
    check_flag_env(cmd, verdict)
    if "shopify" not in low and "theme" not in low and not ADMIN_API.search(cmd):
        return
    if ADMIN_API.search(cmd) and NET_TOOLS.search(cmd):
        verdict.add(ASK, f"Bash: direct call to the store (Theme Access proxy, Admin API or admin) outside the Shopify CLI: {cmd[:MAX_SHOWN]}")
    if ("shopify" in low or "theme" in low) and (PIPE_TO_SHELL.search(cmd) or SHELL_INPUT.search(cmd)):
        verdict.add(ASK, f"Bash: shell code from a pipe, here-doc, sourced file or ANSI-C string that mentions Shopify or a theme can't be checked: {cmd[:300]}")
    try:
        commands = split_commands(cmd)
    except ValueError:
        if "theme" in low and re.search(r"publish|delete|push", low):
            verdict.add(ASK, f"Bash: shell quoting can't be parsed and the command mentions a Shopify theme change: {cmd[:300]}")
        return
    for words in commands:
        if check_cli_command(words, verdict, cmd, depth):
            continue
        # Indirect forms: `$S theme publish`, `${X}pify theme:publish`, `$'\x73hopify' theme publish`.
        cleaned = [clean(w).lower() for w in expand_colon(words)]
        for i in range(1, len(cleaned) - 1):
            if cleaned[i] == "theme" and cleaned[i + 1] in ("publish", "delete", "push"):
                verdict.add(ASK, f"Bash: looks like an indirect `shopify theme {cleaned[i + 1]}`: {cmd[:300]}")
        # Unquoted words only: a quoted commit message or prompt is one word with spaces.
        single = [c for c in cleaned if " " not in c]
        if "publish" in single and any("theme" in c for c in single):
            verdict.add(ASK, f"Bash: mentions a theme and publish outside quoted text: {cmd[:300]}")


# --------------------------------------------------------------------------- main

# Tools that run shell commands. Each must also be in the matcher in .claude/settings.json.
SHELL_TOOLS = {"Bash", "Monitor", "PowerShell"}


def decide(payload):
    verdict = Verdict()
    if not isinstance(payload, dict):
        verdict.add(ASK, "publish guard: hook input is not a JSON object")
        return verdict
    tool_name = payload.get("tool_name") or ""
    tool_input = payload.get("tool_input") or {}
    if tool_name in SHELL_TOOLS:
        check_bash(tool_input.get("command") if isinstance(tool_input, dict) else None, verdict)
    elif tool_name.startswith("mcp__") and "shopify" in tool_name.lower():
        check_mcp(tool_name, tool_input, verdict, load_live_ids())
    return verdict


def emit(decision, reason):
    print(json.dumps({"hookSpecificOutput": {
        "hookEventName": "PreToolUse",
        "permissionDecision": decision,
        "permissionDecisionReason": reason,
    }}))


def main():
    try:
        raw = sys.stdin.read()
        payload = json.loads(raw)
        verdict = decide(payload)
        if verdict.decision:
            head = ("Publish guard DENIED this call." if verdict.decision == DENY else
                    "Publish guard: this is a public or irreversible store change and needs the owner's click. "
                    "In a scheduled run nobody can answer, so it is refused.")
            emit(verdict.decision, head + " " + " | ".join(verdict.reasons))
    except BaseException as e:  # never fail open
        try:
            emit(ASK, f"Publish guard hit an internal error ({type(e).__name__}: {e}); asking instead of allowing.")
        except BaseException:
            sys.stderr.write("publish guard internal error\n")
            sys.exit(2)
    sys.exit(0)


if __name__ == "__main__":
    main()
