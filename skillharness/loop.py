"""Minimal, transparent agent loop that can use discovered skills and a real model."""

import json
from typing import List, Dict, Any, Optional, Callable
from .discovery import Skill
from .models import ModelClient


class AgentLoop:
    """
    A simple, educational agent loop with optional real model support.

    - By default uses a deterministic keyword matcher (offline, no API key).
    - Pass a ModelClient (or any callable) to use local or cloud models.
    """

    def __init__(
        self,
        skills: List[Skill],
        model: Optional[Callable] = None,
        model_client: Optional[ModelClient] = None,
    ):
        self.skills = {s.name: s for s in skills}
        self.model_client = model_client
        if model is not None:
            self.model = model
        elif model_client is not None:
            self.model = self._model_client_wrapper
        else:
            self.model = self._default_model

    def list_skills(self) -> List[Dict[str, str]]:
        return [{"name": s.name, "description": s.description} for s in self.skills.values()]

    def get_skill_content(self, name: str) -> Optional[str]:
        skill = self.skills.get(name)
        return skill.content if skill else None

    def run(self, user_goal: str, max_steps: int = 5) -> Dict[str, Any]:
        """Run a transparent loop. Returns a trace of steps."""
        trace = []
        skill_summaries = "\n".join(
            f"- {s.name}: {s.description}" for s in self.skills.values()
        )
        context = f"Goal: {user_goal}\n\nAvailable skills:\n{skill_summaries or '(none)'}"

        for step in range(max_steps):
            decision = self.model(context, self.skills)
            trace.append({"step": step + 1, "decision": decision})

            if decision.get("action") == "done":
                break
            if decision.get("action") == "use_skill":
                skill_name = decision.get("skill")
                content = self.get_skill_content(skill_name) or "(skill not found)"
                context += f"\n\n--- Used skill '{skill_name}' ---\n{content[:800]}"

        return {
            "goal": user_goal,
            "trace": trace,
            "final_context_length": len(context),
        }

    def _default_model(self, context: str, skills: Dict[str, Skill]) -> Dict[str, Any]:
        """Deterministic offline fallback using keyword matching."""
        goal_lower = context.lower()
        for name, skill in skills.items():
            keywords = [name.lower()] + skill.description.lower().split()
            if any(k in goal_lower for k in keywords if len(k) > 3):
                return {"action": "use_skill", "skill": name, "reason": "keyword match"}
        return {"action": "done", "reason": "no matching skill"}

    def _model_client_wrapper(self, context: str, skills: Dict[str, Skill]) -> Dict[str, Any]:
        """Use the real model to decide the next action."""
        if not self.model_client:
            return {"action": "done", "reason": "no model client"}

        skill_list = "\n".join(f"- {n}: {s.description}" for n, s in skills.items())
        system = (
            "You are a careful agent. Decide the next action based on the goal and available skills.\n"
            "Reply with a single JSON object only, no other text:\n"
            '{"action": "use_skill", "skill": "exact-skill-name", "reason": "short reason"}\n'
            "or\n"
            '{"action": "done", "reason": "short reason"}\n'
            "Only use a skill if it is clearly helpful. Prefer done when the goal is satisfied or no skill fits."
        )
        messages = [
            {"role": "system", "content": system},
            {"role": "user", "content": f"Goal and context:\n{context}\n\nSkills:\n{skill_list}"},
        ]
        try:
            raw = self.model_client.chat(messages)
            # Try to extract JSON
            start = raw.find("{")
            end = raw.rfind("}") + 1
            if start != -1 and end > start:
                return json.loads(raw[start:end])
        except Exception:
            pass
        return {"action": "done", "reason": "model response could not be parsed"}
