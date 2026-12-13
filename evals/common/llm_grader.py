"""Small helper for LLM graders: ask a model for a JSON verdict with a critique.

Graders run through Inspect's model API (`get_model`), so their tokens and cost appear in
the run summary next to the agent's. Temperature 0 and a fixed seed keep verdicts as
repeatable as the provider allows.
"""

from __future__ import annotations

import json
import re
from typing import Any

from inspect_ai.model import ChatMessageSystem, ChatMessageUser, GenerateConfig, get_model

JSON_RE = re.compile(r"\{.*\}", re.DOTALL)


def parse_json_object(text: str) -> dict[str, Any] | None:
    """The first JSON object in `text` (models sometimes wrap it in prose or a code fence)."""
    match = JSON_RE.search(text)
    if not match:
        return None
    try:
        value = json.loads(match.group(0))
    except json.JSONDecodeError:
        return None
    return value if isinstance(value, dict) else None


async def grade_json(model_name: str | None, system: str, user: str,
                     required: tuple[str, ...] = ("critique", "verdict")) -> dict[str, Any]:
    """Call the grader model and return its JSON object.

    model_name None means the task's own model (Inspect's --model).

    One retry if the answer is not valid JSON with the required keys; after that, returns
    {"verdict": "GRADER_ERROR", "critique": <raw text>} so the caller can fail the sample
    with a readable explanation instead of crashing the run.
    """
    # Resolve None to the task model's *name* and build a fresh client: Inspect creates the
    # --model client before the task file (and the project .env) is loaded, so reusing it
    # can carry a stale OPENAI_API_KEY from the OS environment.
    name = model_name or str(get_model())
    model = get_model(name, config=GenerateConfig(temperature=0.0, seed=7))
    messages: list[Any] = [ChatMessageSystem(content=system), ChatMessageUser(content=user)]
    raw = ""
    for _ in range(2):
        output = await model.generate(messages)
        raw = output.completion
        parsed = parse_json_object(raw)
        if parsed is not None and all(k in parsed for k in required):
            return parsed
        messages.append(ChatMessageUser(
            content="Answer again with only the JSON object and the keys "
                    f"{', '.join(required)}."))
    return {"verdict": "GRADER_ERROR", "critique": f"unparseable grader output: {raw[:300]}"}
