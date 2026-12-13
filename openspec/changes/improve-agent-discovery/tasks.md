# Tasks

## 1. Establish a reproducible baseline

- [x] 1.1 Record the Hugo version, theme revision and build command for local and available preview environments. Verify a clean production build in a temporary directory with `hugo --minify --printPathWarnings --printI18nWarnings --destination "$(mktemp -d)"` and document any differences from the live generator.
- [x] 1.2 Add a read-only check for generated HTML, JSON and XML. Run it on the baseline and confirm it reports the conflicting profile, placeholder accounts, missing guide and empty RSS summaries separately.
- [x] 1.3 Document the six [discovery queries and attribution prompt](design.md#6-measure-finding-the-person-separately-from-reading-the-site) in a repeatable measurement sheet. Rehearse one comparison and verify the sheet distinguishes a missing result, a wrong person, an unsupported citation and unavailable data.

## 2. Establish the public author profile

- [x] 2.1 Align the author configuration, menu and profile links with the confirmed GitHub account. Extend the output check across all generated HTML heads and author cards. Verify zero placeholder URLs or sample contact buttons remain.
- [x] 2.2 Update the homepage and `content/intro/index.md` with both names, current responsibilities, Java experience and a short English profile. Check the rendered titles, headings, descriptions and visible text with scripts disabled. Verify the economics link no longer leads to a 404.
- [x] 2.3 Link article bylines to the profile and add the `person` anchor. Verify every published technical article has a working author link independent of the navigation menu. Document where to update a role or social account and test that the profile check catches inconsistent facts.

## 3. Connect topics and supporting passages

- [x] 3.1 Give the AI, blog and logistics sections distinct headings, descriptions and introductory links. Check every current technical article is reachable from the homepage within two HTML links, including the two AI posts under `/blog/posts/`.
- [x] 3.2 Define the two [featured passages](design.md#3-make-original-work-easy-to-verify) once and render them on the profile. Test both fragment IDs and their supporting text without scripts. Confirm the warehouse qualification and all five AI pillars survive extraction.
- [x] 3.3 Document how to select a new passage. Check that a missing fragment or a reference to an unpublished page fails the publication check with the offending source identified.

## 4. Publish consistent structured data

- [x] 4.1 Implement the project-level schema override and shared person data. Parse every generated JSON-LD block. Verify the homepage publisher, profile subject and blog authors share one absolute person ID, both names, a profile URL and only confirmed public accounts.
- [x] 4.2 Map technical articles, sections, taxonomies, gallery and error pages to their intended semantics. Check one canonical per indexable page, topic-specific metadata, article URLs, dates and breadcrumbs. Include a fixture with quotes and Chinese characters. Fail on conflicting article markup or an invented modification date.

## 5. Restore discovery feeds and add the agent guide

- [x] 5.1 Preserve the theme demonstration at its current path and exclude it from listings and indexing. Test a direct 200 response with `noindex`. Verify the demo, a draft, a future post, an expired post and an excluded fixture are absent from discovery outputs.
- [x] 5.2 Share the excerpt selection rule across cards, feeds and search. Check explicit-summary, description-only and text-fallback cases. Parse RSS and JSON to verify non-empty excerpts, valid escaping, matching destinations and unchanged search fields.
- [x] 5.3 Generate `/llms.txt` alongside the existing homepage outputs and reuse the featured passages. Verify the UTF-8 text response, `describedby` link, author facts, absolute URLs, fragments and exclusions. Change a fixture's role or article description and confirm HTML and guide stay aligned.
- [x] 5.4 Check the single robots policy and sitemap together. Verify Googlebot and OAI-SearchBot can follow the declared sitemap to indexable pages, existing training preferences are unchanged and every listed location matches the corresponding HTML canonical.

## 6. Verify the complete public journey

- [x] 6.1 Build and serve a clean production preview. Run all generated-output checks and repeat the two HTML-only journeys from the homepage and a technical article. Confirm direct URLs, response types, navigation and evidence agree across HTML, feeds and the guide.
- [x] 6.2 In the preview browser, search for `阴奕辰`, `Ethan Yin` and `WMS`. Verify the expected profile or article opens. Check mobile navigation, the gallery, Mermaid and Chart.js for regressions.
- [x] 6.3 Compare the preview with the [release and rollback plan](design.md#migration-plan). Record the baseline search sample and available organic metrics, identify unavailable observations and list the exact URLs for post-release inspection. Keep third-party ranking and delayed recrawl results outside the build pass criteria.
