# /// script
# requires-python = ">=3.11"
# dependencies = ["beautifulsoup4>=4.12,<5", "pyyaml>=6,<7"]
# ///
"""只读检查生成目录。用法见 docs/discovery.md。"""

import argparse
import json
import re
import sys
import tomllib
import xml.etree.ElementTree as ET
from datetime import datetime, timezone
from itertools import takewhile
from pathlib import Path
from urllib.parse import unquote, urljoin, urlsplit
from urllib.robotparser import RobotFileParser

import yaml
from bs4 import BeautifulSoup

ROOT = Path(__file__).resolve().parents[1]
ORIGIN = "https://ethanyin.cn"
PROFILE = "/intro/"
DEMO = "/blog/posts/测试/"
SECTIONS = ("/ai/", "/blog/", "/smart-logistics/")
GITHUB = "https://github.com/JocelynFloresz"
AUTHOR = tomllib.loads((ROOT / "config/_default/languages.zh-cn.toml").read_text())["params"]["author"]


def path_of(url):
    return unquote(urlsplit(url).path)


def is_post(path):
    return path.startswith(SECTIONS) and path not in (*SECTIONS, DEMO)


def read_pages(out):
    pages = {}
    for file in out.rglob("*.html"):
        page = BeautifulSoup(file.read_text(encoding="utf-8"), "html.parser")
        if page.select_one('meta[http-equiv="refresh" i]'):
            continue
        path = "/" + file.relative_to(out).as_posix().removesuffix("index.html")
        pages[path] = page
    return pages


def check_identity(pages):
    profile = pages[PROFILE]
    names = [AUTHOR["chineseName"], AUTHOR["englishName"]]
    for path in ["/", PROFILE]:
        page = pages[path]
        description = page.select_one('meta[name=description]')["content"]
        for name in names:
            if page.title.text.count(name) != 1 or name not in page.h1.text or name not in description:
                yield f"{path} 标题、主标题或描述缺少唯一姓名 {name}"
        visible = page.main.get_text(" ", strip=True)
        for fact in [AUTHOR["headline"], AUTHOR["bio"]]:
            if fact not in visible or fact not in description:
                yield f"{path} 职责不一致 {fact}"
        if "Java 后端" not in visible or page.select_one('[href="/tags/economics/"]'):
            yield f"{path} 个人经历或旧链接有误"
    english = profile.select_one('main [lang=en]')
    if not english or any(word not in english.text for word in
                          [*names, AUTHOR["jobTitle"], "warehouse", "mechanical", "electrical", "software"]):
        yield "英文简介缺少姓名或职责"
    for path, page in pages.items():
        if page.select_one('[href*="/username"], [href*="your_domain.com"], [data-email]'):
            yield f"{path} 存在占位账号或示例联系按钮"
        if [a["href"] for a in page.select('head link[rel~=me]')] != [GITHUB]:
            yield f"{path} 作者身份链接不符"
        for link in page.select('a[rel~=me], nav a[aria-label=github], .author a[href^=https]'):
            if link.get("href") != GITHUB:
                yield f"{path} 未确认的账号 {link.get('href')}"
    if not profile.select_one(f'.article-content a[href="{GITHUB}"]'):
        yield "简介缺少 GitHub 链接"
    if len(profile.select("main #person")) != 1:
        yield "缺少唯一的 /intro/#person"
    for path, page in pages.items():
        if is_post(path) and not page.select_one("meta[name=robots][content*=noindex]"):
            link = page.select_one('main .author a[rel~=author]')
            if not link or link.get("href") != PROFILE or link.text.strip() != AUTHOR["name"]:
                yield f"{path} 缺少作者署名链接"


def links(page, path):
    for link in page.select("a[href]"):
        url = urljoin(ORIGIN + path, link["href"])
        if urlsplit(url).netloc == urlsplit(ORIGIN).netloc and link.get_text(strip=True):
            yield path_of(url)


def check_journeys(pages):
    first = set(links(pages["/"], "/"))
    if not first.issuperset([PROFILE, *SECTIONS]):
        yield "首页应直接链接到作者和三个栏目"
    reached = first.copy()
    for path in first.intersection(pages):
        reached.update(links(pages[path], path))
    for path in pages:
        if is_post(path) and path not in reached:
            yield f"{path} 从首页两步内不可达"
    for path in SECTIONS:
        if not pages[path].select_one("main section a[href]"):
            yield f"{path} 缺少导读链接"
    for path in ["/blog/posts/ai-agent/", "/blog/posts/ai-agent-architecture/"]:
        if path not in links(pages["/ai/"].main, "/ai/") or path not in pages:
            yield f"AI 栏目未链接到 {path}"


def check_passages(pages):
    sources = pages[PROFILE].select("main .featured a[href]")
    expected = tomllib.loads((ROOT / "data/featured.toml").read_text())["passages"]
    if len(sources) != len(expected) or len(sources) < 2:
        yield "代表文章数量不符"
    for link, selection in zip(sources, expected):
        url = unquote(link["href"])
        path = path_of(url)
        fragment = urlsplit(url).fragment
        if fragment != selection["fragment"] or path not in pages:
            yield f"代表文章目标有误 {url}"
            continue
        body = pages[path].select_one("main .article-content")
        anchor = body.find(id=fragment) if body else None
        if not anchor:
            yield f"代表文章缺少锚点 {url}"
            continue
        heading = anchor if anchor.name in ("h2", "h3") else anchor.find_parent(["h2", "h3"])
        if not heading:
            yield f"锚点未指向标题 {url}"
            continue
        section = takewhile(lambda tag: tag.name != heading.name, heading.find_next_siblings())
        text = " ".join(tag.get_text(" ", strip=True) for tag in section if tag.name not in ("pre", "script"))
        evidence = []
        if "wms-to-actuators-boundaries" in path:
            evidence = ["Accepted", "不表示动作开始", "Completed", "完成判据", "不自动等于库存业务完成"]
            if "通用假设，不对应真实客户或项目" not in body.get_text():
                yield f"缺少假设说明 {url}"
        if "harness-engineering" in path:
            evidence = ["工具编排", "护栏", "上下文管理", "熵对抗", "可观测性与反馈回路"]
        for term in evidence:
            if term not in text:
                yield f"原文缺少「{term}」 {url}"


def schema_nodes(page):
    for script in page.select('script[type="application/ld+json"]'):
        data = json.loads(script.string)
        yield from data if isinstance(data, list) else [data]


def article_dates(root):
    dates = {}
    for source in (root / "content").rglob("*.md"):
        raw = source.read_text(encoding="utf-8")
        if raw.startswith("---"):
            meta = yaml.safe_load(raw.split("---", 2)[1])
        elif raw.startswith("+++"):
            meta = tomllib.loads(raw.split("+++", 2)[1])
        else:
            continue
        fields = {k.lower(): v for k, v in meta.items()}
        dates[fields["title"].strip()] = (fields.get("publishdate", fields.get("date")), fields.get("lastmod"))
    return dates


def timestamp(value):
    if not value:
        return None
    date = datetime.fromisoformat(str(value))
    return date if date.tzinfo else date.replace(tzinfo=timezone.utc)


def check_schema(pages, root=ROOT):
    dates = article_dates(root)
    person = {
        "@type": "Person", "@id": ORIGIN + PROFILE + "#person", "url": ORIGIN + PROFILE,
        "name": AUTHOR["chineseName"], "alternateName": AUTHOR["englishName"],
        "jobTitle": AUTHOR["jobTitle"], "sameAs": [GITHUB],
    }
    for path, page in pages.items():
        try:
            nodes = list(schema_nodes(page))
        except (ValueError, TypeError) as error:
            yield f"{path} JSON-LD 无法解析 {error}"
            continue
        main = [n for n in nodes if n.get("@type") != "BreadcrumbList"]
        og = [tag["content"] for tag in page.select('meta[property="og:type"]')]
        if path in (DEMO, "/404.html") or page.select_one('meta[name=robots][content*=noindex]'):
            if main or "article" in og:
                yield f"{path} 非索引页存在冲突标记"
            continue
        kind = {"/": "WebSite", PROFILE: "ProfilePage", "/gallery/": "WebPage"}.get(path, "CollectionPage")
        if is_post(path):
            kind = "BlogPosting"
        if len(main) != 1 or main[0].get("@type") != kind:
            yield f"{path} 类型冲突，应为 {kind}"
            continue
        node = main[0]
        if og != [{"ProfilePage": "profile", "BlogPosting": "article"}.get(kind, "website")]:
            yield f"{path} Open Graph 类型冲突"
        canonical = [link["href"] for link in page.select("link[rel=canonical]")]
        if len(canonical) != 1 or unquote(canonical[0]) != ORIGIN + path or node["url"] != canonical[0]:
            yield f"{path} 规范链接有误"
        title = page.h1.get_text(strip=True)
        description = node.get("description")
        if not description or description != page.select_one('meta[name=description]')["content"]:
            yield f"{path} 页面摘要与结构化数据不一致"
        if kind == "CollectionPage" and (title != node["name"] or
                                         (path not in SECTIONS and title not in description)):
            yield f"{path} 缺少主题信息"
        trails = [n["itemListElement"] for n in nodes if n.get("@type") == "BreadcrumbList"]
        if path != "/":
            if len(trails) != 1 or len(trails[0]) < 2 or trails[0][-1]["item"] != node["url"]:
                yield f"{path} 面包屑路径有误"
            for index, step in enumerate(trails[0] if trails else [], 1):
                if step["position"] != index or not step["name"] or path_of(step["item"]) not in pages:
                    yield f"{path} 面包屑无效 {step}"
        if kind == "BlogPosting":
            if (node.get("mainEntityOfPage") != node["url"] or node.get("headline", "").strip() != title
                    or node.get("inLanguage", "").lower() != "zh-cn"):
                yield f"{path} 文章字段有误"
            published, modified = dates.get(title, (None, None))
            if not published or timestamp(node.get("datePublished")) != timestamp(published):
                yield f"{path} 发表时间不符"
            if "dateModified" in node and timestamp(node["dateModified"]) != timestamp(modified):
                yield f"{path} 修改时间没有来源"
        relation = {"/": "publisher", PROFILE: "mainEntity"}.get(path)
        if is_post(path):
            relation = "author"
        if relation and (len(main) != 1 or main[0].get(relation) != person):
            yield f"{path} 作者实体有误 {relation}"


def check_exclusions(out, pages):
    if DEMO not in pages or not pages[DEMO].select_one('meta[name=robots][content*=noindex]'):
        yield "主题示例必须保留并标记 noindex"
    for path, page in pages.items():
        if path != DEMO and DEMO in links(page, path):
            yield f"{path} 链接到主题示例"
    for file in [*out.rglob("*.xml"), out / "index.json", out / "llms.txt"]:
        if file.exists():
            text = unquote(file.read_text(encoding="utf-8"))
            if DEMO in text or "主题全功能深度测试指南" in text:
                yield f"{file} 泄漏了主题示例"


def sitemap_urls(out):
    return [loc.text for loc in ET.parse(out / "sitemap.xml").findall(".//{*}loc")]


def check_feeds(out, pages):
    fields = {"content", "date", "externalUrl", "permalink", "section", "summary", "title", "type"}
    search = json.loads((out / "index.json").read_text(encoding="utf-8"))
    index = {}
    for entry in search:
        path = path_of(entry["permalink"])
        if set(entry) not in (fields, fields - {"date"}) or not entry["permalink"].startswith("/"):
            yield f"搜索字段或相对路径有误 {path}"
        if path in index or path not in pages or not entry["summary"].strip():
            yield f"搜索目标重复、不存在或无摘要 {path}"
        index[path] = entry
    locations = sitemap_urls(out)
    for file in out.rglob("index.xml"):
        items = ET.parse(file).findall("./channel/item")
        feed = {path_of(item.findtext("link")): item for item in items}
        for path, item in feed.items():
            summary = item.findtext("description", "").strip()
            if not summary or summary != index.get(path, {}).get("summary"):
                yield f"{file} 与搜索摘要不一致 {path}"
            if is_post(path) and (item.findtext("link") not in locations or
                                  item.findtext("guid") != ORIGIN + index[path]["permalink"]):
                yield f"{file} 文章链接不一致 {path}"
        if file.parent == out:
            for path in pages:
                if is_post(path) and not pages[path].select_one('meta[name=robots][content*=noindex]'):
                    if path not in feed or not index.get(path, {}).get("content"):
                        yield f"缺少 RSS 或搜索全文 {path}"
    for section in SECTIONS:
        cards = pages[section].select("article.article-link--simple")
        seen = set()
        for card in cards:
            path = path_of(card.select_one("header a")["href"])
            seen.add(path)
            summary = card.select_one(".article-link__summary")
            if not summary or summary.get_text(strip=True) != index.get(path, {}).get("summary"):
                yield f"列表摘要不一致 {path}"
        for path in index:
            if is_post(path) and path.startswith(section) and path not in seen:
                yield f"{section} 缺少文章卡片 {path}"


def check_guide(out, pages):
    guide = (out / "llms.txt").read_text(encoding="utf-8")
    if not guide.startswith("# ") or "\n> " not in guide or guide.count("\n## ") < 2 or "@" in guide:
        yield "指南格式或个人联系信息有误"
    for key in ("name", "headline", "bio", "introduction"):
        if AUTHOR[key] not in guide:
            yield f"指南缺少 {key}"
    targets = re.findall(r"\]\(([^)]+)\)", guide)
    expected = {ORIGIN + path for path in (*SECTIONS, PROFILE, "/sitemap.xml")}
    for link in pages[PROFILE].select(".featured a"):
        expected.add(unquote(link["href"]))
        if link.text not in guide or link.parent.p.get_text(strip=True) not in guide:
            yield f"指南和作者页推荐内容不符 {link.text}"
    articles = {path_of(url): url for url in sitemap_urls(out) if is_post(path_of(url))}
    expected.update(url + "index.md" for url in articles.values())
    if set(targets) != expected or len(targets) != len(expected):
        yield f"指南链接重复或不符 {expected.symmetric_difference(targets)}"
    files = set(out.rglob("index.md"))
    if files != {out / path.lstrip("/") / "index.md" for path in articles}:
        yield "Markdown 文件与公开文章不一致"
    for path, page in pages.items():
        if path in ("/", PROFILE) or is_post(path):
            if not page.select_one('link[rel=describedby][href="/llms.txt"]'):
                yield f"{path} 未指向指南"
        alternates = [link["href"] for link in page.select('link[rel~=alternate][type="text/markdown"]')]
        if path not in articles:
            if alternates:
                yield f"{path} 不应提供 Markdown"
            continue
        url = articles[path]
        if alternates != [urlsplit(url).path + "index.md"]:
            yield f"{path} 缺少正确的 Markdown 链接"
        file = out / path.lstrip("/") / "index.md"
        if file not in files:
            continue
        parts = file.read_text(encoding="utf-8").split("\n\n", 2)
        if len(parts) != 3:
            yield f"{path} Markdown 缺少标题、署名或正文"
            continue
        title, byline, body = parts
        if (title != "# " + page.h1.get_text(strip=True)
                or f"[{AUTHOR['name']}]({ORIGIN + PROFILE})" not in byline or f"]({url})" not in byline):
            yield f"{path} Markdown 标题、署名或原文链接错误"
        if not body.strip() or any(token in body for token in ("{{<", "{{%", "<script", "[#](#")):
            yield f"{path} Markdown 正文缺失或含模板残留"


def check_crawl(out, pages):
    robots = (out / "robots.txt").read_text()
    if robots != (ROOT / "static/robots.txt").read_text() or len(list(out.rglob("robots.txt"))) != 1:
        yield "robots.txt 应只有一个来源"
    if "Content-Signal: search=yes, ai-input=yes" not in robots.splitlines():
        yield "robots.txt 未声明允许搜索和 AI 实时读取"
    policy = RobotFileParser()
    policy.parse(robots.splitlines())
    if policy.site_maps() != [ORIGIN + "/sitemap.xml"]:
        yield "站点地图声明缺失或重复"
    locations = sitemap_urls(out)
    markdown = [url + "index.md" for url in locations if is_post(path_of(url))]
    for bot in ("Googlebot", "bingbot", "OAI-SearchBot", "ChatGPT-User", "Claude-SearchBot",
                "Claude-User", "PerplexityBot", "Perplexity-User", "GPTBot", "Google-Extended"):
        for url in [*locations, *markdown, ORIGIN + "/sitemap.xml", ORIGIN + DEMO, ORIGIN + "/llms.txt"]:
            if not policy.can_fetch(bot, url):
                yield f"{bot} 被禁止访问 {url}"
    for path in ("/", PROFILE, *SECTIONS):
        if ORIGIN + path not in locations:
            yield f"站点地图缺少 {path}"
    for url in locations:
        page = pages.get(path_of(url))
        if not page or page.select_one('meta[name=robots][content*=noindex]'):
            yield f"站点地图包含无效页面 {url}"
        elif [a["href"] for a in page.select("link[rel=canonical]")] != [url]:
            yield f"站点地图与规范链接不符 {url}"


def check(out):
    pages = read_pages(out)
    yield from check_identity(pages)
    yield from check_journeys(pages)
    yield from check_passages(pages)
    yield from check_schema(pages)
    yield from check_exclusions(out, pages)
    yield from check_feeds(out, pages)
    if not (out / "llms.txt").is_file():
        yield "缺少 /llms.txt"
    else:
        yield from check_guide(out, pages)
    yield from check_crawl(out, pages)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("out", type=Path)
    errors = list(check(parser.parse_args().out))
    if errors:
        print(*errors, sep="\n", file=sys.stderr)
        sys.exit(1)
    print("发现性检查通过")
