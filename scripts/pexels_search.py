"""
Pexels stock video search + download for B-roll (non-chart segments)
Ported from: D:\\Agent - Skill\\Agent video thương hiệu cá nhân (gốc)\\app\\utils\\pexels.py

Usage: python pexels_search.py <query> <output_path>
"""

import sys, os, requests
from pathlib import Path
from dotenv import load_dotenv

load_dotenv(Path(__file__).parent.parent / ".env")
PEXELS_API_KEY = os.getenv("PEXELS_API_KEY")


def search_portrait_video(query: str, used_urls: set | None = None) -> str | None:
    """Search Pexels for a portrait-oriented video, return direct file URL or None."""
    resp = requests.get(
        "https://api.pexels.com/videos/search",
        headers={"Authorization": PEXELS_API_KEY},
        params={"query": query, "per_page": 10, "orientation": "portrait"},
        timeout=60
    )
    resp.raise_for_status()
    data = resp.json()

    for video in data.get("videos", []):
        files = [f for f in video.get("video_files", []) if (f.get("width") or 0) >= 480]
        if not files:
            files = video.get("video_files", [])
        files.sort(key=lambda f: f.get("width") or 999999)
        for f in files:
            url = f.get("link")
            if url and (not used_urls or url not in used_urls):
                return url
    return None


def download_video(url: str, output_path: str):
    os.makedirs(os.path.dirname(output_path), exist_ok=True)
    resp = requests.get(url, stream=True, timeout=120)
    resp.raise_for_status()
    with open(output_path, "wb") as f:
        for chunk in resp.iter_content(chunk_size=8192):
            f.write(chunk)
    size_mb = os.path.getsize(output_path) / 1024 / 1024
    print(f"  Downloaded: {output_path} ({size_mb:.1f} MB)")


if __name__ == "__main__":
    query = sys.argv[1]
    output_path = sys.argv[2]

    print(f"Searching Pexels for: '{query}'...")
    url = search_portrait_video(query)
    if not url:
        print(f"  No video found for '{query}'")
        sys.exit(1)

    print(f"  Found: {url[:80]}...")
    download_video(url, output_path)
