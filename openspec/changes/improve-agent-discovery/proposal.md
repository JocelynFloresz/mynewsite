# Proposal

## Why

Someone searching for 阴奕辰 (Ethan Yin) should be able to identify the warehouse automation CTO, find his blog and cite his work without knowing the domain. On 13 December 2026, all 12 URLs in the [sitemap](https://ethanyin.cn/sitemap.xml) returned HTTP 200, yet none of six name-based searches surfaced the site in the first ten results of a single web search tool, and every page claimed four placeholder profiles.

## What Changes

- Make [the existing author page](https://ethanyin.cn/intro/) the reference for both names, current responsibilities, technical background, verified GitHub account and selected writing. Show the same identity on the homepage and link each byline to it.
- Connect the site, author, topic pages and articles through accurate structured data and ordinary HTML links. Give readers searching for warehouse automation or AI engineering a route from a specific claim to the source passage and its author.
- Publish a short, generated `/llms.txt` with the author, topics and source links. Restore meaningful RSS and search summaries. Keep the theme demonstration accessible by URL while excluding it from discovery feeds and search results under site control.
- Test two journeys independently. First, can search engines and web-enabled agents find the right person without a supplied URL? Second, can a visitor who lands on any article verify the author and cite the evidence?
- Treat **100× greater discoverability** as a long-term ambition. Track name-query visibility, correctly attributed citations and organic clicks separately. A ranking increase has no guaranteed magnitude or deadline.

## Capabilities

### New Capabilities

- `agent-discovery` covers how people, crawlers and agents discover the blog, resolve the author's identity and trace claims to canonical sources.

### Modified Capabilities

## Impact

The change affects Hugo site configuration, author and section content, project-level Blowfish template overrides and generated-output checks. It preserves existing public HTML URLs, Chinese content, the `/index.json` search interface and the theme submodule. No new service is required.

The [design](design.md) records the baseline and release checks. Search Console data, crawler logs and links from owner-controlled profiles can help assess public discovery after release. Publishing, changing external profiles and expanding the author's public personal details require separate decisions.
