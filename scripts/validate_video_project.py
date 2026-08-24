"""Offline structural QA for one video project before FFmpeg composition."""

from __future__ import annotations

import argparse
import json
import tempfile
from datetime import datetime, timezone
from pathlib import Path


REQUIRED_PROJECT_FILES = [
    "content_brief.md",
    "script_scenes.json",
    "subtitle_phrases.json",
    "broll_slots.json",
    "text_overlays.json",
]


def parse_timestamp(value: str) -> datetime:
    parsed = datetime.fromisoformat(value.replace("Z", "+00:00"))
    if parsed.tzinfo is None:
        parsed = parsed.replace(tzinfo=timezone.utc)
    return parsed.astimezone(timezone.utc)


def validate(project_dir: Path, research_brief: Path, max_research_age_days: int) -> list[str]:
    errors: list[str] = []
    for filename in REQUIRED_PROJECT_FILES:
        if not (project_dir / filename).exists():
            errors.append(f"Missing project file: {filename}")

    if not research_brief.exists():
        errors.append(f"Missing research gate: {research_brief}")
    else:
        brief = json.loads(research_brief.read_text(encoding="utf-8"))
        if brief.get("script_gate", {}).get("status") != "research_complete":
            errors.append("Research brief does not have script_gate.status=research_complete")
        generated_at = brief.get("generated_at")
        if not generated_at:
            errors.append("Research brief has no generated_at timestamp")
        else:
            age = datetime.now(timezone.utc) - parse_timestamp(generated_at)
            if age.days > max_research_age_days:
                errors.append(f"Research brief is stale: {age.days} days old (limit {max_research_age_days})")

    slots_path = project_dir / "broll_slots.json"
    if slots_path.exists():
        slots = json.loads(slots_path.read_text(encoding="utf-8")).get("slots", [])
        for index, slot in enumerate(slots):
            if float(slot["end"]) <= float(slot["start"]):
                errors.append(f"Invalid B-roll duration for slot {slot.get('name', index)}")
            if index and abs(float(slots[index - 1]["end"]) - float(slot["start"])) > 0.02:
                errors.append(f"Gap/overlap between {slots[index - 1].get('name')} and {slot.get('name')}")

    scenes_path = project_dir / "script_scenes.json"
    if scenes_path.exists():
        scenes = json.loads(scenes_path.read_text(encoding="utf-8")).get("scenes", [])
        if not scenes:
            errors.append("script_scenes.json contains no scenes")
        if any(not str(scene.get("text", "")).strip() for scene in scenes):
            errors.append("At least one script scene has empty text")

    return errors


def self_test() -> None:
    now = datetime.now(timezone.utc).isoformat()
    with tempfile.TemporaryDirectory() as temp_dir:
        root = Path(temp_dir)
        project = root / "project"
        project.mkdir()
        (project / "content_brief.md").write_text("# Brief", encoding="utf-8")
        (project / "script_scenes.json").write_text(
            json.dumps({"scenes": [{"label": "hook", "text": "A valid hook."}]}), encoding="utf-8"
        )
        (project / "subtitle_phrases.json").write_text("[]", encoding="utf-8")
        (project / "broll_slots.json").write_text(
            json.dumps({"slots": [
                {"name": "one", "start": 0.0, "end": 3.0, "type": "chart"},
                {"name": "two", "start": 3.0, "end": 6.0, "type": "chart"},
            ]}), encoding="utf-8"
        )
        (project / "text_overlays.json").write_text(json.dumps({"overlays": []}), encoding="utf-8")
        research = root / "research_brief.json"
        research.write_text(
            json.dumps({"generated_at": now, "script_gate": {"status": "research_complete"}}), encoding="utf-8"
        )
        assert validate(project, research, 7) == []
        broken = json.loads((project / "broll_slots.json").read_text(encoding="utf-8"))
        broken["slots"][1]["start"] = 3.5
        (project / "broll_slots.json").write_text(json.dumps(broken), encoding="utf-8")
        assert any("Gap/overlap" in error for error in validate(project, research, 7))
    print("Self-test passed")


def main() -> int:
    parser = argparse.ArgumentParser(description="Validate a Forex video project")
    parser.add_argument("project_dir", type=Path, nargs="?")
    parser.add_argument("--research-brief", type=Path, default=Path("research/competitors/research_brief.json"))
    parser.add_argument("--max-research-age-days", type=int, default=7)
    parser.add_argument("--self-test", action="store_true")
    args = parser.parse_args()
    if args.self_test:
        self_test()
        return 0
    if not args.project_dir:
        parser.error("project_dir is required unless --self-test is used")
    errors = validate(args.project_dir, args.research_brief, args.max_research_age_days)
    if errors:
        for error in errors:
            print(f"ERROR: {error}")
        return 1
    print("Video project structure is valid")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
