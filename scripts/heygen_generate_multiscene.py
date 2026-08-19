"""
HeyGen Multi-Scene Video Generator
Rotates avatar look(s) across scenes (hook/explain/CTA) in ONE HeyGen video_inputs
call, so HeyGen stitches scenes with avatar changes.

Usage:
  python heygen_generate_multiscene.py <scenes_json> <output_dir> <slug> [title] [start_offset] --avatars "<id1,id2,...>" --voice <voice_id>

--avatars and --voice are REQUIRED (no built-in default pool) - get avatar_id and
voice_id from your own HeyGen account (app.heygen.com -> open an avatar / Voice
Library -> copy ID). Pass a single ID in --avatars to use one look throughout.
"""

import sys, os, time, json, requests
from pathlib import Path
from dotenv import load_dotenv

env_path = Path(__file__).parent.parent / ".env"
load_dotenv(env_path)

HEYGEN_API_KEY = os.getenv("HEYGEN_API_KEY")

HEADERS = {
    "X-Api-Key": HEYGEN_API_KEY,
    "Content-Type": "application/json",
    "Accept": "application/json",
}


def build_video_inputs(scenes: list[dict], avatar_rotation: list[str], voice_id: str,
                        start_offset: int = 0) -> list[dict]:
    """Map each scene's text to an avatar (per-scene 'avatar_id' override if present,
    else rotates through avatar_rotation). Same voice for all scenes. start_offset
    shifts which look starts first, so different videos don't all open on the same look."""
    inputs = []
    for i, scene in enumerate(scenes):
        avatar_id = scene.get("avatar_id") or avatar_rotation[(i + start_offset) % len(avatar_rotation)]
        inputs.append({
            "character": {
                "type": "avatar",
                "avatar_id": avatar_id,
                "avatar_style": "normal"
            },
            "voice": {
                "type": "text",
                "input_text": scene["text"],
                "voice_id": voice_id,
                "speed": 1.0
            }
        })
        print(f"  Scene '{scene['label']}' -> avatar {avatar_id[:12]}... ({len(scene['text'])} chars)")
    return inputs


def generate_video(video_inputs: list[dict], title: str = "") -> str:
    payload = {
        "video_inputs": video_inputs,
        "dimension": {"width": 720, "height": 1280},
        "test": False
    }
    if title:
        payload["title"] = title
    resp = requests.post(
        "https://api.heygen.com/v2/video/generate",
        headers=HEADERS, json=payload, timeout=30
    )
    resp.raise_for_status()
    data = resp.json()
    video_id = data["data"]["video_id"]
    print(f"  Submitted! video_id = {video_id}")
    return video_id


def poll_status(video_id: str, interval: int = 15) -> str:
    print(f"  Polling status (every {interval}s)...")
    while True:
        resp = requests.get(
            f"https://api.heygen.com/v1/video_status.get?video_id={video_id}",
            headers=HEADERS, timeout=30
        )
        resp.raise_for_status()
        data = resp.json()["data"]
        status = data.get("status", "unknown")
        print(f"  Status: {status}")
        if status == "completed":
            return data["video_url"]
        elif status in ("failed", "error"):
            raise RuntimeError(f"HeyGen error: {data}")
        time.sleep(interval)


def download_video(url: str, output_path: str):
    print(f"  Downloading to {output_path}...")
    resp = requests.get(url, stream=True, timeout=120)
    resp.raise_for_status()
    os.makedirs(os.path.dirname(output_path), exist_ok=True)
    with open(output_path, "wb") as f:
        for chunk in resp.iter_content(chunk_size=8192):
            f.write(chunk)
    size_mb = os.path.getsize(output_path) / 1024 / 1024
    print(f"  Downloaded: {size_mb:.1f} MB")


if __name__ == "__main__":
    args = sys.argv[1:]
    avatars_arg, voice_arg = None, None
    if "--avatars" in args:
        idx = args.index("--avatars")
        avatars_arg = args[idx + 1]
        del args[idx:idx + 2]
    if "--voice" in args:
        idx = args.index("--voice")
        voice_arg = args[idx + 1]
        del args[idx:idx + 2]

    if not avatars_arg or not voice_arg:
        print("ERROR: --avatars \"id1,id2,...\" and --voice <voice_id> are required.")
        print("Get these from your HeyGen account: app.heygen.com -> open an avatar / Voice Library -> copy ID.")
        sys.exit(1)

    avatar_rotation = avatars_arg.split(",")

    if len(args) < 2:
        print("ERROR: usage: heygen_generate_multiscene.py <scenes_json> <output_dir> [slug] [title] [start_offset] --avatars \"...\" --voice <id>")
        sys.exit(1)

    scenes_file  = args[0]
    output_dir   = args[1]
    slug         = args[2] if len(args) > 2 else "avatar"
    title        = args[3] if len(args) > 3 else ""
    start_offset = int(args[4]) if len(args) > 4 else 0

    print("\n=== HeyGen Multi-Scene Video Generator ===")
    print(f"  Voice: {voice_arg}")
    print(f"  Avatar rotation: {len(avatar_rotation)} variant(s)")
    print(f"  Scenes file: {scenes_file}")
    if title:
        print(f"  Title: {title}")

    with open(scenes_file, encoding="utf-8") as f:
        scenes_data = json.load(f)
    scenes = scenes_data["scenes"]
    print(f"  Total scenes: {len(scenes)}")

    print("\n[1] Building video_inputs with avatar rotation...")
    video_inputs = build_video_inputs(scenes, avatar_rotation, voice_arg, start_offset=start_offset)

    print("\n[2] Submitting to HeyGen...")
    video_id = generate_video(video_inputs, title=title)

    id_file = os.path.join(output_dir, f"{slug}_video_id.txt")
    os.makedirs(output_dir, exist_ok=True)
    with open(id_file, "w") as f:
        f.write(video_id)
    print(f"  video_id saved to {id_file}")

    print("\n[3] Waiting for render (multi-scene usually takes longer, 4-10 min)...")
    video_url = poll_status(video_id, interval=20)
    print(f"  Video URL: {video_url}")

    print("\n[4] Downloading...")
    filename = f"{title}.mp4" if title else f"{slug}.mp4"
    out_path = os.path.join(output_dir, filename)
    download_video(video_url, out_path)

    print(f"\nDone! Multi-scene avatar video saved to:\n  {out_path}")
