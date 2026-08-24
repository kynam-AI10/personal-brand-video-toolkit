# Global Forex visual system

Reference studied: https://www.instagram.com/forex.rr/

The goal is to reproduce the recognizable educational design language while using original branding, wording and chart geometry.

## Observed reference traits

- Instagram carousel images are square; inspected source assets were 3264x3264 and 1500x1500.
- White canvas with generous margins.
- Very large uppercase black headline near the top.
- Narrow uppercase subtitle when a comparison needs context.
- Realistic red/green candlesticks with minimal axes and grid.
- Pale green/red horizontal zones, black lines, dotted leader lines, red/green arrows and circles.
- Explanations are uppercase, compact and placed near the chart feature.
- Footer uses a small centered brand mark.
- Carousels combine multiple technical explanations inside one swipe post.

## Our adaptation

- Master carousel: 1080x1080 PNG, 2–10 slides, default 4–7.
- Master Reel: 720x1280 final video; technical image masters may render at 1080x1920 and are scaled by FFmpeg.
- Use the channel's own wordmark and handle. Never use the RR monogram, `FOREX` footer logo or their watermark.
- Recreate concepts from original research/briefs, not from their exact slide copy.
- Use deterministic specs for candlesticks and annotations so the carousel and video can share the same chart logic.

## Relationship between Reel and carousel

```text
one research brief
├── Reel: hook → narration → avatar → B-roll → captions → final.mp4
└── Carousel: cover → mechanism → example → invalidation → checklist/CTA
```

The Reel follows the proven anh Công editing rhythm. The carousel is a separate reading experience, not screenshots or subtitles taken from the Reel.

## Color defaults

| Role | Color |
|---|---|
| Ink/headline | `#111318` |
| Bull candle | `#169B55` |
| Bear candle | `#E3342F` |
| Support/demand | `#99EE83` with transparency |
| Resistance/supply | `#F4A3A3` with transparency |
| Alert/circle | `#D61F1F` |
| Muted text | `#5B6472` |

## Typography

Use a bold condensed-looking uppercase display face for headlines and a clean sans-serif for explanations. The packaged renderer currently uses DejaVu Sans Black/Bold for portability; replace it with the approved brand font only after testing all English characters and measuring layout again.
