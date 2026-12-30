"""Minimal, transparent agent loop that can use discovered skills."""

from typing import List, Dict, Any, Optional
from .discovery import Skill


class AgentLoop:
    """
    A simple, educational agent loop.

    This is intentionally minimal so the control flow is easy to read and audit.
    It does not call external models by default; you can inject a model callable.
    """

    def __init__(self, skills: List[Skill], model: Optional[callable] = None):
        self.skills = {s.name: s for s in skills}
        self.model = model or self._default_model

    def list_skills(self) -> List[Dict[str, str]]:
        return [{"name": s.name, "description": s.description} for s in self.skills.values()]

    def get_skill_content(self, name: str) -> Optional[str]:
        skill = self.skills.get(name)
        return skill.content if skill else None

    def run(self, user_goal: str, max_steps: int = 5) -> Dict[str, Any]:
        """
        Run a transparent loop. Returns a trace of steps.
        In the default model, it simply selects a relevant skill if any.
        """
        trace = []
        context = f"Goal: {user_goal}\nAvailable skills: {list(self.skills.keys())}"

        for step in range(max_steps):
            decision = self.model(context, self.skills)
            trace.append({"step": step + 1, "decision": decision})

            if decision.get("action") == "done":
                break
            if decision.get("action") == "use_skill":
                skill_name = decision.get("skill")
                content = self.get_skill_content(skill_name)
                context += f"\n\nUsed skill '{skill_name}':\n{content[:500] if content else 'not found'}..."

        return {"goal": user_goal, "trace": trace, "final_context_length": len(context)}

    def _default_model(self, context: str, skills: Dict[str, Skill]) -> Dict[str, Any]:
        """Deterministic fallback that picks a skill if the goal mentions keywords."""
        goal_lower = context.lower()
        for name, skill in skills.items():
            if name.lower() in goal_lower or any(w in goal_lower for w in skill.description.lower().split()):
                return {"action": "use_skill", "skill": name, "reason": "keyword match"}
        return {"action": "done", "reason": "no matching skill or finished"}
