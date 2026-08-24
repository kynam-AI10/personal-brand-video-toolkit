"""Research Forex YouTube competitors with Apify and build a script-ready brief.

Examples:
  python scripts/research_forex_competitors.py --config config/competitors.json
  python scripts/research_forex_competitors.py --config config/competitors.json --offline-root research/competitors
  python scripts/research_forex_competitors.py --self-test

The script discovers topics and performance patterns. It does not copy competitor
scripts and does not write a production script. The resulting research brief is
the required input gate for the Forex video pipeline skill.
"""

from __future__ import annotations

import argparse
import json
import math
import os
import re
import statistics
import sys
from collections import Counter
from datetime import datetime, timedelta, timezone
from pathlib import Path
from typing import Any

import requests
from dotenv import load_dotenv

if sys.stdout.encoding and sys.stdout.encoding.lower() != "utf-8":
    sys.stdout.reconfigure(encoding="utf-8")
if sys.stderr.encoding and sys.stderr.encoding.lower() != "utf-8":
    sys.stderr.reconfigure(encoding="utf-8")


APIFY_BASE = "https://api.apify.com/v2"
DEFAULT_ACTOR = "streamers~youtube-scraper"
STOPWORDS = {
    "the", "a", "an", "and", "or", "but", "in", "on", "at", "to", "for",
    "of", "with", "is", "are", "was", "were", "be", "been", "this", "that",
    "these", "those", "you", "your", "i", "my", "we", "our", "it", "its",
    "how", "why", "what", "when", "from", "by", "as", "all", "only", "just",
    "can", "will", "do", "does", "did", "video", "trading", "trade", "forex",
}


def slugify(value: str) -> str:
    value = re.sub(r"^https?://", "", value.strip().lower())
    value = value.rstrip("/").split("/")[-1].lstrip("@")
    value = re.sub(r"[^a-z0-9._-]+", "-", value).strip("-")
    return value or "channel"


def parse_duration(value: Any) -> int:
    if isinstance(value, (int, float)):
        return int(value)
    text = str(value or "").strip()
    if not text:
        return 0
    if text.isdigit():
        return int(text)
    try:
        parts = [int(part) for part in text.split(":")]
    except ValueError:
        return 0
    total = 0
    for part in parts:
        total = total * 60 + part
    return total


def parse_date(value: Any) -> datetime | None:
    text = str(value or "").strip()
    if not text:
        return None
    try:
        parsed = datetime.fromisoformat(text.replace("Z", "+00:00"))
        if parsed.tzinfo is None:
            parsed = parsed.replace(tzinfo=timezone.utc)
        return parsed.astimezone(timezone.utc)
    except ValueError:
        return None


def video_format(seconds: int) -> str:
    if 0 < seconds <= 180:
        return "short"
    if seconds <= 600:
        return "mid"
    return "long"


def first_value(record: dict[str, Any], *keys: str, default: Any = "") -> Any:
    for key in keys:
        value = record.get(key)
        if value not in (None, ""):
            return value
    return default


def normalize_video(record: dict[str, Any], channel_name: str, now: datetime) -> dict[str, Any]:
    duration = parse_duration(first_value(record, "duration", "durationSeconds", default=0))
    published = parse_date(first_value(record, "date", "publishedAt", "uploadDate"))
    age_days = max(1, (now - published).days) if published else 9999
    views = int(first_value(record, "viewCount", "views", default=0) or 0)
    likes = int(first_value(record, "numberOfLikes", "likeCount", "likes", default=0) or 0)
    comments = int(first_value(record, "numberOfComments", "commentCount", "comments", default=0) or 0)
    return {
        "channel": channel_name,
        "video_id": str(first_value(record, "id", "videoId")),
        "title": str(first_value(record, "title", default="Untitled")),
        "url": str(first_value(record, "url", "videoUrl")),
        "thumbnail_url": str(first_value(record, "thumbnailUrl", "thumbnail")),
        "published_at": published.isoformat() if published else "",
        "age_days": age_days,
        "duration_seconds": duration,
        "format": video_format(duration),
        "views": views,
        "likes": likes,
        "comments": comments,
        "views_per_day": round(views / age_days, 2),
        "engagement_pct": round((likes + comments) / views * 100, 3) if views else 0.0,
    }


def keyword_counts(videos: list[dict[str, Any]], limit: int = 20) -> list[tuple[str, int]]:
    words: Counter[str] = Counter()
    for video in videos:
        for word in re.findall(r"[a-z0-9]+", video["title"].lower()):
            if len(word) >= 3 and word not in STOPWORDS:
                words[word] += 1
    return words.most_common(limit)


def analyze_channel(raw: list[dict[str, Any]], name: str, lookback_days: int, now: datetime) -> dict[str, Any]:
    videos = [normalize_video(item, name, now) for item in raw]
    videos = [video for video in videos if video["views"] >= 0]
    if not videos:
        raise ValueError(f"No usable videos returned for {name}")

    format_medians: dict[str, float] = {}
    for fmt in ("short", "mid", "long"):
        values = [video["views"] for video in videos if video["format"] == fmt]
        if values:
            format_medians[fmt] = float(statistics.median(values))

    channel_median = max(1.0, float(statistics.median(video["views"] for video in videos)))
    for video in videos:
        baseline = max(1.0, format_medians.get(video["format"], channel_median))
        video["relative_performance"] = round(video["views"] / baseline, 3)
        recency = max(0.35, 1.0 - min(video["age_days"], 365) / 730)
        video["discovery_score"] = round(
            video["relative_performance"] * math.log10(video["views_per_day"] + 10) * recency,
            3,
        )

    recent = [video for video in videos if video["age_days"] <= lookback_days]
    pool = recent or videos
    candidates = sorted(pool, key=lambda item: item["discovery_score"], reverse=True)[:15]
    return {
        "channel": name,
        "videos_analyzed": len(videos),
        "lookback_days": lookback_days,
        "median_views": int(channel_median),
        "format_medians": {key: int(value) for key, value in format_medians.items()},
        "keywords": keyword_counts(pool),
        "candidates": candidates,
        "videos": videos,
    }


def scrape_channel(url: str, token: str, actor: str, max_results: int, max_shorts: int) -> list[dict[str, Any]]:
    response = requests.post(
        f"{APIFY_BASE}/acts/{actor}/run-sync-get-dataset-items",
        params={"timeout": 240},
        headers={"Authorization": f"Bearer {token}"},
        json={
            "startUrls": [{"url": url}],
            "maxResults": max_results,
            "maxResultsShorts": max_shorts,
            "maxResultStreams": 0,
            "videoType": "video",
        },
        timeout=300,
    )
    if response.status_code >= 300:
        raise RuntimeError(f"Apify returned {response.status_code}: {response.text[:300]}")
    payload = response.json()
    if not isinstance(payload, list):
        raise RuntimeError("Unexpected Apify response: expected a list of videos")
    return payload


def build_markdown(config: dict[str, Any], analyses: list[dict[str, Any]], generated_at: datetime) -> str:
    combined = []
    for analysis in analyses:
        combined.extend(analysis["candidates"][:8])
    top = sorted(combined, key=lambda item: item["discovery_score"], reverse=True)[:20]

    lines = [
        "# Forex competitor research brief",
        "",
        f"Generated: {generated_at.isoformat()}",
        f"Market: {config.get('market', 'global-forex')}",
        f"Language: {config.get('language', 'en')}",
        "",
        "## Research rule",
        "",
        "Use these results to identify audience demand and content gaps. Create original scripts, charts, examples and branding. Do not copy competitor wording, thumbnails, logos or watermarks.",
        "",
        "## Channel snapshot",
        "",
        "| Channel | Videos | Median views | Top title keywords |",
        "|---|---:|---:|---|",
    ]
    for analysis in analyses:
        keywords = ", ".join(word for word, _ in analysis["keywords"][:8])
        lines.append(
            f"| {analysis['channel']} | {analysis['videos_analyzed']} | "
            f"{analysis['median_views']:,} | {keywords} |"
        )

    lines.extend([
        "",
        "## Top discovery candidates",
        "",
        "| # | Channel | Format | Relative | Views/day | Title |",
        "|---:|---|---|---:|---:|---|",
    ])
    for index, video in enumerate(top, start=1):
        title = video["title"].replace("|", "-")
        link = f"[{title}]({video['url']})" if video["url"] else title
        lines.append(
            f"| {index} | {video['channel']} | {video['format']} | "
            f"{video['relative_performance']:.2f}x | {video['views_per_day']:,.0f} | {link} |"
        )

    lines.extend([
        "",
        "## Required analysis before scripting",
        "",
        "For the selected candidates, record: hook promise, audience pain, teaching mechanism, proof/example, pacing, visual language, CTA, and the content gap our channel can own. Then write a new one-page content brief before drafting the English script.",
        "",
    ])
    return "\n".join(lines)


def load_raw_offline(root: Path, channel: dict[str, Any]) -> list[dict[str, Any]]:
    candidates = [
        root / slugify(channel.get("url", "")) / "raw.json",
        root / slugify(channel.get("name", "")) / "raw.json",
    ]
    for path in candidates:
        if path.exists():
            return json.loads(path.read_text(encoding="utf-8"))
    raise FileNotFoundError(f"Offline raw.json not found for {channel.get('name')}: {candidates}")


def self_test() -> None:
    now = datetime(2026, 8, 24, tzinfo=timezone.utc)
    sample = [
        {"id": "a", "title": "Break and Retest Strategy", "date": "2026-08-20T00:00:00Z", "duration": "0:45", "viewCount": 120000},
        {"id": "b", "title": "Support and Resistance Explained", "date": "2026-07-20T00:00:00Z", "duration": "0:50", "viewCount": 20000},
        {"id": "c", "title": "Liquidity Trading Course", "date": "2026-05-20T00:00:00Z", "duration": "12:10", "viewCount": 50000},
    ]
    result = analyze_channel(sample, "Sample", 180, now)
    assert result["videos_analyzed"] == 3
    assert result["candidates"][0]["video_id"] == "a"
    assert result["candidates"][0]["relative_performance"] > 1
    print("Self-test passed")


def main() -> int:
    parser = argparse.ArgumentParser(description="Research Forex YouTube competitors with Apify")
    parser.add_argument("--config", type=Path, help="Competitor config JSON")
    parser.add_argument("--output", type=Path, default=Path("research/competitors"))
    parser.add_argument("--offline-root", type=Path, help="Reuse channel folders containing raw.json")
    parser.add_argument("--self-test", action="store_true")
    args = parser.parse_args()

    if args.self_test:
        self_test()
        return 0
    if not args.config:
        parser.error("--config is required unless --self-test is used")

    config = json.loads(args.config.read_text(encoding="utf-8"))
    channels = config.get("channels", [])
    if not channels:
        raise ValueError("Config must contain at least one channel")

    load_dotenv()
    token = os.getenv("APIFY_API_TOKEN", "")
    if not args.offline_root and not token:
        raise RuntimeError("APIFY_API_TOKEN is missing. Copy .env.example to .env and add your token.")

    now = datetime.now(timezone.utc)
    args.output.mkdir(parents=True, exist_ok=True)
    analyses = []
    for channel in channels:
        name = channel.get("name") or slugify(channel["url"])
        print(f"Researching {name}...", file=sys.stderr)
        if args.offline_root:
            raw = load_raw_offline(args.offline_root, channel)
        else:
            raw = scrape_channel(
                channel["url"],
                token,
                config.get("actor", DEFAULT_ACTOR),
                int(config.get("max_results", 100)),
                int(config.get("max_shorts", 100)),
            )

        analysis = analyze_channel(raw, name, int(config.get("lookback_days", 180)), now)
        analyses.append(analysis)
        channel_dir = args.output / slugify(channel.get("url", name))
        channel_dir.mkdir(parents=True, exist_ok=True)
        (channel_dir / "raw.json").write_text(json.dumps(raw, ensure_ascii=False, indent=2), encoding="utf-8")
        (channel_dir / "videos.json").write_text(json.dumps(analysis["videos"], ensure_ascii=False, indent=2), encoding="utf-8")

    combined_candidates = sorted(
        [item for analysis in analyses for item in analysis["candidates"]],
        key=lambda item: item["discovery_score"],
        reverse=True,
    )[:30]
    brief = {
        "schema_version": 1,
        "generated_at": now.isoformat(),
        "market": config.get("market", "global-forex"),
        "language": config.get("language", "en"),
        "lookback_days": int(config.get("lookback_days", 180)),
        "channels": [
            {key: value for key, value in analysis.items() if key != "videos"}
            for analysis in analyses
        ],
        "top_candidates": combined_candidates,
        "script_gate": {
            "status": "research_complete",
            "requirements": [
                "Select at least three candidates",
                "Analyze hook, structure, visual language and content gap",
                "Write original content_brief.md before script_scenes.json",
            ],
        },
    }
    (args.output / "research_brief.json").write_text(json.dumps(brief, ensure_ascii=False, indent=2), encoding="utf-8")
    (args.output / "research_brief.md").write_text(build_markdown(config, analyses, now), encoding="utf-8")
    print(f"Saved research brief to {args.output.resolve()}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
