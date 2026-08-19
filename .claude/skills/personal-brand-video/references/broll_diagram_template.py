"""Template: clean technical/schematic diagrams for B-roll (advanced path, step 5 of SKILL.md).

Copy this file to scripts/generate_<slug>_broll.py, rename OUT's slug, then add one
function per concept you need to illustrate (call save(fig, "vN_..png") at the end of
each). One script per video - don't try to make this generic/shared across videos,
each niche's diagrams look different enough that a shared helper isn't worth it.

Annotation safe zones (axes-fraction from bottom of a 720x1280 frame, verified across
many renders - ax.text(..., transform=ax.transAxes, ...)):
  y > 0.86        -> safe for a top-corner label (e.g. a small kicker/badge)
  y = 0.708-0.86  -> FORBIDDEN: this is where the compose_video.py text-overlay band
                     (BAND_Y 14% + BAND_H) sits when a scene also has a big overlay -
                     annotation here gets covered/blurred
  y = 0.20-0.65    -> safe for the main annotation box + arrow (middle of the chart)
  y < 0.15-0.18    -> FORBIDDEN: caption/subtitle band at the bottom of the frame

Always render the actual video afterwards and pull a frame at the timestamps that have
an overlay/annotation (ffmpeg -ss <t> -frames:v 1) to check it by eye - don't trust the
code alone.
"""
from pathlib import Path
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch, Circle
from PIL import Image

W, H, DPI = 1080, 1920, 160
BG, PANEL, TEXT, MUTED = "#0f1420", "#1b2333", "#f4f7fb", "#9da9ba"
GREEN, RED, YELLOW, BLUE = "#23c483", "#ff5c68", "#ffd447", "#4da3ff"

OUT = Path(__file__).resolve().parents[1] / "workspace/charts/<slug>"  # <-- rename slug
# NOTE: parents[1] assumes this file lives at scripts/generate_<slug>_broll.py (its
# copy destination). If you run it in place from references/, this path is wrong.
OUT.mkdir(parents=True, exist_ok=True)


def save(fig, name: str):
    p = OUT / name
    fig.savefig(p, dpi=DPI, facecolor=BG)
    plt.close(fig)
    Image.open(p).convert("RGB").resize((W, H), Image.Resampling.LANCZOS).save(p)
    print(f"OK {name}")


def base(kicker: str, title: str, subtitle: str):
    """Fixed header on every image: small yellow kicker, bold white title, muted subtitle.
    No auto-wrap on title - keep it <= ~34 chars at fontsize 17 or it overflows the
    right margin; shorten the subtitle instead of the title if it's too long."""
    fig = plt.figure(figsize=(W / DPI, H / DPI), facecolor=BG)
    fig.text(.08, .952, kicker.upper(), color=YELLOW, fontsize=12, fontweight="bold")
    fig.text(.08, .912, title.upper(), color=TEXT, fontsize=17, fontweight="bold")
    fig.text(.08, .882, subtitle, color=MUTED, fontsize=9)
    ax = fig.add_axes([0, 0, 1, 1])
    ax.axis("off")
    ax.set_xlim(0, 1)
    ax.set_ylim(0, 1)
    return fig, ax


def panel(ax, edge_color: str):
    """Rounded panel that holds the main illustration. Edge color follows theme:
    red = warning/decline, green = positive/growth, yellow = neutral."""
    ax.add_patch(FancyBboxPatch(
        (.10, .27), .80, .43, boxstyle="round,pad=.018,rounding_size=.025",
        facecolor=PANEL, edgecolor=edge_color, linewidth=2
    ))


def example_concept():
    """Example: replace with a real concept for this video. Draw the main illustration
    (a schematic line/shape, NOT a fake candlestick chart) inside the panel, label the
    key points, and end with one bold conclusion line under the panel."""
    fig, ax = base("Kicker ngắn", "Tên khái niệm", "Mô tả phụ 1 dòng")
    panel(ax, GREEN)
    ax.plot([.2, .4, .6, .8], [.4, .55, .45, .6], color=YELLOW, linewidth=5)
    ax.text(.5, .21, "CÂU KẾT LUẬN", color=GREEN, fontsize=16, fontweight="bold", ha="center")
    save(fig, "v_example_concept.png")


def gift(n: str = "00"):
    """Shared free-gift/lead-magnet slide, reused as-is across every video for a given
    brand - only change the kicker/title/copy text and the file number prefix `n`."""
    fig, ax = base("Quà tặng miễn phí", "Tên bộ quà tặng", "Mô tả ngắn quà tặng")
    panel(ax, GREEN)
    items = [("MỤC 1", "DÒNG 2", BLUE), ("MỤC 2", "DÒNG 2", YELLOW), ("MỤC 3", "DÒNG 2", GREEN)]
    for i, (a, b, c) in enumerate(items):
        x = .18 + i * .225
        ax.add_patch(FancyBboxPatch((x, .39), .18, .20, boxstyle="round,pad=.018",
                                     facecolor="#243047", edgecolor=c, linewidth=2))
        ax.text(x + .09, .51, a, color=TEXT, fontsize=10, fontweight="bold", ha="center")
        ax.text(x + .09, .46, b, color=c, fontsize=9, fontweight="bold", ha="center")
        ax.add_patch(Circle((x + .09, .42), .015, facecolor=c))
    ax.text(.5, .21, "COMMENT NHẬN QUÀ", color=GREEN, fontsize=16, fontweight="bold", ha="center")
    save(fig, f"v{n}_gift_pack.png")


if __name__ == "__main__":
    example_concept()
    # gift()
