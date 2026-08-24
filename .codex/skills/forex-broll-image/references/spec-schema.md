# B-roll spec schema

Start from `templates/broll_spec.example.json`.

## Top-level fields

- `output`: default PNG destination; `--output` may override it.
- `canvas`: `width`, `height`, `dpi`. Use 1080x1920 for a high-resolution vertical master.
- `title`, `subtitle`: exact English copy.
- `brand`: original `name` and `handle`.
- `series`: price anchors, number of candles per leg, volatility and deterministic seed.
- `annotations`: zones, trendlines, labels, circles and arrows.
- `inset`: optional normalized line-pattern schematic.

## Coordinate system

The x-coordinate is a candle index. The y-coordinate is a price value in the same units as `series.anchors`. Render once before finalizing annotations because candle count depends on anchors and `candles_per_leg`.

## Annotation contracts

```json
{"start_index": 0, "end_index": 38, "price": 108.5, "height": 1.4, "color": "#99EE83", "label": "SUPPORT ZONE"}
```

```json
{"start_index": 2, "start_price": 128, "end_index": 39, "end_price": 111}
```

```json
{"index": 19, "price": 122.5, "text": "LH"}
```

```json
{"index": 34, "price": 109, "radius_x": 4, "radius_y": 3.5, "color": "#D61F1F"}
```

```json
{"from_index": 23, "from_price": 114.5, "to_index": 27, "to_price": 108.5, "text": "BREAK OF SUPPORT"}
```

## Visual QA

Check that support/resistance remains horizontal, trend labels match the swing sequence, breakout arrows point to the actual break area, retest circles surround the correct candles, and labels do not imply guaranteed future performance.
