---
name: forex-global-video-pipeline
description: "Produce a global Forex content package from current competitor research: an English short-form Reel using the existing HeyGen/Whisper/B-roll/FFmpeg pipeline and a matching square Instagram carousel. Use for a complete topic package; use the narrower research, B-roll or carousel skills when only one stage is requested."
---

# Forex Global Video Pipeline

Preserve the proven production sequence used by the personal-brand toolkit. Add two Forex-specific decisions: competitor research is a hard gate before scripting, and technical claims receive deterministic annotated-chart B-roll.

## Entry gate

Do not draft `script_scenes.json` until all are true:

- `research/competitors/research_brief.json` exists and has `script_gate.status` equal to `research_complete`.
- The brief is no more than 7 days old, unless the user knowingly accepts stale research.
- At least three candidate videos have been compared for hook, teaching mechanism, visual language and content gap.
- `content_brief.md` states an original angle. Competitor wording, thumbnails, logos and watermarks are references, not source material to reproduce.

If the gate is not satisfied, invoke `$forex-competitor-research` first.

## Production sequence

1. Convert the selected opportunity into `content_brief.md`.
2. Write a concise English script: hook, one teaching mechanism, example/action, CTA. Target enough spoken text for a final video under 60 seconds after the configured speed-up.
3. Create `script_scenes.json` and `subtitle_phrases.json`.
4. Render the avatar with `scripts/heygen_generate_multiscene.py`. Confirm avatar, voice, aspect ratio and chargeable render before submission.
   Once HeyGen returns a `video_id`, treat the job as submitted. If the terminal or network fails afterward, use `scripts/resume_heygen_video.py`; never resubmit merely to recover the download.
5. Speed up and scale with FFmpeg using the brand config.
6. Align English captions with `scripts/transcribe_align_news.py ... --language en`.
7. Map each narration segment to one of: deterministic Forex chart, licensed stock footage, real-world source imagery, or avatar.
8. For technical structure, use `$forex-broll-image` and save PNGs under `workspace/charts/<slug>/`.
9. Write gap-free `broll_slots.json` and `text_overlays.json`.
10. Run `scripts/validate_video_project.py` before composition.
11. Compose with `scripts/compose_video.py`, then visually inspect representative frames and verify duration/audio/caption alignment.
12. Use `$forex-instagram-carousel` to turn the same content brief into a 2–10 slide square post; default to 4–7 slides.
13. Write `meta.json`, `POST_CONTENT.md` and the carousel caption. Stop before publishing unless the user separately authorizes a publishing workflow.

Read [references/workflow.md](references/workflow.md) when executing the complete pipeline; it contains commands, file contracts and QA criteria.
For a source-controlled example proven end-to-end, inspect `examples/order-flow-from-candles/`. It intentionally excludes media and account IDs.

## Non-negotiable invariants

- Research precedes scripting; research is not retrofitted after a script exists.
- Technical charts must teach the stated mechanism accurately. Decorative candlesticks are not a substitute.
- English labels must be proofread at full resolution.
- Adjacent B-roll slots share exact boundaries; accidental avatar flashes are a failure.
- Never commit tokens, credentials, cookies, raw competitor downloads or rendered media.
- Keep the generated script and visuals original and branded for this channel.
- Reel and carousel share one insight and terminology, but the carousel is not a sentence-by-sentence transcript dump.
