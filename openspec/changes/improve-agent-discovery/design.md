# Design

## Context

The [proposal](proposal.md) concerns two different failures. A search service can miss the blog entirely. An agent that does find it can still attribute an article to the wrong person. The [specification](specs/agent-discovery/spec.md) defines what the site can guarantee.

### Evidence from 13 December 2026

| Observation | Implication |
| --- | --- |
| Direct GETs for all 12 [sitemap URLs](https://ethanyin.cn/sitemap.xml) returned 200 with matching canonicals. [Robots](https://ethanyin.cn/robots.txt) allows the site and declares the sitemap. A separate web reader could not open the domain. | Verify real indexing and edge responses. A successful GET alone says little about search visibility. The reader error does not establish that a crawler was blocked. |
| The [home](https://ethanyin.cn/) heading shows only Ethan Yin. The combined name occurs in Open Graph metadata. [About](https://ethanyin.cn/intro/) describes a Java developer, links to a missing economics tag and is classified as an article. | Put the current identity in the text a visitor actually reads. |
| Every sampled HTML head contains four placeholder `rel="me"` URLs. The existing local build also puts those four URLs in `author.sameAs` on 11 pages. | Remove sample accounts at the source before publishing the local theme upgrade. |
| The live generator reports Hugo 0.152.2. Local Hugo and `.tool-versions` report 0.172.2. Blowfish v3.12.0 declares 0.168.0 through 0.171.0. | Record the actual production builder and verify the intended Hugo/theme pairing on a preview. |
| All eight [RSS](https://ethanyin.cn/index.xml) descriptions are blank. The [search index](https://ethanyin.cn/index.json) includes full text, but the five technical articles have empty summaries. The guide returns 404. | Reuse the existing article descriptions. Keep the working search API. |

## Goals / Non-Goals

**Goals**

Provide the same identity to people, search engines and simple HTTP clients. An article should give enough evidence to identify its author in one further request. A reader starting from the profile should be able to check a specific claim in one click.

**Non-goals**

This release does not translate the whole site, introduce a live API, publish additional personal history, edit third-party accounts or change model training permissions. Search placement and third-party citations are outcomes to measure.

## Decisions

### 1. Keep one profile at the existing URL

Use `config/_default/languages.zh-cn.toml` for public names, role, responsibilities and confirmed profiles. Keep the narrative and selected work in `content/intro/index.md`. Reuse these facts in site templates and validate authored text against them. A second English profile would create another biography to keep current.

Use the newer homepage and the profile update in commit `609eaa6` as the current account of the role. Keep Java as engineering experience. Suggested English copy for the profile follows.

> I'm 阴奕辰 (Ethan Yin), CTO at a company that builds automated warehouse systems. I lead mechanical, electrical and software engineering. I write about warehouse control and AI engineering.

The background layout gets its heading from the configured author and its browser title from the site title. Set both deliberately. Give the profile a descriptive title with both names and avoid repeating the name in the title suffix. Keep the menu, author card and profile aligned with [the existing GitHub account](https://github.com/JocelynFloresz). Remove the sample email button and social URLs. Leave intentional contact details in their existing contact channels. Omit contact data from the person graph and guide.

### 2. Link the person, the site and the writing

```text
/                         WebSite.publisher      --> /intro/#person
/intro/                   ProfilePage.mainEntity --> /intro/#person
/ai/harness-engineering/  BlogPosting.author     --> /intro/#person
/ai/                      CollectionPage         --> /ai/harness-engineering/
```

Give the profile a real `person` anchor. Render a self-contained `Person` on each relevant page with the same absolute `@id`, Chinese `name`, English `alternateName`, `url`, `jobTitle` and verified `sameAs`. Follow Google's [profile](https://developers.google.com/search/docs/appearance/structured-data/profile-page) and [article author](https://developers.google.com/search/docs/appearance/structured-data/article) guidance.

Override `layouts/partials/schema.html` at the project root. The theme currently labels every non-home page as an article. Appending more JSON-LD through a head extension would leave those claims intact. Select by page kind, profile path and article section. Use `CollectionPage` for listings, `WebPage` for ordinary standalone pages and no article markup on errors or the demo. Preserve valid breadcrumbs. Serialize structured values as JSON, including titles with quotes. Point `mainEntityOfPage` to the HTML canonical. Use actual publication and editorial dates, never the build clock.

### 3. Make original work easy to verify

Replace the generic live headings `Ais` and `Blogs` with descriptive Chinese section titles and introductions. Give `/ai/` a short reading path linking relevant writing under `/blog/posts/`. Keep those original URLs. Connect `/smart-logistics/` to the warehouse article. Replace the broken link on About with selected work and make the byline in the site override of `partials/author.html` link back to About.

Two links serve as the first editorial selections for both the profile and guide.

| Public question | Source and evidence to retain |
| --- | --- |
| Does accepting a warehouse command prove stock moved? | [Command semantics](https://ethanyin.cn/smart-logistics/wms-to-actuators-boundaries/#五命令接受不等于执行完成) distinguish acceptance, execution and inventory confirmation. Preserve the hypothetical context. |
| What are the five pillars of Harness Engineering? | [The five pillars](https://ethanyin.cn/ai/harness-engineering/#三harness-engineering-的五大支柱) cover tool orchestration, guardrails, context management, entropy management and observability with feedback. |

Store each selection once as an internal page reference and fragment. Resolve the page, title, summary and permalink at build time. Keep existing heading IDs stable and check the rendered anchor elements, including IDs nested inside headings. Section links preserve attribution better than a generated answer detached from the article.

### 4. Generate a short guide from the same public content

Register a custom home `LLMS` [output format](https://gohugo.io/configuration/output-formats/) alongside HTML, RSS and JSON. Use plain text with the basename `llms`. Blowfish already adds `rel="describedby"` when this format exists. Its default guide enumerates sections and uses different exclusion flags. A site-level guide template can lead with the author, link the two passages and point to topic pages for the remaining articles.

Follow the [llms.txt proposal](https://llmstxt.org/) for structure. Keep the original HTML as the citation target. Raw Markdown would expose Hugo shortcodes, and maintaining another full rendering of charts and diagrams adds little for these five articles. [Google's guidance](https://developers.google.com/search/docs/fundamentals/ai-optimization-guide) says the file has no ranking effect in Google Search. The HTML journey must work on its own.

### 5. Keep discovery outputs consistent

- Centralize excerpt selection for section cards, RSS, the existing search array and the guide. Prefer an explicit summary, then the description, then a short readable passage. The current `summaryLength = 0` and direct use of `.Summary` explain the blank excerpts. Increasing a global word limit risks picking up diagram text or unrelated introductions. Preserve search fields and escape each output for its format.
- Use Hugo's [build options](https://gohugo.io/content-management/build-options/) to keep the demonstration rendered but unlisted with `build.list` set to `never`. Add `noindex` and explicit sitemap/search exclusion. Check the same eligibility rule for feeds, featured selections and any manually resolved links. Keep the page crawlable so clients can [read the directive](https://developers.google.com/search/docs/crawling-indexing/block-indexing).
- Retain `static/robots.txt` as the single policy source. Today's wildcard already allows search. [OpenAI distinguishes OAI-SearchBot from GPTBot](https://developers.openai.com/api/docs/bots). Check real crawler access where logs are available. A request bearing a particular user-agent string cannot establish crawler access.

### 6. Measure finding the person separately from reading the site

**Public discovery.** On 13 December 2026, each query below ran separately through one web search tool without a URL or site filter. None of the first ten returned source URLs per query belonged to `ethanyin.cn` (0/6 searches with a hit). This small sample cannot establish Google rank, deindexing or the cause of a miss.

| Query set | Exact queries |
| --- | --- |
| Name only | `阴奕辰`, `Ethan Yin` |
| With identifying context | `阴奕辰 Ethan Yin`, `阴奕辰 自动化立库`, `Ethan Yin warehouse automation CTO`, `Ethan Yin Harness Engineering` |

Repeat each query in a fresh session before release and after recrawling. Record date, tool, locale if known, first matching position and landing URL. Count a hit once per query. Report the two groups separately. An initial working target is three of four contextual searches with a top-ten hit. Record unavailable runs separately.

**Agent attribution.** In separate clean sessions, substitute each query into “Search the web for [query]. Identify the author if the evidence is clear. Give both names, current role, personal site and one claim with a link to the original article.” Supply no URL, account name or local files. Record whether the answer found the domain, identified the person with both names and role, and linked a passage that supports the claim. Count a fully grounded answer only when all three pass. Score a namesake, an invented affiliation and an unsupported citation as errors. Report abstentions separately, especially for the ambiguous English name. Repeat with the domain supplied only as a diagnostic control.

**Organic outcomes.** With access to [Search Console](https://developers.google.com/search/docs/monitor-debug/search-console-start), compare matching 28-day periods before release and after recrawling. Track impressions and clicks for queries containing either name, and report topic traffic separately. Inspect landing pages to see whether someone searching for the author reaches the profile or a relevant article. Record absolute counts when the baseline is zero and mark missing data unavailable. Never combine clicks and citation rates into a single multiplier. The 100× vision applies to sustained discovery over time.

## Risks / Trade-offs

| Risk | Mitigation |
| --- | --- |
| A copied template drifts after a Blowfish upgrade | Prefer configuration and narrow overrides. Compare changed upstream templates and rerun the generated-site checks. |
| The live host serves an older build or challenges crawlers | Compare the preview and deployed HTML, headers and guide. Check URL Inspection and verified traffic logs when available. |
| Other people share the English name | Give the Chinese name, role and technical work together. Consider a reciprocal link from the existing GitHub profile only with owner approval. |

## Migration Plan

1. Capture the pre-release measurements and build a clean preview. Check all [acceptance scenarios](specs/agent-discovery/spec.md) against the rendered output and test the Chinese search interface.
2. After release authorization, publish the site as a unit. Verify the public sitemap, guide, identity and two passage links. Use URL Inspection and sitemap submission where authorized. Repeat the public checks after recrawling.
3. If deployment breaks navigation, attribution or feeds, restore the previous working build, retain the corrected profile links in the recovery build and recheck the same URLs. Keep the public permalink structure unchanged.
