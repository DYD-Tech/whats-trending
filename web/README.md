# web/ — 网站

本站的全部源码与构建产物都在这里。

- 纯静态站，无后端。内容每天生成一次（采集 → 归一化 → 按话题分类 → 生成静态页面），不设用户登录，不存访问者数据。
- 托管：Cloudflare Pages；构建输出目录就是 `web/`。暂不部署。
- 数据来源见 `../doc/调研/来源清单.md`。

## 当前版本：v1（2026-12-02）

`index.html` 是首版榜单页面：今日跨平台最火（3 个话题）+ 按话题分组（AI/科技、钱/财经、娱乐、体育、时政、生活/科学）+ 六个平台各自的当日榜单 + 今天没拿到的数据（诚实说明）。

- 2026-12-02 首版数据于约 14:00 UTC 抓取；页面上每条内容都链接到来源，数字逐条核对过原始抓取结果。
- 今日抓取结果：Bluesky 官方 getTrends（10 条）、GetDayTrends 全球榜（16 条）、TrendingSoup 各版块头条（15 条）、vidIQ 美国区（50 条）、Virlo 本周 Reels 趋势（6 条）；Endless 与 Fanpage Karma 只取原始页面（无计数/昨日数据）；Reddit 官方 JSON 从本站服务器 IP 被封禁（403），改用 TrendingSoup。
- 已知缺口（页面上已注明）：Facebook 只有昨日、英国区、大主页数据；Instagram 无官方榜单，Virlo 是本周抽样；YouTube 是美国区、按每小时观看量排序，非官方榜单顺序。

## 每日更新流程

1. 抓取：`python tools/fetch-daily.py`（从项目根目录运行）。原始页面存 `data/<日期>/raw/`，结构化摘录存 `data/<日期>/daily.json`；`data/` 不进仓库（见 `.gitignore`）。
2. 核对：对照 `daily.json` 与各来源原始页面，把当日榜单写进 `web/index.html`（替换旧日期内容，保留页面结构）；数字只写抓取到的，拿不到的写进“今天没拿到的数据”一节，不编造。
3. 验证：用 HTML 解析检查标签闭合、内部锚点与链接；数字逐条对照 `daily.json`/原始页面。
4. 提交并推送到 main；Cloudflare Pages 从 `web/` 构建发布（部署步骤见下）。

## Cloudflare Pages 部署（暂不执行）

- 新建 Pages 项目 → 连接 GitHub 仓库 DYD-Tech/whats-trending → 构建输出目录填 `web/`（无构建命令，纯静态）。
- 自定义域名与缓存策略待用户确认后再定。
