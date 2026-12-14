# 博客发布与发现性检查

## 日常维护

在 config/_default/languages.zh-cn.toml 的 params.author 中维护双语姓名、现职、职责、英文简介和已确认的身份账号。同步更新站点标题、描述以及 content/_index.md 和 content/intro/index.md 的标题、描述与履历。账号变更时核对 menus.zh-cn.toml、简介底部联系区和检查脚本的 GITHUB 白名单。联系方式留在联系区，不加入身份账号。

在仓库根目录用 `uv run scripts/check_discovery.py "$out"` 只读核对生成文件。检查器从站点配置读取当前职责，独立检查简介正文、英文段落、标题、描述和每篇技术文章的署名。

在 data/featured.toml 添加一组 passages。用 page 填写 Hugo 内容路径，fragment 填写目标小节渲染后的唯一 id（不含井号），question 写读者能从该段原文得到答案的问题。只选公开技术文章，确认无脚本时仍能读到依据和适用条件。在检查器的 check_passages 中增加关键证据断言。不要把原文标题和摘要复制进配置。运行 `uv run scripts/test_discovery.py` 核对缺失锚点及文章转为草稿时能否阻止构建。

## 供 Agent 读取的正文

访问 `/llms.txt` 可以找到作者、代表段落和技术文章的 Markdown 版本。每篇公开技术文章在 HTML 页头通过 `rel="alternate" type="text/markdown"` 指向同目录的 `index.md`。例如，`/ai/harness-engineering/index.md` 包含署名、原文链接和正文。引用具体论点时，请链接到 HTML 原文及对应小节。

Hugo 用 `layouts/partials/article-markdown.html` 从已渲染的正文生成文件。代码、表格和图示的文本随文章更新，依赖 JavaScript 的图表请看原文。部署时使用空输出目录，避免旧文章下线后残留 Markdown。Cloudflare Pages 通过 `static/_headers` 给 Markdown 设置媒体类型和指向原文的 HTTP 规范链接。这个方案使用静态文件，不需要 Worker 或 AI Search。向 HTML 地址发送 `Accept: text/markdown` 仍会得到 HTML。

`static/robots.txt` 声明允许搜索和 AI 实时读取，保留已有的 GPTBot 和 Google-Extended 规则。发布后检查线上 robots.txt 是否出现额外规则，按 `/llms.txt` 逐个读取 Markdown，确认响应为 200、媒体类型为 `text/markdown`，并核对 `Link` 响应头中的原文地址。本地 Hugo 不处理 Pages 的响应头配置。

## 构建基线（2026-12-13）

从站点根目录运行，在空目录核对生产输出，避免复用 public 中已下线的页面。

```sh
hugo version
git submodule status themes/blowfish
out=$(mktemp -d)
hugo --minify --printPathWarnings --printI18nWarnings --destination "$out"
```

- 本地和本地静态预览使用 .tool-versions 中的 Hugo 0.172.2，Blowfish v3.12.0（2b037100394188a25e1ef011f02f0c4e5ad7a591）。变更前构建成功，105 页、43 个别名，无路径或翻译告警。主题声明的版本区间为 0.168.0 至 0.171.0，构建提示版本超出范围以及 head.html 使用已弃用的 .Params.Description。
- 上次成功部署为 main 的 c2e8487，子模块 d0a1a5b。通过 GitHub 的 Cloudflare Pages 检查定位[预览](https://03e11298.mynewsite-ins.pages.dev/)，预览和[生产首页](https://ethanyin.cn/)的 generator 都是 Hugo 0.152.2。仓库和公开的部署检查未显示托管端的构建命令，不能由版本号反推。发布前需核对新预览的实际输出。
- 本次 [Cloudflare Pages 预览](https://077dab03.mynewsite-ins.pages.dev/) 对应 f93afa3，generator 为 Hugo 0.172.2。20 个地址实测均返回 200。使用 `hugo --destination "$out"` 能逐字节复现预览的 index.xml、index.json 与 llms.txt。启用压缩时，RSS 中 Judge 文章标题末尾的一个空格会被移除。另用主题声明范围内的 Hugo 0.170.1 进行压缩构建，生成目录检查也通过。预览域名带有禁止索引的响应头，需另查生产域名。

## 发布验收与恢复

2026-12-13 本地生产预览生成 106 页与 43 个别名。用 `python3 -m http.server 18763 --bind 127.0.0.1 --directory "$out"` 在空目录构建后提供静态服务。核对下列 20 个地址的状态码和响应类型，按相同路径在预览域名上复测。只解析 HTML 时，从首页一步可达作者和三个栏目，两步内可达五篇技术文章。从文章署名回到简介，再沿代表文章链接定位原文，核对假设条件、指令语义和五项支柱。

| 内容 | 生产检查地址 |
| --- | --- |
| 首页与作者 | https://ethanyin.cn/ · https://ethanyin.cn/intro/#person |
| 栏目 | https://ethanyin.cn/ai/ · https://ethanyin.cn/blog/ · https://ethanyin.cn/smart-logistics/ |
| 两处原文 | https://ethanyin.cn/smart-logistics/wms-to-actuators-boundaries/#五命令接受不等于执行完成 · https://ethanyin.cn/ai/harness-engineering/#三harness-engineering-的五大支柱 |
| 其余技术文章 | https://ethanyin.cn/ai/llm-as-a-judge/ · https://ethanyin.cn/blog/posts/ai-agent/ · https://ethanyin.cn/blog/posts/ai-agent-architecture/ |
| 图库与示例 | https://ethanyin.cn/gallery/ · https://ethanyin.cn/blog/posts/%E6%B5%8B%E8%AF%95/ （仅示例应有 noindex） |
| 发现入口 | https://ethanyin.cn/robots.txt · https://ethanyin.cn/sitemap.xml · https://ethanyin.cn/llms.txt · https://ethanyin.cn/index.json |
| 订阅 | https://ethanyin.cn/index.xml · https://ethanyin.cn/ai/index.xml · https://ethanyin.cn/blog/index.xml · https://ethanyin.cn/smart-logistics/index.xml |

Chrome 中分别输入「阴奕辰」「Ethan Yin」「WMS」，即使索引延迟返回也应能打开简介或立库文章。检查窄屏菜单、图库五张图片、Harness Engineering 的 Mermaid 图和 Chart.js 画布。升级主题时对照 head.html、author.html、article-link/simple.html 和主题搜索脚本，注意 head.html 中对首次加载时输入的处理。

检查通过后通过 main 一次发布站点。若导航、署名或订阅异常，以 c2e8487 的站点与子模块为基础创建恢复提交，保留唯一确认的 GitHub 账号并删除占位按钮。核对构建工具与该版本主题兼容，再经预览验证并发布。复测上表适用的页面、作者链接和订阅，确认恢复期间新增入口的可用性。避免直接上线带有占位账号的旧版本。

参见[测量表](discovery-measurements.md)。搜索排名、真实爬虫访问与重新抓取后的成效另行记录，不作为构建通过条件。
