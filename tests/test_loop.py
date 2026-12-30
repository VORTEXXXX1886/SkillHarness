"""Additional tests for the agent loop and config."""

from pathlib import Path
from skillharness.discovery import discover_skills
from skillharness.loop import AgentLoop


def test_offline_loop_completes(tmp_path: Path):
    skill_dir = tmp_path / "demo"
    skill_dir.mkdir()
    (skill_dir / "SKILL.md").write_text(
        "---\nname: demo\ndescription: a demonstration skill for testing\n---\nDemo content"
    )
    skills = discover_skills(tmp_path)
    loop = AgentLoop(skills)
    result = loop.run("use the demo skill please")
    assert result["steps"] >= 1
    assert "final_answer" in result
