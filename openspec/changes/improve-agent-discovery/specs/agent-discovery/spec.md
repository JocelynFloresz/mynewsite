# Spec Delta

## Purpose

Help a reader or web agent distinguish 阴奕辰 (Ethan Yin) from namesakes, find his public work through search and cite the original evidence on ethanyin.cn.

## ADDED Requirements

### Requirement: Public author identity

The homepage and `/intro/` SHALL identify the same person in visible HTML using both public names and the same current role. The profile SHALL distinguish current responsibilities from technical experience and provide a concise English introduction alongside the primary Chinese text.

#### Scenario: A visitor arrives by either name

- **WHEN** a visitor opens `/` or `/intro/` with JavaScript disabled
- **THEN** the page title and primary heading identify 阴奕辰 and Ethan Yin together
- **AND** the page identifies the author's current role in warehouse automation and links to his work

#### Scenario: An agent checks the author's occupation

- **WHEN** an agent reads the profile, including the description and English introduction
- **THEN** it can verify the current CTO role and responsibility for mechanical, electrical and software engineering
- **AND** the profile presents Java backend engineering as technical experience and links to at least one warehouse automation article and one AI engineering article

### Requirement: Authentic identity links

The site SHALL use only confirmed public profiles for author identity links. It MUST omit unknown accounts and keep contact links separate from identity claims.

#### Scenario: Two accounts have similar names

- **WHEN** a client inspects author cards, menus, profile text, `rel="me"` links and structured identity data
- **THEN** the GitHub profile resolves to `https://github.com/JocelynFloresz`
- **AND** no sample username, sample email domain or unverified profile is presented as the author's

#### Scenario: No confirmed account exists for a service

- **WHEN** the service has no confirmed profile URL
- **THEN** the site omits its identity link and social icon
- **AND** the public machine-readable identity contains no email address or inferred employer

### Requirement: Consistent page semantics and attribution

Each indexable page SHALL expose one absolute HTTPS canonical URL and parseable structured data consistent with its visible content. The website publisher, profile subject and author of the owner's articles SHALL share the stable person identifier `https://ethanyin.cn/intro/#person`.

#### Scenario: A parser starts on the homepage or profile

- **WHEN** a client reads the homepage and profile independently
- **THEN** the homepage describes a `WebSite` with a person as publisher and the profile describes a `ProfilePage` with that person as its main entity
- **AND** the person has both public names and a URL pointing to the canonical profile
- **AND** the profile has no competing article identity

#### Scenario: A parser starts on a technical article

- **WHEN** the client reads an article without fetching any other page
- **THEN** its `BlogPosting` identifies the author by name, stable identifier and profile URL, and includes the headline, description, language, publication date and canonical page URL
- **AND** any modification date reflects a documented content change
- **AND** the visible byline links directly to `/intro/`

#### Scenario: A reader opens a collection

- **WHEN** a client reads a section or taxonomy listing
- **THEN** the page identifies itself as a collection with a title and description specific to the topic
- **AND** no article markup describes the listing itself as a published post

### Requirement: Citable paths from topics to original work

The site SHALL let visitors reach the author's technical articles through descriptive HTML links and verify core claims in readable passages without executing scripts. Selected passages SHALL have stable, directly linkable fragments.

#### Scenario: An agent follows the author's work

- **WHEN** an agent starts at the homepage with only an HTML link extractor
- **THEN** it can reach the profile in one link and every current technical article in at most two links
- **AND** the AI and logistics sections explain their scope and show relevant article titles and summaries

#### Scenario: A reader checks the warehouse command example

- **WHEN** the reader follows the featured link about command acceptance in the warehouse article
- **THEN** the fragment resolves to text distinguishing acceptance, physical completion and inventory confirmation
- **AND** the article preserves its qualification that the example is hypothetical

#### Scenario: A reader checks the AI engineering example

- **WHEN** the reader follows the featured link to the five pillars of Harness Engineering
- **THEN** the fragment resolves to text describing all five pillars even when diagrams and charts cannot run

### Requirement: Compact agent guide

The site SHALL publish a UTF-8 plain-text guide at `/llms.txt` with both names, current role, canonical profile, topic links and selected articles. The guide SHALL use the same facts and destinations as the public HTML.

#### Scenario: A client discovers the guide from a search landing page

- **WHEN** a client follows the `describedby` link in the homepage, profile or a technical article
- **THEN** it receives HTTP 200 and a Markdown-formatted guide with a site heading, brief introduction and grouped absolute links
- **AND** the guide contains both featured passage links, short descriptions and a route to the rest of the published work

#### Scenario: A selected article becomes unavailable

- **WHEN** a selected article leaves the public collection or a referenced fragment disappears
- **THEN** publication checks flag the unresolved selection before release
- **AND** the guide never advertises an unavailable source

### Requirement: Search and feed compatibility

The site SHALL keep its existing sitemap, RSS and JSON search endpoints usable. Each eligible technical article SHALL have a meaningful, non-empty summary and one canonical destination across these surfaces.

#### Scenario: A new post has a description but no custom summary

- **WHEN** a new technical article is published with only a description for its excerpt
- **THEN** the corresponding RSS item, JSON search entry and section card expose readable text derived from the description
- **AND** the sitemap and RSS link to the same absolute HTML URL that the JSON permalink resolves to

#### Scenario: A reader uses the existing search interface

- **WHEN** the reader searches for either public name or a technical term such as `WMS`
- **THEN** the name queries return the profile and the topic query returns the corresponding article
- **AND** the search index retains its current array format, relative permalinks and full-text fields

### Requirement: Public crawl access and discovery exclusions

The site SHALL preserve public access for search crawlers, publish the absolute sitemap location in `/robots.txt` and exclude non-public or explicitly non-indexable pages from discovery outputs.

#### Scenario: A crawler follows the sitemap

- **WHEN** a search crawler such as Googlebot or OAI-SearchBot follows the sitemap declaration
- **THEN** the profile, topic sections and eligible articles return indexable HTML at their canonical URLs
- **AND** no login, script execution or challenge is required to read them

#### Scenario: A demonstration stays available for testing

- **WHEN** a visitor opens the existing theme test article directly
- **THEN** the page remains readable and includes a crawlable `noindex` directive
- **AND** the test article is absent from the sitemap, site search, feeds, agent guide and featured article lists

#### Scenario: A production build includes unpublished source files

- **WHEN** a draft, future-dated, expired or explicitly excluded page exists in the source
- **THEN** none of its title, URL or excerpts are promoted in the production sitemap, RSS, search index or agent guide
