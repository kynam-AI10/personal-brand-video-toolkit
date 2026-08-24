---
name: forex-broll-image
description: Create white-background annotated candlestick infographic B-roll for Forex videos, matching the clean RR-style reference language without copying its logo or watermark. Use for support/resistance, break-and-retest, market structure, patterns, entries and other technical narration. Do not use for real-world events or decorative stock scenes.
---

# Forex B-roll Image

Create a technically accurate, phone-readable PNG that can be inserted as a `type: chart` slot by `compose_video.py`.

## Default approach

Use `scripts/generate_forex_broll.py` with a per-asset JSON spec. Start from `templates/broll_spec.example.json`; never overwrite the shared example. Save the copied spec beside the video project and save the output PNG under `workspace/charts/<slug>/<slot_name>.png`.

When the intended visual language is ambiguous, inspect `assets/reference-good-setup.png` as the approved style reference. Do not treat its exact candle sequence or wording as a reusable template.

The visual language is fixed unless the brand config says otherwise:

- White background, bold black English headline.
- Green/red candlesticks with thin wicks.
- Black structure/trend lines, pale green zones, restrained red circles/arrows.
- Short uppercase labels placed beside the relevant price action.
- Small schematic inset only when it reinforces the same mechanism.
- Channel name and handle only; no third-party logo or watermark.

Read [references/spec-schema.md](references/spec-schema.md) before authoring a new spec.

## Accuracy workflow

1. Extract one mechanism from the narration. One image should teach one core idea.
2. Define the intended price sequence with `series.anchors`.
3. Add only annotations justified by the generated geometry.
4. Render deterministically and inspect at original resolution.
5. Correct label overlap, arrow targets, invalid market structure or unreadable text by editing the spec and rendering again.
6. Add the resulting filename to `broll_slots.json` as `type: chart`.

Use image generation only when the visual is conceptual rather than technical. If it contains exact labels, levels, patterns or relationships, the deterministic renderer is the source of truth.

## Completion criteria

- Output dimensions match the spec and video orientation.
- Labels are correct international English with no text clipped.
- Candles support the claimed pattern.
- No copied branding, watermark or decorative logo.
- The main idea is understandable within roughly two seconds on a phone.
