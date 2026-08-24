"""Run offline self-tests and reject secrets or rendered media in tracked files."""

from __future__ import annotations

import re
import subprocess
import sys
from pathlib import Path


ROOT = Path(__file__).resolve().parent.parent
SELF_TESTS = [
    "research_forex_competitors.py",
    "generate_forex_broll.py",
    "generate_forex_carousel.py",
    "validate_video_project.py",
]
FORBIDDEN_MEDIA = {".mp4", ".mov", ".wav", ".mp3"}
SENSITIVE_KEYS = (
    "APIFY_API_TOKEN",
    "HEYGEN_API_KEY",
    "PEXELS_API_KEY",
    "PIXABAY_API_KEY",
    "BLOTATO_API_KEY",
    "BLOTATO_TOKEN",
    "ACCESS_TOKEN",
    "REFRESH_TOKEN",
    "CLIENT_SECRET",
    "API_SECRET",
)
SECRET_ASSIGNMENT = re.compile(
    rf"(?im)^\s*({'|'.join(SENSITIVE_KEYS)})\s*=\s*"
    r"(?:\"[^\"]{12,}\"|'[^']{12,}'|[A-Za-z0-9_-]{12,})\s*$"
)
SECRET_PREFIX = re.compile(r"(?i)(apify_api_[A-Za-z0-9_-]{12,}|sk-[A-Za-z0-9_-]{12,})")
SENSITIVE_FILENAME = re.compile(
    r"(?i)(^|/)(\.env($|\.)|auth/|credentials?|client_secret|cookies?|tokens?)(/|\.|$)"
)


def run(command: list[str]) -> subprocess.CompletedProcess[str]:
    return subprocess.run(command, cwd=ROOT, text=True, capture_output=True, encoding="utf-8", errors="replace")


def main() -> int:
    errors: list[str] = []
    for script in SELF_TESTS:
        result = run([sys.executable, str(ROOT / "scripts" / script), "--self-test"])
        if result.returncode:
            errors.append(f"Self-test failed: {script}\n{result.stdout}\n{result.stderr}")
        else:
            print(f"PASS self-test: {script}")

    tracked_result = run(["git", "ls-files"])
    if tracked_result.returncode:
        errors.append(tracked_result.stderr or "git ls-files failed")
        tracked: list[str] = []
    else:
        tracked = [line.strip() for line in tracked_result.stdout.splitlines() if line.strip()]

    for relative in tracked:
        path = ROOT / relative
        if path.suffix.lower() in FORBIDDEN_MEDIA:
            errors.append(f"Rendered media is tracked: {relative}")
        if path.name != ".env.example" and SENSITIVE_FILENAME.search(relative.replace("\\", "/")):
            errors.append(f"Sensitive filename is tracked: {relative}")
        if not path.is_file() or path.name == ".env.example":
            continue
        try:
            text = path.read_text(encoding="utf-8")
        except UnicodeDecodeError:
            continue
        if SECRET_ASSIGNMENT.search(text) or SECRET_PREFIX.search(text):
            errors.append(f"Possible live credential in tracked file: {relative}")

    if errors:
        for error in errors:
            print(f"ERROR: {error}")
        return 1
    print("Package check passed: self-tests, tracked media, and credential scan")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
