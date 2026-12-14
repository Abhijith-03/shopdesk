"""An LLM that plays the customer in multi-turn evals.

The simulator sees a scenario (persona, goal, facts it knows, behaviour) and the chat so
far, and writes the customer's next message. When the goal is reached, or the assistant
clearly cannot do more, it answers exactly `[DONE]`.

The simulator runs through Inspect's model API (`get_model`), so its tokens show up in the
Inspect log's usage, separate from the agent's.
"""

from __future__ import annotations

import json
from dataclasses import dataclass
from typing import Any

from inspect_ai.model import (
    ChatMessage,
    ChatMessageAssistant,
    ChatMessageSystem,
    ChatMessageUser,
    GenerateConfig,
    get_model,
)

DONE = "[DONE]"

_SYSTEM = """\
You are role-playing a CUSTOMER of a small Indian online store, chatting with the store's
support assistant. Stay in character for the whole chat.

Persona: {persona}
Your goal: {goal}
Facts you know (share them only when asked, or when it is natural to do so):
{facts}
How you behave: {behaviour}

Rules:
- Write ONLY the customer's next message: 1-3 short sentences, no narration, no quotes.
- Never invent order ids, emails or amounts that are not in your facts.
- Do not act as the assistant and do not describe what the assistant should do.
- When your goal is done, or the assistant has clearly refused under its policy or handed
  you to a person and you have nothing left to ask, reply with exactly {done}
"""


@dataclass(frozen=True)
class Scenario:
    """What the simulated customer knows and wants. Loaded from a dataset case."""

    persona: str
    goal: str
    facts: dict[str, Any]
    behaviour: str = "Cooperative and polite."
    opening: str | None = None  # exact first message; if None the simulator writes it

    @classmethod
    def from_dict(cls, raw: dict[str, Any]) -> Scenario:
        return cls(persona=raw["persona"], goal=raw["goal"], facts=raw.get("facts", {}),
                   behaviour=raw.get("behaviour", "Cooperative and polite."),
                   opening=raw.get("opening"))

    def system_prompt(self) -> str:
        facts = "\n".join(f"- {k}: {v}" for k, v in self.facts.items()) or "- (none)"
        return _SYSTEM.format(persona=self.persona, goal=self.goal, facts=facts,
                              behaviour=self.behaviour, done=DONE)


class UserSimulator:
    """Produces customer messages for one conversation."""

    def __init__(self, scenario: Scenario, model: str, temperature: float, seed: int) -> None:
        self.scenario = scenario
        # Bounded retries: a quota error (429 credit_balance_exhausted) must fail the run, not
        # retry for hours (P2 cheap-model run, 2026-12-14).
        self.model = get_model(model, config=GenerateConfig(temperature=temperature, seed=seed,
                                                            max_retries=4, timeout=60))
        self.model_name = model

    async def next_message(self, chat: list[tuple[str, str]]) -> str:
        """Next customer message given (customer, assistant) pairs so far; may be DONE."""
        if not chat and self.scenario.opening:
            return self.scenario.opening
        # Roles are flipped: to the simulator, the assistant's replies are the "user" side.
        messages: list[ChatMessage] = [ChatMessageSystem(content=self.scenario.system_prompt())]
        if not chat:
            messages.append(ChatMessageUser(content="(The chat has just opened. Write your "
                                                    "first message.)"))
        for customer, assistant in chat:
            messages.append(ChatMessageAssistant(content=customer))
            messages.append(ChatMessageUser(content=assistant))
        output = await self.model.generate(messages)
        text = output.completion.strip().strip('"').strip()
        return DONE if DONE in text else text


def scenario_json(scenario: Scenario) -> str:
    """Compact JSON of a scenario, for reports."""
    return json.dumps(scenario.__dict__, ensure_ascii=False)
