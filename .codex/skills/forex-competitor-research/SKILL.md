---
name: forex-competitor-research
description: Research global Forex YouTube competitors with Apify and convert performance data into an original script-ready content brief. Use before selecting a Forex video topic or whenever the existing research brief is missing or stale. Do not use merely to write a script from an already approved current brief.
---

# Forex Competitor Research

Create evidence for topic selection; do not create the production script.

## Workflow

1. Copy `config/competitors.example.json` to the ignored local file `config/competitors.json` and update the channel list.
2. Use at least five relevant global channels when making a durable content plan; two channels are acceptable only for a quick prototype.
3. Run `scripts/research_forex_competitors.py --config config/competitors.json`.
4. Review candidates by format-relative performance and views/day. Do not compare raw views across differently sized channels without normalization.
5. For at least three candidates, inspect the actual video/transcript and record hook, structure, proof, pacing, visuals and CTA.
6. Identify a content gap and write `content_brief.md` in the new video folder.
7. Confirm the brief proposes original wording and visual geometry before handing off to `$forex-global-video-pipeline`.

Read [references/methodology.md](references/methodology.md) when choosing competitors or evaluating candidates.

## Output boundary

Required outputs are `research_brief.json`, `research_brief.md` and one `content_brief.md` for the selected topic. A list of high-view titles alone is not sufficient research.

Do not scrape private data, bypass access controls, or publish/modify external content. Apify calls consume platform quota; run them only when research was requested or the pipeline gate requires refresh.
