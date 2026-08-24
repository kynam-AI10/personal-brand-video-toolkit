"""Render a square Instagram carousel from RR-inspired technical slide specs.

Usage:
  python scripts/generate_forex_carousel.py templates/carousel_spec.example.json
  python scripts/generate_forex_carousel.py --self-test
"""

from __future__ import annotations

import argparse
import json
import sys
import tempfile
from pathlib import Path

from PIL import Image

from generate_forex_broll import render

if sys.stdout.encoding and sys.stdout.encoding.lower() != "utf-8":
    sys.stdout.reconfigure(encoding="utf-8")
if sys.stderr.encoding and sys.stderr.encoding.lower() != "utf-8":
    sys.stderr.reconfigure(encoding="utf-8")


def generate(spec: dict, output_override: Path | None = None) -> Path:
    slides = spec.get("slides", [])
    if not 2 <= len(slides) <= 10:
        raise ValueError("Instagram carousel must contain 2 to 10 slides")

    output_dir = output_override or Path(spec.get("output_dir", "output/carousel"))
    output_dir.mkdir(parents=True, exist_ok=True)
    shared = spec.get("shared", {})
    files = []
    for index, slide in enumerate(slides, start=1):
        merged = {**shared, **slide}
        merged["canvas"] = {"width": 1080, "height": 1080, "dpi": 150, **merged.get("canvas", {})}
        target = output_dir / f"slide_{index:02d}.png"
        render(merged, target)
        files.append(target.name)

    manifest = {
        "schema_version": 1,
        "format": "instagram_carousel",
        "aspect_ratio": "1:1",
        "slide_count": len(files),
        "files": files,
        "caption": spec.get("caption", ""),
    }
    (output_dir / "carousel_manifest.json").write_text(
        json.dumps(manifest, ensure_ascii=False, indent=2), encoding="utf-8"
    )
    return output_dir


def self_test() -> None:
    base_slide = {
        "title": "GOOD SETUP",
        "brand": {"name": "TEST BRAND", "handle": "@testbrand"},
        "series": {"anchors": [120, 115, 118, 108, 111, 98], "candles_per_leg": 4, "seed": 2},
        "annotations": {},
    }
    with tempfile.TemporaryDirectory() as temp_dir:
        output = generate({"slides": [base_slide, {**base_slide, "title": "BAD SETUP"}]}, Path(temp_dir))
        files = sorted(output.glob("slide_*.png"))
        assert len(files) == 2
        with Image.open(files[0]) as image:
            assert image.size == (1080, 1080)
        assert (output / "carousel_manifest.json").exists()
    print("Self-test passed")


def main() -> int:
    parser = argparse.ArgumentParser(description="Generate a square Forex Instagram carousel")
    parser.add_argument("spec", type=Path, nargs="?")
    parser.add_argument("--output-dir", type=Path)
    parser.add_argument("--self-test", action="store_true")
    args = parser.parse_args()
    if args.self_test:
        self_test()
        return 0
    if not args.spec:
        parser.error("spec is required unless --self-test is used")
    spec = json.loads(args.spec.read_text(encoding="utf-8"))
    output = generate(spec, args.output_dir)
    print(f"Saved carousel to {output.resolve()}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
