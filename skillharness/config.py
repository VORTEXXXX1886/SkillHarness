"""Configuration loading for SkillHarness."""

import os
from pathlib import Path
from typing import Optional, Dict, Any
import json


class Config:
    def __init__(self, data: Optional[Dict[str, Any]] = None):
        self.data = data or {}

    @classmethod
    def load(cls, path: Optional[Path] = None) -> "Config":
        path = path or Path("skillharness.toml")
        if path.exists() and path.suffix == ".toml":
            try:
                import tomllib
            except ImportError:
                import tomli as tomllib  # type: ignore
            with path.open("rb") as f:
                return cls(tomllib.load(f))
        # Fallback to env / defaults
        return cls({
            "model": {
                "name": os.getenv("SKILLHARNESS_MODEL", "gpt-4o-mini"),
                "base_url": os.getenv("SKILLHARNESS_BASE_URL", "https://api.openai.com/v1"),
                "api_key": os.getenv("OPENAI_API_KEY") or os.getenv("API_KEY"),
            },
            "skills": {
                "path": os.getenv("SKILLHARNESS_SKILLS", "skills"),
            },
            "loop": {
                "max_steps": int(os.getenv("SKILLHARNESS_MAX_STEPS", "8")),
            },
        })

    def get(self, key: str, default=None):
        keys = key.split(".")
        val = self.data
        for k in keys:
            if isinstance(val, dict):
                val = val.get(k)
            else:
                return default
        return val if val is not None else default
