---
name: forex-instagram-carousel
description: Turn an approved Forex content brief into a 2–10 slide square Instagram carousel using the white-background, bold-title, annotated-candlestick visual language studied from forex.rr, with original branding and chart geometry. Use for Instagram swipe posts; do not use for Reel composition or generic photo carousels.
---

# Forex Instagram Carousel

Create a 1080x1080 educational carousel that belongs to the same content system as the Reel. Use the same insight and brand, but rewrite slide copy for swipe reading instead of copying video captions.

## Source requirement

Start only from an approved `content_brief.md`. When the carousel accompanies a Reel, both outputs must share the same promise, mechanism and terminology. The carousel may add detail that would make the sub-60-second Reel too dense.

## Visual system

- Square white canvas.
- Large uppercase black title at the top.
- Optional narrow uppercase subtitle.
- Red/green candles, black structural lines, pale green support/demand and pale red resistance/supply zones.
- Dotted/solid arrows and very short labels attached to the exact chart feature.
- Compact uppercase explanation blocks, not long paragraphs.
- Original channel wordmark/handle centered at the bottom.
- No imitation of the RR logo, watermark, exact candle sequence or exact copy.

## Slide architecture

Use 4–7 slides by default; Instagram supports 2–10.

1. Hook/cover: topic plus strongest chart visual.
2. Definition or misconception.
3. Mechanism, comparison or annotated example.
4. Confirmation/invalid condition.
5. Practical checklist or application.
6. Optional recap.
7. CTA: save, share or view the related Reel.

The cover should teach enough to earn a pause, not merely display a title. Each middle slide should explain one visual relationship.

Use `assets/reference-carousel-slide.png` as the approved golden reference for spacing, chart density and footer placement when a new slide looks inconsistent.

## Execution

1. Copy `templates/carousel_spec.example.json` beside the video project.
2. Replace brand copy, slide wording, price series and annotations.
3. Run `python scripts/generate_forex_carousel.py <spec> --output-dir <project>/carousel`.
4. Inspect every slide at full size and at phone-thumbnail size.
5. Correct chart logic, clipping, reading order and repeated wording.
6. Deliver `slide_01.png` through `slide_N.png`, `carousel_manifest.json` and the Instagram caption.

Read [references/carousel-standard.md](references/carousel-standard.md) for the content-to-slide transformation and QA rubric.
