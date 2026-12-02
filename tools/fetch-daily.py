#!/usr/bin/env python3
"""每日热点抓取（whats-trending v1 工具）。

从各平台自己的公开页面或接口抓取当日最热内容，不用第三方聚合器。
用法：python tools/fetch-daily.py [--date YYYY-MM-DD]
输出：data/<date>/raw/（原始页面/JSON）与 data/<date>/daily.json（结构化摘录）。
失败的来源只记录、不编造；摘要会打印每个来源的 OK/FAIL 与条数。
依赖：仅 Python 标准库。Reddit 官方 JSON 在本站服务器 IP 上会被封禁（403），
此时 daily.json 中 reddit 记为 failed，改用 TrendingSoup 的标题数据。
"""
import argparse
import html
import json
import re
import sys
import urllib.request
from datetime import date
from pathlib import Path

UA = {"User-Agent": "Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 Chrome/120 Safari/537.36"}
ROOT = Path(__file__).resolve().parent.parent


def fetch(url, timeout=30):
    req = urllib.request.Request(url, headers=UA)
    with urllib.request.urlopen(req, timeout=timeout) as r:
        return r.status, r.read()


def text_lines(raw_html):
    s = raw_html.decode("utf-8", errors="replace")
    s = re.sub(r"<script.*?</script>", " ", s, flags=re.S)
    s = re.sub(r"<style.*?</style>", " ", s, flags=re.S)
    s = re.sub(r"<[^>]+>", "\n", s)
    s = html.unescape(s)
    return [line.strip() for line in s.split("\n") if line.strip()]


def parse_getdaytrends(raw_html):
    """GetDayTrends 全球榜：趋势名下一行是推文数，如 '222.1K tweets'。"""
    lines = text_lines(raw_html)
    out = []
    for i, line in enumerate(lines):
        if re.match(r"^[\d.]+[KM]? tweets?$", line):
            name = lines[i - 1] if i else ""
            if name and not name.startswith("http"):
                out.append({"name": name, "tweets": line})
    return out


def parse_trendingsoup(raw_html):
    """Trending Soup：每版块第一条标题。只取版块名后第一条非标题行。"""
    lines = text_lines(raw_html)
    skip = {"Top posts", "20 posts", "View all", "Trending", "rtrends"}
    out = []
    for i, line in enumerate(lines):
        if re.match(r"^r/[A-Za-z0-9_]+$", line):
            for nxt in lines[i + 1:i + 4]:
                if nxt in skip or nxt.startswith("r/"):
                    continue
                out.append({"subreddit": line, "title": nxt})
                break
    return out


def parse_vidiq(raw_html):
    """vidIQ：__NEXT_DATA__ 中的 50 条美国区视频，按每小时观看量排序。"""
    s = raw_html.decode("utf-8", errors="replace")
    m = re.search(r'<script id="__NEXT_DATA__" type="application/json">(.*?)</script>', s, flags=re.S)
    if not m:
        return []

    def find_videos(o):
        if isinstance(o, dict):
            if "videos" in o and isinstance(o["videos"], list) and o["videos"]:
                return o["videos"]
            for v in o.values():
                r = find_videos(v)
                if r is not None:
                    return r
        elif isinstance(o, list):
            for v in o:
                r = find_videos(v)
                if r is not None:
                    return r
        return None

    videos = find_videos(json.loads(m.group(1))) or []
    return [
        {
            "rank": v.get("rank"),
            "title": v.get("title"),
            "channel": v.get("channelTitle"),
            "views_per_hour": v.get("vph"),
            "views": v.get("viewCount"),
            "published": (v.get("publishedAt") or "")[:10],
            "url": "https://www.youtube.com/watch?v=" + str(v.get("videoId")),
        }
        for v in videos
    ]


def parse_virlo(raw_html):
    """Virlo Reels 趋势：每条的结构是 名称 / 描述 / 'N creators posting' / 'Started <日期>'。
    以 'Started …' 行为锚点：名称在其上 3 行，创作者数在其上 1 行。"""
    lines = text_lines(raw_html)
    out = []
    for i, line in enumerate(lines):
        if line.startswith("Started ") and i >= 3:
            m = re.match(r"^(\d+) creators? posting$", lines[i - 1])
            name = lines[i - 3]
            if m and name and len(name) < 80 and "creators" not in name:
                out.append({"name": name, "creators": m.group(1) + " creators",
                            "started": line.replace("Started ", "")})
    return out


SOURCES = [
    ("bluesky", "https://public.api.bsky.app/xrpc/app.bsky.unspecced.getTrends?limit=10",
     lambda b: json.loads(b.decode("utf-8"))["trends"]),
    ("getdaytrends", "https://getdaytrends.com/1/", parse_getdaytrends),
    ("trendingsoup", "https://www.trendingsoup.com/rtrends", parse_trendingsoup),
    ("vidiq", "https://vidiq.com/youtube-trends/", parse_vidiq),
    ("virlo", "https://virlo.ai/reels", parse_virlo),
    # 以下来源只存原始页面（无计数或需人工判读），不做结构化解析：
    ("endless", "https://endless.app/radar", None),
    ("fanpagekarma", "https://app.fanpagekarma.com/social-media-index?0&region=GB", None),
    # 官方 Reddit JSON：本站 IP 常被封禁（403），失败时只记录。
    ("reddit_json", "https://www.reddit.com/r/popular/top.json?t=day&limit=8", None),
]


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--date", default=date.today().isoformat())
    args = ap.parse_args()
    day_dir = ROOT / "data" / args.date
    raw_dir = day_dir / "raw"
    raw_dir.mkdir(parents=True, exist_ok=True)

    result = {"date": args.date, "sources": {}}
    core_ok = True
    for name, url, parser in SOURCES:
        try:
            status, body = fetch(url)
            (raw_dir / (name + (".json" if name == "bluesky" else ".html"))).write_bytes(body)
            entry = {"status": status, "url": url}
            if parser is not None:
                items = parser(body)
                entry["items"] = len(items)
                entry["data"] = items
                if name in ("bluesky", "getdaytrends", "trendingsoup", "vidiq") and not items:
                    entry["error"] = "parsed 0 items"
                    core_ok = False
            result["sources"][name] = entry
            print(f"{name}: OK status={status} items={entry.get('items', 'raw only')}")
        except Exception as e:  # noqa: BLE001 - 抓取失败只记录，不中断其他来源
            result["sources"][name] = {"status": None, "url": url, "error": str(e)}
            print(f"{name}: FAIL {e}")
            if name in ("bluesky", "getdaytrends", "trendingsoup", "vidiq"):
                core_ok = False

    (day_dir / "daily.json").write_text(
        json.dumps(result, ensure_ascii=False, indent=2), encoding="utf-8")
    print(f"saved to {day_dir} (raw/ + daily.json)")
    return 0 if core_ok else 1


if __name__ == "__main__":
    sys.exit(main())
