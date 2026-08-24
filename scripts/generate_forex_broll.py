"""Render RR-inspired technical Forex B-roll from a deterministic JSON spec.

The renderer intentionally omits third-party logos and watermarks. It creates
original chart geometry while preserving the requested white-background,
annotated-candlestick visual language.

Usage:
  python scripts/generate_forex_broll.py templates/broll_spec.example.json
  python scripts/generate_forex_broll.py templates/broll_spec.example.json --output output/test.png
  python scripts/generate_forex_broll.py --self-test
"""

from __future__ import annotations

import argparse
import json
import sys
import tempfile
import textwrap
from pathlib import Path
from typing import Any

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
from matplotlib.patches import Ellipse, Rectangle
from PIL import Image

if sys.stdout.encoding and sys.stdout.encoding.lower() != "utf-8":
    sys.stdout.reconfigure(encoding="utf-8")
if sys.stderr.encoding and sys.stderr.encoding.lower() != "utf-8":
    sys.stderr.reconfigure(encoding="utf-8")


DEFAULT_COLORS = {
    "ink": "#111318",
    "muted": "#5B6472",
    "bull": "#169B55",
    "bear": "#E3342F",
    "accent": "#D61F1F",
    "support": "#99EE83",
    "grid": "#EDF0F2",
}


def build_ohlc(series: dict[str, Any]) -> np.ndarray:
    anchors = [float(value) for value in series.get("anchors", [])]
    if len(anchors) < 2:
        raise ValueError("series.anchors must contain at least two prices")
    candles_per_leg = max(2, int(series.get("candles_per_leg", 5)))
    volatility = max(0.0, float(series.get("volatility", 0.6)))
    rng = np.random.default_rng(int(series.get("seed", 7)))

    closes: list[float] = []
    for leg, (start, end) in enumerate(zip(anchors, anchors[1:])):
        values = np.linspace(start, end, candles_per_leg, endpoint=False)
        if leg:
            values = values[1:]
        closes.extend((values + rng.normal(0, volatility, size=len(values))).tolist())
    closes.append(anchors[-1])

    records = []
    previous = closes[0] + rng.normal(0, volatility * 0.4)
    for close in closes:
        opened = previous + rng.normal(0, volatility * 0.35)
        high = max(opened, close) + abs(rng.normal(volatility * 0.65, volatility * 0.25))
        low = min(opened, close) - abs(rng.normal(volatility * 0.65, volatility * 0.25))
        records.append((opened, high, low, close))
        previous = close
    return np.asarray(records, dtype=float)


def draw_candles(ax: Any, ohlc: np.ndarray, colors: dict[str, str]) -> None:
    width = 0.58
    for index, (opened, high, low, close) in enumerate(ohlc):
        color = colors["bull"] if close >= opened else colors["bear"]
        ax.vlines(index, low, high, color=color, linewidth=1.3, zorder=3)
        bottom = min(opened, close)
        height = max(abs(close - opened), 0.12)
        ax.add_patch(Rectangle((index - width / 2, bottom), width, height, facecolor=color, edgecolor=color, linewidth=0.7, zorder=4))


def draw_annotations(ax: Any, annotations: dict[str, Any], colors: dict[str, str]) -> None:
    for zone in annotations.get("zones", []):
        start = float(zone.get("start_index", 0))
        end = float(zone["end_index"])
        price = float(zone["price"])
        height = float(zone.get("height", 1.0))
        color = zone.get("color", colors["support"])
        ax.add_patch(Rectangle((start, price - height / 2), end - start, height, facecolor=color, edgecolor="none", alpha=0.72, zorder=1))
        if zone.get("label"):
            ax.text(start + 0.5, price + height * 0.72, zone["label"], color=colors["ink"], fontsize=8, fontweight="bold", ha="left", va="bottom")

    for line in annotations.get("trendlines", []):
        ax.plot(
            [line["start_index"], line["end_index"]],
            [line["start_price"], line["end_price"]],
            color=line.get("color", colors["ink"]),
            linewidth=float(line.get("width", 1.7)),
            zorder=5,
        )

    for item in annotations.get("labels", []):
        ax.text(item["index"], item["price"], item["text"], color=item.get("color", colors["ink"]), fontsize=float(item.get("size", 10)), fontweight="bold", ha=item.get("ha", "center"), va=item.get("va", "bottom"), zorder=7)

    for circle in annotations.get("circles", []):
        ax.add_patch(Ellipse((circle["index"], circle["price"]), width=float(circle.get("radius_x", 3.0)) * 2, height=float(circle.get("radius_y", 2.5)) * 2, facecolor="none", edgecolor=circle.get("color", colors["accent"]), linewidth=float(circle.get("width", 2.1)), zorder=6))

    for arrow in annotations.get("arrows", []):
        color = arrow.get("color", colors["ink"])
        ax.annotate(
            arrow.get("text", ""),
            xy=(arrow["to_index"], arrow["to_price"]),
            xytext=(arrow["from_index"], arrow["from_price"]),
            color=color,
            fontsize=float(arrow.get("size", 8.5)),
            fontweight="bold",
            ha=arrow.get("ha", "center"),
            arrowprops={"arrowstyle": "->", "color": color, "lw": float(arrow.get("width", 1.6))},
            zorder=8,
        )


def render(spec: dict[str, Any], output_override: Path | None = None) -> Path:
    canvas = spec.get("canvas", {})
    width = int(canvas.get("width", 1080))
    height = int(canvas.get("height", 1920))
    dpi = int(canvas.get("dpi", 160))
    if width < 640 or height < 640:
        raise ValueError("Canvas must be at least 640px on each edge")

    colors = {**DEFAULT_COLORS, **spec.get("colors", {})}
    ohlc = build_ohlc(spec.get("series", {}))
    output = output_override or Path(spec.get("output", "output/forex_broll.png"))
    output.parent.mkdir(parents=True, exist_ok=True)

    square = abs(width / height - 1.0) < 0.12
    defaults = {
        "title_y": 0.93 if square else 0.955,
        "subtitle_y": 0.875 if square else 0.915,
        "chart_rect": [0.08, 0.25, 0.84, 0.52] if square else [0.075, 0.36, 0.85, 0.50],
        "inset_rect": [0.11, 0.105, 0.43, 0.10] if square else [0.11, 0.19, 0.48, 0.12],
        "inset_title_y": 0.085 if square else 0.175,
        "brand_y": 0.047 if square else 0.085,
        "handle_y": 0.025 if square else 0.061,
        "footer_line_y": 0.012 if square else 0.035,
    }
    layout = {**defaults, **spec.get("layout", {})}

    fig = plt.figure(figsize=(width / dpi, height / dpi), dpi=dpi, facecolor="white")
    fig.text(0.5, float(layout["title_y"]), str(spec.get("title", "TECHNICAL ANALYSIS")).upper(), ha="center", va="top", color=colors["ink"], fontsize=float(layout.get("title_size", 30)), fontweight="bold", fontstretch="condensed", family="DejaVu Sans")
    subtitle = str(spec.get("subtitle", "")).upper()
    if subtitle:
        fig.text(0.5, float(layout["subtitle_y"]), subtitle, ha="center", va="top", color=colors["muted"], fontsize=float(layout.get("subtitle_size", 10.5)), fontweight="bold", family="DejaVu Sans")

    for block in spec.get("copy_blocks", []):
        text = str(block.get("text", "")).upper()
        max_chars = int(block.get("max_chars", 46))
        wrapped = "\n".join(textwrap.wrap(text, width=max_chars, break_long_words=False))
        fig.text(
            float(block.get("x", 0.08)),
            float(block.get("y", 0.81)),
            wrapped,
            ha=block.get("ha", "left"),
            va=block.get("va", "top"),
            color=block.get("color", colors["ink"]),
            fontsize=float(block.get("size", 9.5)),
            fontweight=block.get("weight", "bold"),
            linespacing=float(block.get("line_spacing", 1.15)),
            family="DejaVu Sans",
        )

    ax = fig.add_axes(layout["chart_rect"])
    draw_candles(ax, ohlc, colors)
    draw_annotations(ax, spec.get("annotations", {}), colors)
    ax.set_xlim(-1, len(ohlc) + 1)
    price_min = min(float(np.min(ohlc[:, 2])), min([float(a.get("to_price", 1e9)) for a in spec.get("annotations", {}).get("arrows", [])] or [float(np.min(ohlc[:, 2]))]))
    price_max = max(float(np.max(ohlc[:, 1])), max([float(a.get("from_price", -1e9)) for a in spec.get("annotations", {}).get("arrows", [])] or [float(np.max(ohlc[:, 1]))]))
    pad = max(3.0, (price_max - price_min) * 0.08)
    ax.set_ylim(price_min - pad, price_max + pad)
    ax.set_xticks([])
    ax.set_yticks([])
    for spine in ax.spines.values():
        spine.set_visible(False)
    ax.grid(False)

    inset = spec.get("inset")
    if inset:
        ax_inset = fig.add_axes(layout["inset_rect"])
        points = np.asarray(inset.get("points", []), dtype=float)
        if len(points) >= 2:
            ax_inset.plot(points[:, 0], points[:, 1], color=colors["ink"], linewidth=1.8)
            support = inset.get("support")
            if support is not None:
                ax_inset.axhline(float(support), color=colors["accent"], linewidth=1.4)
                ax_inset.annotate("", xy=(points[-1, 0] + 0.4, points[-1, 1] - 0.22), xytext=(points[-1, 0], points[-1, 1]), arrowprops={"arrowstyle": "->", "color": colors["accent"], "lw": 1.8})
        ax_inset.axis("off")
        fig.text(float(layout["inset_rect"][0]), float(layout["inset_title_y"]), str(inset.get("title", "PATTERN")).upper(), color=colors["muted"], fontsize=8.5, fontweight="bold", ha="left")

    brand = spec.get("brand", {})
    fig.text(0.5, float(layout["brand_y"]), str(brand.get("name", "YOUR FOREX BRAND")).upper(), color=colors["ink"], fontsize=float(layout.get("brand_size", 17)), fontweight="bold", ha="center")
    fig.text(0.5, float(layout["handle_y"]), str(brand.get("handle", "@yourforexbrand")), color=colors["muted"], fontsize=float(layout.get("handle_size", 8.5)), ha="center")
    fig.add_artist(Rectangle((0.075, float(layout["footer_line_y"])), 0.85, 0.0025, color=colors["grid"], transform=fig.transFigure))

    fig.savefig(output, dpi=dpi, facecolor="white", bbox_inches=None, pad_inches=0)
    plt.close(fig)
    with Image.open(output) as image:
        image.convert("RGB").resize((width, height), Image.Resampling.LANCZOS).save(output)
    return output


def self_test() -> None:
    sample = {
        "canvas": {"width": 720, "height": 1280, "dpi": 100},
        "title": "GOOD SETUP",
        "subtitle": "BREAK AND RETEST",
        "series": {"anchors": [120, 115, 118, 108, 111, 98], "candles_per_leg": 4, "seed": 2},
        "annotations": {"zones": [{"start_index": 0, "end_index": 15, "price": 109, "height": 1.2}]},
    }
    with tempfile.TemporaryDirectory() as temp_dir:
        target = Path(temp_dir) / "test.png"
        render(sample, target)
        with Image.open(target) as image:
            assert image.size == (720, 1280)
            assert image.mode == "RGB"
    print("Self-test passed")


def main() -> int:
    parser = argparse.ArgumentParser(description="Generate deterministic Forex infographic B-roll")
    parser.add_argument("spec", type=Path, nargs="?", help="B-roll JSON spec")
    parser.add_argument("--output", type=Path, help="Override output path")
    parser.add_argument("--self-test", action="store_true")
    args = parser.parse_args()
    if args.self_test:
        self_test()
        return 0
    if not args.spec:
        parser.error("spec is required unless --self-test is used")
    spec = json.loads(args.spec.read_text(encoding="utf-8"))
    output = render(spec, args.output)
    print(f"Saved {output.resolve()}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
