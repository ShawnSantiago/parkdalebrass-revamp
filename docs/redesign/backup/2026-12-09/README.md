# Backup before the launch clean-up, 2026-12-09

Taken on 2026-12-09 from 16:36 to 16:38 UTC, before any change of the clean-up ran. Source: Shopify Admin GraphQL through the Shopify connector (queries only). Record of the clean-up: [`../../changes/launch-cleanup-2026-12-09.md`](../../changes/launch-cleanup-2026-12-09.md).

| File | What | Count |
| --- | --- | --- |
| `redirects-before.csv`, `redirects-before.json` | Every redirect before the deletions: ID, path, target | 21 (4 Brockton, 16 to `/`, `/blogs/news/blog-post`) |
| `articles-to-hide-state.json` | The 78 articles to hide: ID, handle, title, `isPublished`, `publishedAt`, tags, `templateSuffix`, `updatedAt`; and the 30 `journal` articles that stay published | 78 and 30 |
| `collections-publications-before.json` | The 14 legacy collections with each publication ID and publish date; the 4 jewelry collections for reference | 14 collections, 56 publication rows |
| `pages-seo-hidden-before.json` | The four content pages with the `seo.hidden` metafield ID, type and value | 4 |
| `E-09-coming-soon.csv` | Written **after** the change: the 23 redirects created, with their new IDs | 23 |

How the fresh read was compared with [`../launch-2026-11-30/`](../launch-2026-11-30/):

- **Redirects:** all 21 read again; every ID, path and target equals `redirects.csv` there.
- **Articles:** a query for articles updated after 2026-11-30 15:00 UTC returned none, and the newest `updatedAt` on any article was 2026-11-28 02:22:48 UTC. 108 were published. So the state saved on 2026-11-30 was still the state, and the state file here is written from it.
- **Article bodies:** all 78 are in [`../launch-2026-11-30/articles-to-hide/`](../launch-2026-11-30/articles-to-hide/) (one `.html` each, plus `index.json`). None was missing, so none was saved again. Three of those files are redacted (see that folder's README): never restore a body from them. Hiding doesn't change a body.
- **Collections:** all 18 read again; the 14 legacy ones were on the same 4 publications with the same publish dates.
- **Pages:** the four `seo.hidden` metafields had the same IDs and value (`1`, `number_integer`).

No customer, order or staff data was read.
