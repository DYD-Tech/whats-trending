# whats-trending · 今日热榜

公开网站：每天展示六个平台最热的话题，按话题分类，供挑选内容选题。

## 是什么

每天一次，从 X、Facebook、Reddit、Bluesky、YouTube、Instagram 六个平台各自的公开页面或接口拉取当日最热内容，合并同一个事件在多平台的出现，按“上了几个平台 + 各平台热度”排序，再按话题（AI、钱、生活、体育、娱乐……）分好，展示给所有人看。

不用第三方聚合器（不用 PeakoAI、Endless 这类中间商）。数据来源清单见 [doc/调研/来源清单.md](doc/调研/来源清单.md)。

## 关键结论（2026-12-02 调研）

- 六个平台都能覆盖，每个平台至少两个免费、公开、不用登录的来源。
- Facebook 与 Instagram 没有官方公开热榜，只能用间接来源（话题标签、抽样、主页榜单），须在页面上注明。
- YouTube 的通用热榜页已于 2025 年 7 月取消，现在只有按分类的 Charts。
- 跨平台印证是可靠性的来源：一个话题在 3 个以上平台都火才是真火，只在一个平台火可能是局部噪音。

## 状态

- 2026-12-02：仓库由用户创建（DYD-Tech/whats-trending，空仓库，主分支 main）。
- 2026-12-02：五个模块（中文）安装完成并通过审计：规则与技能文件经 GitHub 读取接口逐个取回、SHA-256 与安装记录核对无误；清晰沟通规则已并入 AGENTS.md 入口区块；安装记录定稿（17 项）。源仓库：DYD-Tech/agent-rules-and-skills 提交 1738e15ca23d04eadc82a681a5439dcdbba66702；清晰沟通来自 DYD-Tech/communication-skills main 提交 7b4342395663a40033b203b39d3c7b4b57c82e59。
- 2026-12-02：网站 v1 完成：`web/index.html` 为首版榜单页面（今日跨平台最火 + 按话题分组 + 六平台当日榜单 + 诚实缺口说明），数据于约 14:00 UTC 抓取并逐条核对；每日抓取工具 `tools/fetch-daily.py` 已验证可用（见 `web/README.md`）。已推送到 main（提交 f307181b4ef9d0603d5565492d792645bc718015，2026-12-02 14:20 UTC），待用户审阅。

## 项目规则与技能

- 代理指引见 [AGENTS.md](AGENTS.md)，规则与技能安装记录见 [agent-rules-and-skills.lock.json](agent-rules-and-skills.lock.json)。
- 文档导航见 [doc/README.md](doc/README.md)。
- 开发日志见 [doc/开发日志/](doc/开发日志/)。

## 托管

- Cloudflare Pages；构建输出目录就是 `web/`。
- 本次初始化只做准备，不部署。

## 项目结构

- `web/`：网站全部源码与构建产物（纯静态站，无后端）。
- `tools/`：可复用工具（每日抓取 `fetch-daily.py`，仅标准库）。
- `data/`：每日抓取的原始页面与结构化摘录（不进仓库，见 `.gitignore`）。
- `.agent-rules/`、`.agents/skills/`：安装的规则与技能（见 AGENTS.md 与安装记录）。
- `doc/`：文档（调研、开发日志、架构—功能—实现等）。

## 仓库

https://github.com/DYD-Tech/whats-trending
