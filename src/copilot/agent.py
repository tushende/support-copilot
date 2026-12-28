"""Day 8: a small agent = LLM + tools + loop, written by hand so you can see every step.

Each step:
  1. send the conversation and the tool list to Gemini
  2. if Gemini asks for tools (function calls): run them with run_tool() and add the results
  3. if Gemini answers with text: that is the final answer, stop
A maximum number of steps stops endless loops.
"""

from __future__ import annotations

import json
from dataclasses import dataclass, field
from typing import Any

from . import config
from .llm import client
from .tools import DECLARATIONS, run_tool

SYSTEM = """You are the support agent of an Indian e-commerce company.
Use the tools to get facts about orders, tickets and policies. Never guess an order or ticket status.
If an order or ticket is not found, say so and ask the customer to check the id.
If the customer did not give an id you need, ask for it instead of guessing.
Do not promise refunds, discounts or dates that the tools did not give you.
For questions unrelated to our shop, say politely that you can only help with orders, tickets and our policies.
Answer in at most 80 words, in plain English."""


@dataclass
class Step:
    number: int
    tool_calls: list[dict[str, Any]] = field(default_factory=list)
    text: str = ""


def _tool_config():
    from google.genai import types

    tools = [
        types.Tool(
            function_declarations=[
                types.FunctionDeclaration(
                    name=d["name"], description=d["description"], parameters_json_schema=d["parameters"]
                )
                for d in DECLARATIONS
            ]
        )
    ]
    kw: dict[str, Any] = {
        "system_instruction": SYSTEM,
        "temperature": 0.2,
        "tools": tools,
        # We run the loop ourselves, so the SDK must NOT call the functions automatically.
        "automatic_function_calling": types.AutomaticFunctionCallingConfig(disable=True),
    }
    if config.THINKING_LEVEL:
        level: Any = config.THINKING_LEVEL  # the SDK accepts the plain text "low", "high"...
        kw["thinking_config"] = types.ThinkingConfig(thinking_level=level)
    return types.GenerateContentConfig(**kw)


def run_agent(question: str, max_steps: int = 5, verbose: bool = True) -> tuple[str, list[Step]]:
    """Run the loop. Returns (final answer, list of steps)."""
    from google.genai import types

    contents: list[Any] = [types.Content(role="user", parts=[types.Part.from_text(text=question)])]
    cfg = _tool_config()
    steps: list[Step] = []
    for n in range(1, max_steps + 1):
        r = client().models.generate_content(model=config.GEMINI_MODEL, contents=contents, config=cfg)
        step = Step(n)
        calls = r.function_calls or []
        if not calls:  # no tool wanted: this is the final answer
            step.text = (r.text or "").strip()
            steps.append(step)
            if verbose:
                print(f"  STEP {n}: final answer")
            return step.text, steps
        contents.append(r.candidates[0].content)  # keep the model's own turn (incl. thought signatures)
        parts = []
        for fc in calls:
            args = dict(fc.args or {})
            result = run_tool(fc.name, args)
            step.tool_calls.append({"tool": fc.name, "args": args, "result": result})
            if verbose:
                print(f"  STEP {n}: model asks for {fc.name}({json.dumps(args)})")
                print(f"          our code runs it -> {json.dumps(result, ensure_ascii=False)[:160]}")
            parts.append(types.Part.from_function_response(name=fc.name, response={"result": result}))
        contents.append(types.Content(role="tool", parts=parts))  # send all results back
        steps.append(step)
    msg = f"Stopped after {max_steps} steps without a final answer."
    steps.append(Step(max_steps + 1, text=msg))
    return msg, steps


def tools_used(steps: list[Step]) -> list[str]:
    return [c["tool"] for s in steps for c in s.tool_calls]
