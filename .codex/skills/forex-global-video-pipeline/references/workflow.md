# End-to-end workflow

## Required project files

```text
research/competitors/
  research_brief.json
  research_brief.md
workspace/content/YYYY-MM-DD/slug/
  content_brief.md
  script_scenes.json
  subtitle_phrases.json
  avatar.mp4
  avatar_fast.mp4
  timestamps.json
  captions.ass
  broll_slots.json
  text_overlays.json
  final.mp4
  meta.json
  POST_CONTENT.md
  carousel/
    slide_01.png
    slide_02.png
    carousel_manifest.json
workspace/charts/slug/
  slot_*.png
  pexels/slot_*.mp4
```

## Content brief contract

`content_brief.md` must record the audience problem, at least three research candidates, shared pattern, missing angle, one-sentence promise, hook mechanism, teaching mechanism, visual plan, facts requiring verification, and an originality note.

## Commands

Research:

```powershell
Copy-Item config/competitors.example.json config/competitors.json
python scripts/research_forex_competitors.py --config config/competitors.json
```

HeyGen:

```powershell
python scripts/heygen_generate_multiscene.py "<dir>/script_scenes.json" "<dir>" <slug> "<title>" 0 --avatars "<avatar_ids>" --voice <voice_id>
```

As soon as the command prints a `video_id`, the chargeable job exists. If polling or download fails, do not submit again. Resume it:

```powershell
python scripts/resume_heygen_video.py "<video_id>" "<dir>/avatar.mp4"
```

Speed-up:

```powershell
ffmpeg -i "<dir>/avatar.mp4" -vf "scale=720:1280,setpts=PTS/1.2" -filter:a "atempo=1.2" "<dir>/avatar_fast.mp4"
```

English caption alignment:

```powershell
python scripts/transcribe_align_news.py "<dir>/avatar_fast.mp4" "<dir>/subtitle_phrases.json" "<dir>/timestamps.json" "<dir>/captions.ass" "<dir>/transcript_raw.txt" --language en --model base
```

Technical B-roll:

```powershell
python scripts/generate_forex_broll.py "<dir>/slot_01_spec.json" --output "workspace/charts/<slug>/slot_01.png"
```

Structural validation:

```powershell
python scripts/validate_video_project.py "<dir>" --research-brief research/competitors/research_brief.json
```

Composition:

```powershell
python scripts/compose_video.py "<dir>/avatar_fast.mp4" "<dir>/broll_slots.json" "workspace/charts/<slug>" "<dir>/captions.ass" "@handle" "<dir>/final.mp4" "<dir>/text_overlays.json"
```

Instagram carousel:

```powershell
python scripts/generate_forex_carousel.py "<dir>/carousel_spec.json" --output-dir "<dir>/carousel"
```

## B-roll routing

Use a deterministic chart when narration includes structure, price levels, entries, invalidation, risk/reward, patterns or causal technical explanation. Use stock or real imagery for lifestyle, emotion, trading desk context, institutions and events. Use AI imagery only for conceptual scenes where exact market geometry and text are not factual claims.

## QA

- Research brief passes the validator and is current.
- Every factual claim is supported by verification notes.
- Script is natural international English, not a literal translation.
- Final duration is under the configured maximum.
- Caption phrase match scores are at least 0.85 or manually checked.
- Every B-roll image is readable on a phone and contains no copied logo/watermark.
- Carousel contains 2–10 square 1080x1080 slides with consistent title, chart and footer placement.
- B-roll slots have no unintended gaps or overlaps.
- Representative frame captures show no overflow or caption collision.
- Right-edge labels and circles remain inside the safe area after the B-roll image is scaled to 720x1280.
- `git status` contains no `.env`, token, credential or generated media.
