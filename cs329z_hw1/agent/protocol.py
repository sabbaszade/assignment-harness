"""Problem 6 (tool_protocol): the text format for tool calls."""

import json
import re

from cs329z_hw1.types import ParsedResponse, ToolCall

# A marker counts only when it is alone on its line. \r allows Windows line endings.
_OPEN = re.compile(r"^[ \t]*<tool_call>[ \t\r]*$", re.MULTILINE)
_CLOSE = re.compile(r"^[ \t]*</tool_call>[ \t\r]*$", re.MULTILINE)


def format_tool_call(text: str, call: ToolCall) -> str:
    """Write an assistant reply that contains ``text`` and ``call``."""
    payload = json.dumps({"name": call.name, "args": call.args}, ensure_ascii=False)
    block = f"<tool_call>\n{payload}\n</tool_call>"
    if not text:
        return block
    return f"{text}\n{block}"

CALL_INSTRUCTIONS = """\
To call a tool, write exactly one block in this format:

<tool_call>
{"name": "<tool_name>", "args": {...}}
</tool_call>

Rules:
- Use at most one tool call block in each reply.
- Inside the block, write valid JSON on one line. "args" must be an object; use {} if the
  tool takes no arguments.
- "name" must be exactly one of the tool names listed below.
- Give each argument the type its schema asks for, and include every required argument.
- You may write a short explanation before the block. Write nothing after it.
- Put <tool_call> and </tool_call> each on its own line. Do not wrap the block in a code fence.
- If no tool is needed, answer in plain text without a block."""


def render_tools(schemas: list[dict]) -> str:
    """Describe the tools in ``schemas`` and how to call them."""
    parts = [CALL_INSTRUCTIONS, "Available tools:"]
    for schema in schemas:
        parameters = json.dumps(schema["parameters"], ensure_ascii=False)
        parts.append(
            f"- name: {schema['name']}\n"
            f"  description: {schema['description']}\n"
            f"  parameters: {parameters}"
        )
    return "\n\n".join(parts)


def parse_response(reply: str) -> ParsedResponse:
    """Parse one model reply into its text and at most one tool call. Never raises."""
    try:
        openings = list(_OPEN.finditer(reply))
        if not openings:
            return ParsedResponse(text=reply.strip(), tool_call=None, error=None)
        if len(openings) > 1:
            return _failed(reply, "More than one tool call. Write only one per reply.")

        start = openings[0]
        end = _CLOSE.search(reply, start.end())
        if end is None:
            return _failed(reply, "The tool call has no closing </tool_call> line.")

        data = json.loads(reply[start.end() : end.start()])
        if not isinstance(data, dict):
            return _failed(reply, "The tool call must be a JSON object.")
        name = data.get("name")
        args = data.get("args", {})
        if not isinstance(name, str):
            return _failed(reply, '"name" must be a string.')
        if not isinstance(args, dict):
            return _failed(reply, '"args" must be a JSON object.')

        text = (reply[: start.start()] + reply[end.end() :]).strip()
        return ParsedResponse(text=text, tool_call=ToolCall(name, args), error=None)
    except Exception as exc:  # e.g. broken JSON
        return _failed(reply, f"Could not read the tool call: {exc}")


def _failed(reply, error: str) -> ParsedResponse:
    return ParsedResponse(text=str(reply).strip(), tool_call=None, error=error)