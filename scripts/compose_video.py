"""
Compose final video: avatar + B-roll slots + big text overlays + captions (ASS) + footer text.

B-roll source resolution per slot (in priority order, depends on slot "type"):
  type="chart"  (default): chartanimator/<slot>.mp4 (animated) -> <slot>.png (mplfinance fallback)
  type="pexels":            pexels/<slot>.mp4 (downloaded stock clip)

Usage:
  python compose_video.py <avatar.mp4> <broll_slots.json> <chart_dir> <captions.ass> <footer_text> <output.mp4> [text_overlays.json]
"""

import sys, os, json, subprocess, shutil
from dotenv import load_dotenv

load_dotenv()

if sys.stdout.encoding and sys.stdout.encoding.lower() != "utf-8":
    sys.stdout.reconfigure(encoding="utf-8")
if sys.stderr.encoding and sys.stderr.encoding.lower() != "utf-8":
    sys.stderr.reconfigure(encoding="utf-8")

FPS, W, H = 25, 720, 1280

OVERLAY_COLORS = {
    "red":    "0xE53935",
    "yellow": "0xFDD835",
    "green":  "0x43A047",
    "white":  "0xFFFFFF",
}


def ffprobe_duration(path: str) -> float:
    out = subprocess.run(
        ["ffprobe", "-v", "quiet", "-show_entries", "format=duration", "-of", "csv=p=0", path],
        capture_output=True, text=True, encoding="utf-8", errors="replace"
    )
    return float(out.stdout.strip())


def find_broll_source(slot_name: str, chart_dir: str, slot_type: str = "chart") -> str:
    if slot_type == "pexels":
        pexels_path = os.path.join(chart_dir, "pexels", f"{slot_name}.mp4")
        if os.path.exists(pexels_path):
            return pexels_path
        raise FileNotFoundError(f"No Pexels clip found for slot '{slot_name}' in {chart_dir}/pexels/")

    mp4_path = os.path.join(chart_dir, "chartanimator", f"{slot_name}.mp4")
    png_path = os.path.join(chart_dir, f"{slot_name}.png")
    if os.path.exists(mp4_path):
        return mp4_path
    if os.path.exists(png_path):
        return png_path
    raise FileNotFoundError(f"No B-roll source found for slot '{slot_name}' in {chart_dir}")


def normalize_broll_clip(source_path: str, target_duration: float, output_path: str):
    """Normalize any PNG or MP4 source into a 720x1280/25fps clip of exact target_duration."""
    ext = os.path.splitext(source_path)[1].lower()

    if ext in (".png", ".jpg", ".jpeg"):
        cmd = [
            "ffmpeg", "-y", "-loop", "1", "-t", f"{target_duration}", "-i", source_path,
            "-vf", f"scale={W}:{H},setsar=1,fps={FPS}",
            "-c:v", "libx264", "-preset", "ultrafast", "-pix_fmt", "yuv420p", output_path
        ]
    elif ext == ".mp4":
        src_dur = ffprobe_duration(source_path)
        if src_dur >= target_duration:
            cmd = [
                "ffmpeg", "-y", "-i", source_path, "-t", f"{target_duration}",
                "-vf", f"scale={W}:{H},setsar=1,fps={FPS}",
                "-an", "-c:v", "libx264", "-preset", "ultrafast", "-pix_fmt", "yuv420p", output_path
            ]
        else:
            pad = target_duration - src_dur
            cmd = [
                "ffmpeg", "-y", "-i", source_path,
                "-vf", f"scale={W}:{H},setsar=1,fps={FPS},tpad=stop_mode=clone:stop_duration={pad}",
                "-t", f"{target_duration}",
                "-an", "-c:v", "libx264", "-preset", "ultrafast", "-pix_fmt", "yuv420p", output_path
            ]
    else:
        raise ValueError(f"Unsupported B-roll source extension: {ext}")

    result = subprocess.run(cmd, capture_output=True, text=True, encoding="utf-8", errors="replace")
    if result.returncode != 0:
        raise RuntimeError(f"ffmpeg normalize failed for {source_path}:\n{result.stderr[-1500:]}")


def escape_drawtext(text: str) -> str:
    """Escape text for ffmpeg drawtext filter (colon, quote, backslash).
    NOTE: '%' is NOT escaped here - drawtext is used with expansion=none
    (see build_text_overlay_filters), which lets '%' pass through literally.
    Escaping it as \\% causes a "Stray %" parse error that silently drops
    the whole filter (confirmed via isolated ffmpeg test)."""
    return (text.replace("\\", "\\\\").replace(":", "\\:")
                .replace("'", "\\'"))


def wrap_overlay_text(text: str, max_chars_per_line: int = 16) -> str:
    """Wrap every logical line so manual line breaks cannot overflow the frame."""
    wrapped_lines = []
    for source_line in text.splitlines() or [text]:
        words = source_line.split()
        current, current_len = [], 0
        for word in words:
            add_len = len(word) + (1 if current else 0)
            if current and current_len + add_len > max_chars_per_line:
                wrapped_lines.append(" ".join(current))
                current, current_len = [word], len(word)
            else:
                current.append(word)
                current_len += add_len
        if current:
            wrapped_lines.append(" ".join(current))
    return "\n".join(wrapped_lines)


BAND_Y = int(H * 0.14)  # top of the dark banner band
BAND_H = 195             # fixed band height, fits up to 2 lines at fontsize 60
STRIPE_W = 10             # left accent stripe width
def ffmpeg_font_path() -> str:
    """Resolve a portable drawtext font path and escape the Windows drive colon."""
    configured = os.getenv("VIDEO_FONT_BOLD", "").strip()
    candidates = [
        configured,
        r"C:\Windows\Fonts\Montserrat-ExtraBold.ttf",
        "/usr/share/fonts/truetype/montserrat/Montserrat-ExtraBold.ttf",
        "/Library/Fonts/Montserrat-ExtraBold.ttf",
    ]
    for candidate in candidates:
        if candidate and os.path.exists(candidate):
            return os.path.abspath(candidate).replace("\\", "/").replace(":", "\\:")
    raise FileNotFoundError(
        "Montserrat ExtraBold was not found. Set VIDEO_FONT_BOLD in .env or the shell environment."
    )


def build_text_overlay_filters(text_overlays: list[dict], prev_label: str) -> tuple[list[str], str]:
    """Big bold key-callout text styled as a banner: full-width dark
    translucent band + colored left accent stripe + centered text (inspired
    by the reference "SheFinance" style) instead of a tight box around text.
    Each entry: {text, start, end, color (optional, default 'yellow')}.
    "text" may contain manual newlines for hand-tuned line breaks; otherwise
    auto-wrapped. NOTE: avoid scheduling overlays during a chart B-roll slot
    that already has its own baked-in title text - causes overlap/redundancy."""
    parts = []
    font_bold = ffmpeg_font_path()
    for i, ov in enumerate(text_overlays):
        color = OVERLAY_COLORS.get(ov.get("color", "yellow"), OVERLAY_COLORS["yellow"])
        raw = wrap_overlay_text(ov["text"].upper())
        # Multi-line needs an ACTUAL newline byte in the text (confirmed via
        # isolated ffmpeg test) - the literal 2-char "\n" escape sequence is
        # NOT interpreted as a line break by drawtext, it just prints "n".
        text = escape_drawtext(raw)
        enable = f"between(t,{ov['start']},{ov['end']})"

        # Band grows with extra lines beyond 2 so tall (3+ line) overlays
        # stay fully backed by the dark band instead of spilling above it.
        line_count = raw.count("\n") + 1
        band_h = BAND_H if line_count <= 2 else BAND_H + (line_count - 2) * 80

        band_label = f"bnd{i+1}"
        stripe_label = f"stp{i+1}"
        out_label = f"ovl{i+1}"

        # 1) full-width dark translucent banner band
        parts.append(
            f"[{prev_label}]drawbox=x=0:y={BAND_Y}:w=iw:h={band_h}:"
            f"color=black@0.55:thickness=fill:enable='{enable}'[{band_label}]"
        )
        # 2) colored accent stripe on the left edge of the band
        parts.append(
            f"[{band_label}]drawbox=x=0:y={BAND_Y}:w={STRIPE_W}:h={band_h}:"
            f"color={color}@1.0:thickness=fill:enable='{enable}'[{stripe_label}]"
        )
        # 3) text, left-aligned past the stripe, vertically centered in the band
        parts.append(
            f"[{stripe_label}]drawtext=text='{text}':fontfile='{font_bold}':fontsize=60:fontcolor={color}:"
            f"expansion=none:"
            f"borderw=5:bordercolor=black@0.95:"
            f"shadowcolor=black@0.75:shadowx=3:shadowy=3:"
            f"x={STRIPE_W}+28:y={BAND_Y}+({band_h}-text_h)/2:line_spacing=12:"
            f"enable='{enable}'[{out_label}]"
        )
        prev_label = out_label
    return parts, prev_label


def compose(avatar_path: str, slots: list[dict], chart_dir: str,
            captions_ass: str, footer_text: str, output_path: str,
            text_overlays: list[dict] | None = None):
    # Use absolute paths throughout - subprocess cwd is changed at render time
    # (needed so the subtitles filter can use a bare relative filename).
    avatar_path = os.path.abspath(avatar_path)
    chart_dir = os.path.abspath(chart_dir)
    captions_ass = os.path.abspath(captions_ass)
    output_path = os.path.abspath(output_path)

    tmp_dir = os.path.join(os.path.dirname(output_path), "_tmp")
    os.makedirs(tmp_dir, exist_ok=True)

    print(f"[1] Normalizing {len(slots)} B-roll slots...")
    chart_clips = []
    for i, slot in enumerate(slots):
        source = find_broll_source(slot["name"], chart_dir, slot.get("type", "chart"))
        dur = slot["end"] - slot["start"]
        clip_path = os.path.join(tmp_dir, f"c{i+1}.mp4")
        normalize_broll_clip(source, dur, clip_path)
        chart_clips.append(clip_path)
        if "pexels" in source:
            kind = "Pexels stock"
        elif "chartanimator" in source:
            kind = "ChartAnimator MP4"
        else:
            kind = "mplfinance PNG"
        print(f"  Slot '{slot['name']}' [{kind}] -> {dur:.1f}s")

    print("[2] Building ffmpeg filter graph...")
    inputs = ["-i", avatar_path]
    for clip in chart_clips:
        inputs += ["-i", clip]

    filter_parts = []
    for i, slot in enumerate(slots):
        filter_parts.append(f"[{i+1}:v]setpts=PTS-STARTPTS+{slot['start']}/TB[c{i+1}]")

    prev = "0:v"
    for i, slot in enumerate(slots):
        out_label = f"v{i+1}"
        filter_parts.append(
            f"[{prev}][c{i+1}]overlay=0:0:enable='between(t,{slot['start']},{slot['end']})'[{out_label}]"
        )
        prev = out_label

    if text_overlays:
        print(f"  Adding {len(text_overlays)} big text overlay(s)...")
        overlay_parts, prev = build_text_overlay_filters(text_overlays, prev)
        filter_parts.extend(overlay_parts)

    # Copy captions.ass next to output so the subtitles filter can use a
    # relative filename (avoids Windows drive-colon escaping issues).
    captions_local = os.path.join(os.path.dirname(output_path), os.path.basename(captions_ass))
    if os.path.abspath(captions_local) != os.path.abspath(captions_ass):
        shutil.copy(captions_ass, captions_local)

    filter_parts.append(f"[{prev}]subtitles={os.path.basename(captions_local)}[vsub]")
    filter_parts.append(
        f"[vsub]drawtext=text='{footer_text}':fontsize=24:fontcolor=white@0.85:"
        f"x=(w-text_w)/2:y=h-40:box=1:boxcolor=black@0.4:boxborderw=6[vfinal]"
    )
    filter_complex = ";".join(filter_parts)

    cmd = (
        ["ffmpeg", "-y"] + inputs +
        ["-filter_complex", filter_complex,
         "-map", "[vfinal]", "-map", "0:a",
         "-c:v", "libx264", "-preset", "fast", "-crf", "22",
         "-c:a", "aac", "-b:a", "128k",
         "-movflags", "+faststart",
         os.path.basename(output_path)]
    )

    print("[3] Rendering...")
    result = subprocess.run(cmd, cwd=os.path.dirname(output_path), capture_output=True, text=True, encoding="utf-8", errors="replace")
    if result.returncode != 0:
        raise RuntimeError(f"ffmpeg compose failed:\n{result.stderr[-3000:]}")

    shutil.rmtree(tmp_dir, ignore_errors=True)
    print(f"\nDone! Output: {output_path}")


if __name__ == "__main__":
    avatar_path  = sys.argv[1]
    slots_file   = sys.argv[2]
    chart_dir    = sys.argv[3]
    captions_ass = sys.argv[4]
    footer_text  = sys.argv[5]
    output_path  = sys.argv[6]
    overlays_file = sys.argv[7] if len(sys.argv) > 7 else None

    with open(slots_file, encoding="utf-8") as f:
        slots = json.load(f)["slots"]

    text_overlays = None
    if overlays_file and os.path.exists(overlays_file):
        with open(overlays_file, encoding="utf-8") as f:
            text_overlays = json.load(f)["overlays"]

    compose(avatar_path, slots, chart_dir, captions_ass, footer_text, output_path, text_overlays)
