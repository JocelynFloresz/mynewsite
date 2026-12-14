# /// script
# requires-python = ">=3.11"
# dependencies = ["beautifulsoup4>=4.12,<5", "pyyaml>=6,<7"]
# ///
"""在临时站点进行故障注入，不改工作区和 public。"""

import json
import shutil
import subprocess
import tempfile
import unittest
from pathlib import Path
from urllib.parse import unquote

from check_discovery import ROOT, check_feeds, check_guide, check_identity, check_schema, read_pages


class DiscoveryTest(unittest.TestCase):
    def setUp(self):
        work = tempfile.TemporaryDirectory()
        self.addCleanup(work.cleanup)
        self.site = Path(work.name) / ROOT.name
        self.out = self.site / "public"
        for directory in ["assets", "config", "content", "data", "i18n", "layouts", "static"]:
            shutil.copytree(ROOT / directory, self.site / directory)

    def build(self, error=None):
        process = subprocess.run(
            ["hugo", "--minify", "--themesDir", str(ROOT / "themes")],
            cwd=self.site, text=True, stdout=subprocess.PIPE, stderr=subprocess.STDOUT,
        )
        if error:
            self.assertNotEqual(process.returncode, 0, process.stdout)
            self.assertIn(error, process.stdout)
        else:
            self.assertEqual(process.returncode, 0, process.stdout)

    def test_missing_fragment(self):
        selection = self.site / "data/featured.toml"
        selection.write_text(selection.read_text().replace('fragment = "', 'fragment = "missing-', 1))
        self.build(error="wms-to-actuators-boundaries#missing-")

    def test_guide_and_identity(self):
        source = self.site / "content/ai/harness-engineering.md"
        lines = source.read_text().splitlines()
        lines[2] = "description: '新的说明 & 摘要'"
        source.write_text("\n".join(lines))
        self.build()
        pages = read_pages(self.out)
        self.assertEqual(list(check_guide(self.out, pages)), [])
        self.assertIn("新的说明 & 摘要", pages["/intro/"].select_one(".featured").text)
        self.assertEqual(list(check_identity(pages)), [])
        pages["/intro/"].select_one("#person").string = "旧职位"
        self.assertIn("职责不一致", " ".join(check_identity(pages)))

    def test_unpublished_source(self):
        source = self.site / "content/ai/harness-engineering.md"
        source.write_text(source.read_text().replace("draft: false", "draft: true"))
        self.build(error="引用的文章未公开或已排除：/ai/harness-engineering")

    def test_article_markdown(self):
        self.build()
        pages = read_pages(self.out)
        self.assertEqual(list(check_guide(self.out, pages)), [])
        warehouse = self.out / "smart-logistics/wms-to-actuators-boundaries/index.md"
        text = warehouse.read_text()
        for term in ("通用假设，不对应真实客户或项目", "Accepted", "不表示动作开始",
                     "不自动等于库存业务完成", "https://help.sap.com/"):
            self.assertIn(term, text)
        harness = (self.out / "ai/harness-engineering/index.md").read_text()
        for term in ("工具编排", "护栏", "上下文管理", "熵对抗", "可观测性与反馈回路"):
            self.assertIn(term, harness)
        self.assertNotIn("new Chart(", harness)
        judge = (self.out / "ai/llm-as-a-judge/index.md").read_text()
        self.assertIn("```python\nimport dspy", judge)
        warehouse.write_text(text.replace("](https://ethanyin.cn/intro/)", ""))
        self.assertIn("署名", " ".join(check_guide(self.out, pages)))

    def test_exclusions(self):
        exclusions = {
            "draft": "draft: true",
            "future": "publishDate: 2099-01-01",
            "expired": "expiryDate: 2025-02-01",
            "excluded": "excludeFromSearch: true",
            "robots": "robots: noindex",
            "sitemap": "sitemap:\n  disable: true",
        }
        for key, flag in exclusions.items():
            (self.site / f"content/ai/test-{key}.md").write_text(
                f"---\ntitle: 标题校验{key}\ndate: 2025-01-01\ndescription: 摘要校验{key}\n{flag}\n---\n测试。")
        self.build()
        for key in exclusions:
            self.assertFalse((self.out / f"ai/test-{key}/index.md").exists())
        self.assertFalse((self.out / "blog/posts/测试/index.md").exists())
        files = [*self.out.rglob("*.xml"), self.out / "index.json", self.out / "llms.txt"]
        for file in files:
            data = unquote(file.read_text())
            for key in exclusions:
                for token in (f"test-{key}/", f"标题校验{key}", f"摘要校验{key}"):
                    self.assertNotIn(token, data, f"{file} 包含 {token}")
        for path in ("index.html", "ai/index.html"):
            self.assertNotIn("标题校验", (self.out / path).read_text())

    def test_metadata(self):
        (self.site / "content/ai/quotes.md").write_text("""---
title: '中文 "引号" 与 & 字符'
description: '测试 "特殊字符" & 摘要'
date: 2026-01-01
lastmod: 2026-01-04
---
正文。
""")
        self.build()
        pages = read_pages(self.out)
        self.assertEqual(list(check_schema(pages, self.site)), [])
        script = pages["/ai/quotes/"].select_one('script[type="application/ld+json"]')
        nodes = json.loads(script.string)
        self.assertEqual(nodes[0]["headline"], '中文 "引号" 与 & 字符')
        self.assertTrue(nodes[0]["dateModified"].startswith("2026-01-04"))
        nodes[0]["dateModified"] = "2026-02-01"
        script.string = json.dumps(nodes)
        self.assertIn("修改时间没有来源", " ".join(check_schema(pages, self.site)))
        nodes.append({"@type": "Article"})
        script.string = json.dumps(nodes)
        self.assertIn("类型冲突", " ".join(check_schema(pages, self.site)))

    def test_excerpts(self):
        cases = {
            "summary": ('summary: \'首选 "摘要" & 说明\'\ndescription: 备用', '首选 "摘要" & 说明'),
            "desc": ("description: '仅描述 & 内容'", "仅描述 & 内容"),
            "plain": ("", "正文含中文 & 标点。"),
        }
        for name, (fields, _) in cases.items():
            (self.site / f"content/ai/{name}.md").write_text(
                f"---\ntitle: 测试 {name}\ndate: 2025-01-01\n{fields}\n---\n正文含**中文** & 标点。")
        self.build()
        self.assertEqual(list(check_feeds(self.out, read_pages(self.out))), [])
        search = json.loads((self.out / "index.json").read_text())
        summaries = {item["permalink"]: item["summary"] for item in search}
        for name, (_, expected) in cases.items():
            self.assertEqual(summaries[f"/ai/{name}/"], expected)


if __name__ == "__main__":
    unittest.main()
