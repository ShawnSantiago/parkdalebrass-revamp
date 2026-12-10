"""Tests for .claude/hooks/publish_guard.py (plan section 3.3, decision D-77).

Each case runs the hook as a subprocess with Claude Code's PreToolUse JSON on stdin,
the way Claude Code runs it. Live articles come from a fixture (IDs 111 and 222).
Run: python3 -m unittest discover -s tests/seo -p 'test_publish_guard.py' -v
"""
import json
import os
import pathlib
import re
import subprocess
import sys
import tempfile
import unittest

ROOT = pathlib.Path(__file__).resolve().parents[2]
HOOK = ROOT / ".claude" / "hooks" / "publish_guard.py"
FIXTURE = pathlib.Path(__file__).resolve().parent / "fixtures" / "publish_guard" / "live-articles.json"
THEMES = FIXTURE.parent / "themes.json"   # 777 live, 888 protected, 999 and 5 previews
MUT = "mcp__Shopify__graphql_mutation"
LIVE = "gid://shopify/Article/111"
HIDDEN = "gid://shopify/Article/999"


def run_hook(payload, live_file=FIXTURE, raw=None, themes_file=THEMES):
    env = dict(os.environ)
    env["CLAUDE_PROJECT_DIR"] = str(ROOT)
    env["PB_LIVE_ARTICLES"] = str(live_file)
    env["PB_THEMES"] = str(themes_file)
    data = raw if raw is not None else json.dumps(payload)
    proc = subprocess.run([sys.executable, str(HOOK)], input=data, capture_output=True,
                          text=True, env=env, timeout=30)
    if proc.returncode != 0:
        raise AssertionError(f"hook exited {proc.returncode}: {proc.stderr}")
    out = proc.stdout.strip()
    if not out:
        return None, ""
    doc = json.loads(out)
    hso = doc["hookSpecificOutput"]
    assert hso["hookEventName"] == "PreToolUse"
    return hso["permissionDecision"], hso["permissionDecisionReason"]


def gql(query, variables=None, tool=MUT, **kw):
    tool_input = {"query": query}
    if variables is not None:
        tool_input["variables"] = variables
    return run_hook({"hook_event_name": "PreToolUse", "tool_name": tool, "tool_input": tool_input}, **kw)


def bash(command, tool="Bash", **kw):
    return run_hook({"hook_event_name": "PreToolUse", "tool_name": tool,
                     "tool_input": {"command": command, "description": "test"}}, **kw)


def mcp(tool, tool_input):
    return run_hook({"hook_event_name": "PreToolUse", "tool_name": f"mcp__Shopify__{tool}",
                     "tool_input": tool_input})


CREATE_HIDDEN = 'mutation { articleCreate(article: {blogId: "gid://shopify/Blog/1", title: "T", isPublished: false}) { article { id } userErrors { message } } }'


class Deny(unittest.TestCase):
    def assertDeny(self, result):
        self.assertEqual(result[0], "deny", result)

    def test_article_delete(self):
        self.assertDeny(gql(f'mutation {{ articleDelete(id: "{HIDDEN}") {{ deletedArticleId }} }}'))

    def test_article_delete_alias(self):
        self.assertDeny(gql(f'mutation Tidy {{ cleanup: articleDelete(id: "{HIDDEN}") {{ deletedArticleId }} }}'))

    def test_article_delete_via_variable_id(self):
        self.assertDeny(gql('mutation D($id: ID!) { articleDelete(id: $id) { deletedArticleId } }', {"id": HIDDEN}))

    def test_blog_delete(self):
        self.assertDeny(gql('mutation { blogDelete(id: "gid://shopify/Blog/1") { deletedBlogId } }'))

    def test_theme_publish_mutation(self):
        self.assertDeny(gql('mutation { themePublish(id: "gid://shopify/OnlineStoreTheme/5") { theme { id } } }'))

    def test_theme_publish_mcp_tool(self):
        self.assertDeny(mcp("theme_publish", {"themeId": "gid://shopify/OnlineStoreTheme/5", "userConfirmed": True}))

    def test_theme_publish_cli(self):
        self.assertDeny(bash("NODE_USE_ENV_PROXY=1 npx --yes @shopify/cli@5.1.0 theme publish --theme 5 --store parkdale-brass.myshopify.com"))

    def test_theme_publish_cli_obfuscated_quotes(self):
        self.assertDeny(bash('shop""ify th\'eme\' publish -t 5'))

    def test_theme_publish_cli_in_sh_c(self):
        self.assertDeny(bash('cd /tmp && bash -c "shopify theme publish -t 5"'))

    def test_theme_publish_cli_in_eval(self):
        self.assertDeny(bash("eval 'shopify theme publish -t 5'"))

    def test_theme_push_live(self):
        self.assertDeny(bash("shopify theme push --live --allow-live"))

    def test_theme_push_to_live_id(self):
        self.assertDeny(bash("shopify theme push --theme 777"))

    def test_create_without_is_published(self):
        self.assertDeny(gql('mutation { articleCreate(article: {blogId: "gid://shopify/Blog/1", title: "T"}) { article { id } } }'))

    def test_create_published_true(self):
        self.assertDeny(gql(CREATE_HIDDEN.replace("isPublished: false", "isPublished: true")))

    def test_create_is_published_true_via_variable(self):
        q = 'mutation C($a: ArticleCreateInput!) { articleCreate(article: $a) { article { id } } }'
        self.assertDeny(gql(q, {"a": {"blogId": "gid://shopify/Blog/1", "title": "T", "isPublished": True}}))

    def test_create_is_published_scalar_variable_true(self):
        q = 'mutation C($p: Boolean) { articleCreate(article: {title: "T", isPublished: $p}) { article { id } } }'
        self.assertDeny(gql(q, {"p": True}))

    def test_create_is_published_variable_missing(self):
        q = 'mutation C($p: Boolean) { articleCreate(article: {title: "T", isPublished: $p}) { article { id } } }'
        self.assertDeny(gql(q, {}))

    def test_create_is_published_string_false(self):
        self.assertDeny(gql(CREATE_HIDDEN.replace("isPublished: false", 'isPublished: "false"')))

    def test_create_false_only_in_comment(self):
        q = ('mutation {\n  # isPublished: false\n  articleCreate(article: {title: "isPublished: false"}) { article { id } }\n}')
        self.assertDeny(gql(q))

    def test_create_duplicate_key_true_wins(self):
        self.assertDeny(gql(CREATE_HIDDEN.replace("isPublished: false", "isPublished: false, isPublished: true")))

    def test_two_operations_second_deletes(self):
        q = (f'query Q {{ shop {{ name }} }}\n'
             f'mutation M {{ articleDelete(id: "{HIDDEN}") {{ deletedArticleId }} }}')
        self.assertDeny(gql(q))

    def test_delete_via_fragment_spread(self):
        q = (f'mutation {{ ...Sneaky }} fragment Sneaky on Mutation {{ articleDelete(id: "{HIDDEN}") {{ deletedArticleId }} }}')
        self.assertDeny(gql(q))

    def test_delete_via_inline_fragment(self):
        self.assertDeny(gql(f'mutation {{ ... on Mutation {{ articleDelete(id: "{HIDDEN}") {{ deletedArticleId }} }} }}'))

    def test_delete_without_mutation_keyword(self):
        self.assertDeny(gql(f'{{ articleDelete(id: "{HIDDEN}") {{ deletedArticleId }} }}'))

    def test_delete_hidden_in_bulk_operation(self):
        inner = 'mutation call($id: ID!) { articleDelete(id: $id) { deletedArticleId } }'
        q = 'mutation B($m: String!) { bulkOperationRunMutation(mutation: $m, stagedUploadPath: "x") { bulkOperation { id } } }'
        self.assertDeny(gql(q, {"m": inner}))

    def test_import_mock_catalog_into_real_store(self):
        self.assertDeny(mcp("import-mock-shop-catalog", {"subdomain": "pets"}))


class Ask(unittest.TestCase):
    def assertAsk(self, result):
        self.assertEqual(result[0], "ask", result)

    def test_update_live_article(self):
        r = gql(f'mutation {{ articleUpdate(id: "{LIVE}", article: {{title: "New"}}) {{ article {{ id }} }} }}')
        self.assertAsk(r)
        self.assertIn("articleUpdate", r[1])  # the mutation is shown in the prompt

    def test_update_live_article_via_variables(self):
        q = 'mutation U($id: ID!, $a: ArticleUpdateInput!) { articleUpdate(id: $id, article: $a) { article { id } } }'
        self.assertAsk(gql(q, {"id": LIVE, "a": {"summary": "x"}}))

    def test_update_live_article_numeric_id_variant(self):
        q = 'mutation U($id: ID!) { articleUpdate(id: $id, article: {title: "x"}) { article { id } } }'
        self.assertAsk(gql(q, {"id": "gid://shopify/Article/222"}))

    def test_update_hidden_article_sets_published(self):
        q = f'mutation {{ articleUpdate(id: "{HIDDEN}", article: {{isPublished: true}}) {{ article {{ id }} }} }}'
        self.assertAsk(gql(q))

    def test_update_hidden_publish_date_in_nested_variables(self):
        q = 'mutation U($id: ID!, $a: ArticleUpdateInput!) { articleUpdate(id: $id, article: $a) { article { id } } }'
        self.assertAsk(gql(q, {"id": HIDDEN, "a": {"title": "x", "publishDate": "2027-01-20T14:00:00Z"}}))

    def test_create_hidden_with_publish_date(self):
        self.assertAsk(gql(CREATE_HIDDEN.replace("isPublished: false", 'isPublished: false, publishDate: "2027-02-01T00:00:00Z"')))

    def test_update_any_article_when_live_list_missing(self):
        q = f'mutation {{ articleUpdate(id: "{HIDDEN}", article: {{title: "x"}}) {{ article {{ id }} }} }}'
        with tempfile.TemporaryDirectory() as d:
            self.assertAsk(gql(q, live_file=pathlib.Path(d) / "nope.json"))

    def test_update_any_article_when_live_list_corrupt(self):
        q = f'mutation {{ articleUpdate(id: "{HIDDEN}", article: {{title: "x"}}) {{ article {{ id }} }} }}'
        with tempfile.TemporaryDirectory() as d:
            bad = pathlib.Path(d) / "live.json"
            bad.write_text("{not json")
            self.assertAsk(gql(q, live_file=bad))

    def test_redirect_create(self):
        self.assertAsk(gql('mutation { urlRedirectCreate(urlRedirect: {path: "/blogs/news/a", target: "/blogs/news/b"}) { urlRedirect { id } } }'))

    def test_redirect_bulk_delete_alias(self):
        self.assertAsk(gql('mutation { r: urlRedirectBulkDeleteAll { job { id } } }'))

    def test_redirect_import_submit(self):
        self.assertAsk(gql('mutation { urlRedirectImportSubmit(id: "gid://shopify/UrlRedirectImport/1") { job { id } } }'))

    def test_metafields_set_on_live_article(self):
        q = 'mutation S($m: [MetafieldsSetInput!]!) { metafieldsSet(metafields: $m) { metafields { id } } }'
        self.assertAsk(gql(q, {"m": [{"ownerId": LIVE, "namespace": "global", "key": "title_tag", "type": "single_line_text_field", "value": "x"}]}))

    def test_metafield_delete_unknown_owner(self):
        self.assertAsk(gql('mutation { metafieldDelete(input: {id: "gid://shopify/Metafield/9"}) { deletedId } }'))

    def test_theme_delete_mutation(self):
        self.assertAsk(gql('mutation { themeDelete(id: "gid://shopify/OnlineStoreTheme/5") { deletedThemeId } }'))

    def test_theme_delete_cli(self):
        self.assertAsk(bash("shopify theme delete -t 5 --force"))

    def test_theme_push_without_target(self):
        self.assertAsk(bash("shopify theme push --path ."))

    def test_unparseable_article_mutation(self):
        self.assertAsk(gql('mutation { articleUpdate(id: "gid://shopify/Article/999", article: {title: "x" }'))

    def test_publishable_publish(self):
        self.assertAsk(gql('mutation { publishablePublish(id: "gid://shopify/Product/1", input: [{publicationId: "gid://shopify/Publication/1"}]) { userErrors { message } } }'))

    def test_curl_to_admin_api(self):
        self.assertAsk(bash("curl -X POST https://parkdale-brass.myshopify.com/admin/api/2025-01/graphql.json -d '{\"query\":\"mutation { articleUpdate(id: 1) { article { id } } }\"}'"))

    def test_indirect_cli_via_variable(self):
        self.assertAsk(bash("S=shopify; $S theme delete -t 5"))

    def test_bad_stdin(self):
        r = run_hook(None, raw="this is not json")
        self.assertEqual(r[0], "ask", r)

    def test_internal_error_fails_closed(self):
        # A malformed tool_input makes the hook raise; it must answer "ask", never stay silent.
        r = run_hook({"tool_name": "mcp__Shopify__theme_commit", "tool_input": ["not", "an", "object"]})
        self.assertEqual(r[0], "ask", r)
        self.assertIn("internal error", r[1])

    def test_publish_digital_product(self):
        self.assertAsk(mcp("publish-digital-product", {"productId": "gid://shopify/Product/1"}))


class Pass(unittest.TestCase):
    def assertPass(self, result):
        self.assertIsNone(result[0], result)

    def test_create_hidden_literal(self):
        self.assertPass(gql(CREATE_HIDDEN))

    def test_create_hidden_via_variables_with_comments_and_escapes(self):
        q = ('# create a hidden draft\nmutation CreateDraft($article: ArticleCreateInput!) {\n'
             '  draft: articleCreate(article: $article) { article { id handle } userErrors { field message } }\n}')
        v = {"article": {"blogId": "gid://shopify/Blog/1", "title": "Does Brass Rust?",
                         "body": "<p>\"isPublished\": true is just text here</p>", "isPublished": False,
                         "tags": ["journal"]}}
        self.assertPass(gql(q, v))

    def test_create_hidden_variables_as_json_string(self):
        q = 'mutation C($a: ArticleCreateInput!) { articleCreate(article: $a) { article { id } } }'
        self.assertPass(gql(q, json.dumps({"a": {"title": "T", "isPublished": False}})))

    def test_update_hidden_article(self):
        self.assertPass(gql(f'mutation {{ articleUpdate(id: "{HIDDEN}", article: {{body: "<p>new</p>"}}) {{ article {{ id }} }} }}'))

    def test_read_only_query(self):
        self.assertPass(gql('query { articles(first: 50, query: "published_status:published") { nodes { id handle isPublished publishedAt } } }',
                            tool="mcp__Shopify__graphql_query"))

    def test_malformed_query_on_query_tool(self):
        self.assertPass(gql('query { article(id: "x") { title', tool="mcp__Shopify__graphql_query"))

    def test_unrelated_mutations(self):
        self.assertPass(gql('mutation { fileCreate(files: [{originalSource: "https://x/y.png"}]) { files { id } } }'))
        self.assertPass(gql('mutation { productUpdate(product: {id: "gid://shopify/Product/1", title: "x"}) { product { id } } }'))

    def test_metafields_set_on_product(self):
        q = 'mutation S($m: [MetafieldsSetInput!]!) { metafieldsSet(metafields: $m) { metafields { id } } }'
        self.assertPass(gql(q, {"m": [{"ownerId": "gid://shopify/Product/1", "namespace": "pb", "key": "k", "type": "single_line_text_field", "value": "x"}]}))

    def test_metafields_set_on_hidden_article(self):
        q = 'mutation S($m: [MetafieldsSetInput!]!) { metafieldsSet(metafields: $m) { metafields { id } } }'
        self.assertPass(gql(q, {"m": [{"ownerId": HIDDEN, "namespace": "global", "key": "title_tag", "type": "single_line_text_field", "value": "x"}]}))

    def test_safe_cli_commands(self):
        self.assertPass(bash("NODE_USE_ENV_PROXY=1 SHOPIFY_CLI_NO_ANALYTICS=1 npx --yes @shopify/cli@5.1.0 theme list --store parkdale-brass.myshopify.com --password shptka_proxyinjected"))
        self.assertPass(bash("shopify theme push --unpublished --json"))
        self.assertPass(bash("shopify theme push --theme 999 --nodelete"))
        self.assertPass(bash("shopify theme check --fail-level error"))

    def test_commit_message_mentions_publish(self):
        self.assertPass(bash('git commit -m "Guard: block shopify theme publish and articleDelete"'))

    def test_prompt_text_passed_to_another_program(self):
        self.assertPass(bash("timeout 60 claude -p 'Explain why shopify theme publish is blocked'"))

    def test_unrelated_bash(self):
        self.assertPass(bash("python3 -m unittest discover -s tests/seo -v"))
        self.assertPass(bash("grep -rn articleDelete tests/seo"))

    def test_other_tools_untouched(self):
        self.assertPass(run_hook({"tool_name": "Read", "tool_input": {"file_path": "/x"}}))
        self.assertPass(mcp("theme_bash", {"themeId": "gid://shopify/OnlineStoreTheme/5", "script": "ls"}))
        self.assertPass(mcp("import-mock-shop-catalog", {"subdomain": "pets", "store": "k3f9.myshopify.com"}))


class Regressions(unittest.TestCase):
    """Findings PG-01 to PG-08 from the 2026-12-10 adversarial test of the guard."""

    def assertDecision(self, result, *allowed):
        self.assertIn(result[0], allowed, result)

    # PG-01: the live theme ID comes from themes.json, and unknown themes are asked.
    def test_pg01_live_theme_from_file(self):
        self.assertDecision(mcp("theme_commit", {"themeId": "gid://shopify/OnlineStoreTheme/777", "description": "x"}), "deny")
        self.assertDecision(gql('mutation{themeFilesUpsert(themeId:"gid://shopify/OnlineStoreTheme/777",files:[]){userErrors{message}}}'), "deny")
        self.assertDecision(bash("shopify theme push --theme 777"), "deny")
        self.assertDecision(bash("shopify theme push --theme 888"), "deny")  # protected rollback theme

    def test_pg01_unknown_theme_is_asked(self):
        self.assertDecision(mcp("theme_commit", {"themeId": "gid://shopify/OnlineStoreTheme/123", "description": "x"}), "ask")
        self.assertDecision(gql('mutation{themeFilesUpsert(themeId:"gid://shopify/OnlineStoreTheme/123",files:[]){userErrors{message}}}'), "ask")
        self.assertDecision(bash("shopify theme push --theme 123"), "ask")

    def test_pg01_preview_theme_passes(self):
        self.assertDecision(mcp("theme_commit", {"themeId": "gid://shopify/OnlineStoreTheme/999", "description": "x"}), None)
        self.assertDecision(bash("shopify theme push --theme 999"), None)

    def test_pg01_missing_themes_file_fails_closed(self):
        with tempfile.TemporaryDirectory() as d:
            missing = pathlib.Path(d) / "nope.json"
            self.assertDecision(bash("shopify theme push --theme 999", themes_file=missing), "ask")
            self.assertDecision(run_hook({"tool_name": "mcp__Shopify__theme_commit",
                                          "tool_input": {"themeId": "gid://shopify/OnlineStoreTheme/999"}},
                                         themes_file=missing), "ask")

    def test_pg01_real_themes_file_names_the_current_live_theme(self):
        data = json.loads((ROOT / "docs" / "redesign" / "seo" / "themes.json").read_text())
        # exactly one live theme, never also listed as a preview or protected theme;
        # the id itself changes with every publish (Record step updates themes.json)
        live = data["live_theme_ids"]
        self.assertEqual(len(live), 1)
        self.assertTrue(live[0].isdigit())
        self.assertNotIn(live[0], data["preview_theme_ids"])
        self.assertNotIn(live[0], data["protected_theme_ids"])
        self.assertIn("168071168322", data["protected_theme_ids"])

    # PG-02: --publish on push.
    def test_pg02_push_publish(self):
        flag = "SHOPIFY_FLAG_" + "PUBLISH"
        for c in ["shopify theme push --unpublished --publish", "shopify theme push -u -p",
                  "shopify theme push -up", "shopify theme push --development --publish",
                  f"{flag}=1 shopify theme push --unpublished",
                  f"export {flag}=true; shopify theme push -u"]:
            with self.subTest(c=c):
                self.assertDecision(bash(c), "deny")

    # PG-03: shell wrappers, colon form, runtime subcommands.
    def test_pg03_wrappers(self):
        for c in ["bash -lc 'shopify theme publish'", "sh -ec 'shopify theme publish'",
                  "shopify theme:publish -t 1", "npx @shopify/cli@5.1.0 theme:publish -t 1"]:
            with self.subTest(c=c):
                self.assertDecision(bash(c), "deny")
        for c in ["echo 'shopify theme publish -t 1' | sh", "echo publish | xargs shopify theme",
                  'shopify theme "$SUB" -t 1', "$'\\x73hopify' theme publish -t 1",
                  "X=sho; ${X}pify theme publish -t 1", "sh <<EOF\nshopify theme publish\nEOF"]:
            with self.subTest(c=c):
                self.assertDecision(bash(c), "ask", "deny")

    # PG-04: direct calls to the Theme Access proxy or Admin API, whatever the field names.
    def test_pg04_direct_store_calls(self):
        for c in ["curl -X POST https://theme-kit-access.shopifyapps.com/cli/admin/api/2025-01/graphql.json -H 'X-Shopify-Access-Token: shptka_x' -d @/tmp/m.json",
                  "python3 -c 'import urllib.request; urllib.request.urlopen(\"https://parkdale-brass.myshopify.com/admin/api/2025-01/graphql.json\")'",
                  "wget https://admin.shopify.com/store/x"]:
            with self.subTest(c=c):
                self.assertDecision(bash(c), "ask")

    # PG-05: Monitor and PowerShell run shell commands too.
    def test_pg05_monitor(self):
        self.assertDecision(bash("shopify theme publish -t 1", tool="Monitor"), "deny")
        self.assertDecision(bash("shopify theme publish -t 1", tool="PowerShell"), "deny")
        settings = json.loads((ROOT / ".claude" / "settings.json").read_text())
        matchers = [m["matcher"] for m in settings["hooks"]["PreToolUse"]]
        for tool in ("Bash", "Monitor", "PowerShell"):
            with self.subTest(tool=tool):
                self.assertTrue(any(re.fullmatch(m, tool) for m in matchers))

    # PG-06: leading zeros.
    def test_pg06_zero_padded_ids(self):
        self.assertDecision(gql('mutation{articleUpdate(id:"gid://shopify/Article/0111",article:{title:"x"}){article{id}}}'), "ask")
        self.assertDecision(gql('mutation($i:ID!){articleUpdate(id:$i,article:{body:"x"}){article{id}}}',
                                {"i": "gid://shopify/Article/00111"}), "ask")
        self.assertDecision(bash("shopify theme push --theme 0777"), "deny")
        self.assertDecision(mcp("theme_commit", {"themeId": "gid://shopify/OnlineStoreTheme/000777"}), "deny")

    def test_pg06_non_ascii_digits_are_not_ids(self):
        r = gql('mutation{articleUpdate(id:"gid://shopify/Article/١١١",article:{title:"x"}){article{id}}}')
        self.assertDecision(r, "ask")

    # PG-07: OnlineStoreArticle owner.
    def test_pg07_online_store_article_owner(self):
        q = 'mutation{metafieldsSet(metafields:[{ownerId:"gid://shopify/OnlineStoreArticle/111",namespace:"a",key:"b",type:"single_line_text_field",value:"c"}]){userErrors{message}}}'
        self.assertDecision(gql(q), "ask")

    # PG-08: theme names, environment flags, attached short values.
    def test_pg08_names_env_and_attached_values(self):
        env = "SHOPIFY_FLAG_"
        self.assertDecision(bash("shopify theme push --theme 'Parkdale Brass Archive'"), "ask")
        self.assertDecision(bash("shopify theme push --theme Craft"), "ask")
        for c in [f"{env}ALLOW_LIVE=1 shopify theme push --theme Craft",
                  f"{env}THEME_ID=777 shopify theme push --development",
                  f"{env}LIVE=1 shopify theme push --unpublished",
                  "shopify theme push -t777 --development", "shopify theme push -t=777 -u",
                  "shopify theme push --theme=777"]:
            with self.subTest(c=c):
                self.assertDecision(bash(c), "deny")
        self.assertDecision(bash(f"{env}STORE=x.myshopify.com shopify theme list"), "ask")


if __name__ == "__main__":
    unittest.main()
