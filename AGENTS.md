# Collaboration rules

- Research competitors before drafting a Forex script. A current `research_brief.json` is the evidence gate.
- Keep the production sequence compatible with the existing HeyGen, Whisper, B-roll and FFmpeg scripts.
- Prefer deterministic chart generation for technical claims. Use generated or stock imagery only when exact chart geometry is not required.
- Never commit `.env`, API tokens, OAuth files, browser profiles, cookies, raw downloaded videos or rendered outputs.
- Keep channel-specific IDs and brand copy in local config files derived from the examples under `config/`.
- Treat competitor material as research. Create original wording, chart geometry and branding; do not copy logos, watermarks, scripts or thumbnails verbatim.
- One video project lives under `workspace/content/YYYY-MM-DD/slug/`; generated chart assets live under `workspace/charts/slug/`.
- Before handoff, run the skill validators, offline script tests and the repository secret scan documented in `docs/COLLABORATION.md`.
