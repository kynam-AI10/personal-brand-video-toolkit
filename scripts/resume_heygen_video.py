"""Resume polling and download for an already-submitted HeyGen job.

Use this after a terminal, network, or console failure that happens after HeyGen
returned a video_id. Never submit the same script again just to recover a file.
"""

from __future__ import annotations

import argparse
import os
import time
from pathlib import Path

import requests
from dotenv import load_dotenv


ROOT = Path(__file__).resolve().parent.parent
load_dotenv(ROOT / ".env")


def main() -> int:
    parser = argparse.ArgumentParser(description="Resume and download an existing HeyGen render")
    parser.add_argument("video_id")
    parser.add_argument("output_path", type=Path)
    parser.add_argument("--poll-seconds", type=int, default=20)
    args = parser.parse_args()

    api_key = os.getenv("HEYGEN_API_KEY")
    if not api_key:
        parser.error("HEYGEN_API_KEY is missing from .env")

    headers = {"X-Api-Key": api_key, "Accept": "application/json"}
    while True:
        response = requests.get(
            f"https://api.heygen.com/v1/video_status.get?video_id={args.video_id}",
            headers=headers,
            timeout=30,
        )
        response.raise_for_status()
        data = response.json()["data"]
        status = data.get("status", "unknown")
        print(f"status={status}", flush=True)
        if status == "completed":
            video_url = data["video_url"]
            break
        if status in {"failed", "error"}:
            raise RuntimeError(data)
        time.sleep(max(args.poll_seconds, 5))

    output_path = args.output_path.resolve()
    output_path.parent.mkdir(parents=True, exist_ok=True)
    with requests.get(video_url, stream=True, timeout=180) as response:
        response.raise_for_status()
        with output_path.open("wb") as file:
            for chunk in response.iter_content(chunk_size=1024 * 1024):
                if chunk:
                    file.write(chunk)
    print(f"saved={output_path}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
