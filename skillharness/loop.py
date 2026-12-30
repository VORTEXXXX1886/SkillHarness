"""Improved agent loop with structured decisions and skill context."""

import json
from typing import List, Dict, Any, Optional
from .discovery import Skill
from .models import ModelClient


class AgentLoop:
    def __init__(
        self,
        skills: List[Skill],
        model_client: Optional[ModelClient] = None,
        max_steps: int = 8,
    ):
        self.skills = {s.name: s for s in skills}
        self.model_client = model_client
        self.max_steps = max_steps

    def run(self, user_goal: str) -> Dict[str, Any]:
        trace = []
        messages = self._build_system_messages()
        messages.append({"role": "user", "content": user_goal})

        for step in range(1, self.max_steps + 1):
            if self.model_client:
                decision = self._decide_with_model(messages)
            else:
                decision = self._decide_offline(user_goal, step)

            trace.append({"step": step, "decision": decision})

            if decision.get("action") == "done":
                break

            if decision.get("action") == "use_skill":
                skill_name = decision.get("skill")
                skill = self.skills.get(skill_name)
                if skill:
                    skill_text = f"### Skill: {skill.name}\n{skill.content[:1200]}"
                    messages.append({"role": "assistant", "content": f"Using skill {skill_name}"})
                    messages.append({"role": "user", "content": skill_text})
                else:
                    messages.append({"role": "user", "content": f"Skill {skill_name} not found."})

        final_answer = decision.get("answer") or decision.get("reason") or "Completed."
        return {
            "goal": user_goal,
            "trace": trace,
            "final_answer": final_answer,
            "steps": len(trace),
        }

    def _build_system_messages(self) -> List[Dict[str, str]]:
        skill_list = "\n".join(f"- {n}: {s.description}" for n, s in self.skills.items())
        system = (
            "You are SkillHarness, a careful coding assistant that uses modular skills.\n"
            "Available skills:\n"
            f"{skill_list or '(none)'}\n\n"
            "Reply with a single JSON object only:\n"
            '{"action": "use_skill", "skill": "exact-name", "reason": "why"}\n'
            "or\n"
            '{"action": "done", "reason": "summary", "answer": "final response to the user"}\n'
            "Use a skill only when it clearly helps. Prefer done when you can answer."
        )
        return [{"role": "system", "content": system}]

    def _decide_with_model(self, messages: List[Dict[str, str]]) -> Dict[str, Any]:
        try:
            raw = self.model_client.chat(messages)
            start = raw.find("{")
            end = raw.rfind("}") + 1
            if start != -1 and end > start:
                return json.loads(raw[start:end])
        except Exception as e:
            return {"action": "done", "reason": f"model error: {e}"}
        return {"action": "done", "reason": "could not parse model response"}

    def _decide_offline(self, goal: str, step: int) -> Dict[str, Any]:
        if step > 2:
            return {"action": "done", "reason": "offline limit reached", "answer": "Offline mode completed keyword matching."}
        goal_l = goal.lower()
        for name, skill in self.skills.items():
            if name.lower() in goal_l or any(w in goal_l for w in skill.description.lower().split() if len(w) > 4):
                return {"action": "use_skill", "skill": name, "reason": "keyword match"}
        return {"action": "done", "reason": "no matching skill", "answer": "No suitable skill found in offline mode."}
