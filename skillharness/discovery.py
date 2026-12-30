"""Discover and load Agent Skills (SKILL.md format)."""

from pathlib import Path
from typing import Dict, List, Optional
import re


class Skill:
    def __init__(self, path: Path, name: str, description: str, content: str):
        self.path = path
        self.name = name
        self.description = description
        self.content = content

    def __repr__(self) -> str:
        return f"Skill(name={self.name!r}, path={self.path})"


def _parse_frontmatter(text: str) -> Dict[str, str]:
    """Very small YAML-like frontmatter parser for name and description."""
    if not text.startswith("---"):
        return {}
    end = text.find("---", 3)
    if end == -1:
        return {}
    block = text[3:end].strip()
    meta = {}
    for line in block.splitlines():
        if ":" in line:
            key, val = line.split(":", 1)
            meta[key.strip()] = val.strip().strip('"').strip("'")
    return meta


def load_skill(skill_dir: Path) -> Optional[Skill]:
    """Load a single skill from a directory containing SKILL.md."""
    skill_file = skill_dir / "SKILL.md"
    if not skill_file.exists():
        return None
    text = skill_file.read_text(encoding="utf-8")
    meta = _parse_frontmatter(text)
    name = meta.get("name") or skill_dir.name
    description = meta.get("description", "No description provided")
    # Content after frontmatter
    content = text
    if text.startswith("---"):
        end = text.find("---", 3)
        if end != -1:
            content = text[end + 3 :].strip()
    return Skill(skill_dir, name, description, content)


def discover_skills(root: Path) -> List[Skill]:
    """Recursively discover all skills under a directory."""
    skills: List[Skill] = []
    if not root.exists():
        return skills
    for path in root.rglob("SKILL.md"):
        skill = load_skill(path.parent)
        if skill:
            skills.append(skill)
    return skills
