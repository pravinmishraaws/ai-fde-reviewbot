"""A scripted stand-in for Bedrock, so tests run offline and free."""

import json
from typing import Any

from strands.models.model import Model


class ScriptedModel(Model):
    """Plays back one scripted turn per model call.

    A turn is either ("text", "...") or ("tool", name, input_dict).
    name may be "*structured*" to call whichever structured-output tool Strands registered.
    """

    def __init__(self, turns: list[tuple]):
        self.turns = list(turns)
        self.calls: list[dict] = []

    def update_config(self, **model_config: Any) -> None:
        pass

    def get_config(self) -> Any:
        return {}

    async def structured_output(self, output_model, prompt, system_prompt=None, **kwargs):
        raise NotImplementedError

    async def stream(self, messages, tool_specs=None, system_prompt=None, **kwargs):
        self.calls.append({"messages": messages, "tool_specs": tool_specs, "system_prompt": system_prompt})
        turn = self.turns.pop(0)
        yield {"messageStart": {"role": "assistant"}}
        if turn[0] == "text":
            yield {"contentBlockDelta": {"delta": {"text": turn[1]}}}
            yield {"contentBlockStop": {}}
            yield {"messageStop": {"stopReason": "end_turn"}}
        else:
            _, name, tool_input = turn
            if name == "*structured*":
                known = {"list_pending_reviews", "submit_recommendation"}
                name = next(s["name"] for s in tool_specs if s["name"] not in known)
            yield {"contentBlockStart": {"start": {"toolUse": {"toolUseId": f"t{len(self.calls)}", "name": name}}}}
            yield {"contentBlockDelta": {"delta": {"toolUse": {"input": json.dumps(tool_input)}}}}
            yield {"contentBlockStop": {}}
            yield {"messageStop": {"stopReason": "tool_use"}}
