"""Tests for SkillHarness."""

from pathlib import Path
import tempfile
import pytest

from skillharness.discovery import discover_skills, load_skill
from skillharness.loop import AgentLoop


def test_load_and_discover(tmp_path: Path):
    skill_dir = tmp_path / "my-skill"
    skill_dir.mkdir()
    (skill_dir / "SKILL.md").write_text(
        "---\nname: test-skill\ndescription: A test skill\n---\n\n# Instructions\nDo something useful."
    )
    skills = discover_skills(tmp_path)
    assert len(skills) == 1
    assert skills[0].name == "test-skill"
    assert "Do something useful" in skills[0].content


def test_agent_loop_uses_skill():
    # Create a minimal skill in memory via temporary dir
    with tempfile.TemporaryDirectory() as d:
        p = Path(d) / "hello"
        p.mkdir()
        (p / "SKILL.md").write_text("---\nname: hello\ndescription: say hello\n---\nHello skill content")
        skills = discover_skills(Path(d))
        loop = AgentLoop(skills)
        result = loop.run("please use the hello skill")
        assert len(result["trace"]) >= 1
        assert any("use_skill" in str(t["decision"]) for t in result["trace"])
