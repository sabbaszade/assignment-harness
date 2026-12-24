"""Problem 5 (tool_registry): the toolbox the agent calls."""

import jsonschema

from cs329z_hw1.types import ToolResult, ToolSpec


class ToolRegistry:
    def __init__(self, tools: list[ToolSpec]):
        # A dict keeps insertion order, so it also remembers registration order.
        self._tools = {spec.name: spec for spec in tools}

    def schemas(self) -> list[dict]:
        """What the model sees: name, description and parameters of each tool."""
        return [
            {
                "name": spec.name,
                "description": spec.description,
                "parameters": spec.parameters,
            }
            for spec in self._tools.values()
        ]
    def validate(self, name: str, args: dict) -> ToolResult | None:
        """Return why the call cannot run, or None if it can. Never runs the tool."""
        spec = self._tools.get(name)
        if spec is None:
            return ToolResult(status="unknown_tool", content=f"Unknown tool: {name!r}")
        try:
            jsonschema.validate(args, spec.parameters, cls=jsonschema.Draft202012Validator)
        except jsonschema.ValidationError as exc:
            return ToolResult(
                status="invalid_args", content=exc.message or "Invalid arguments."
            )
        except Exception as exc:  # e.g. a broken schema
            return ToolResult(
                status="invalid_args", content=f"Could not check the arguments: {exc}"
            )
        return None

    def execute(self, name: str, args: dict) -> ToolResult:
        """Validate, then run the tool. Always returns a ToolResult."""
        rejected = self.validate(name, args)
        if rejected is not None:
            return rejected
        spec = self._tools[name]
        try:
            value = spec.fn(**args)
            return ToolResult(status="ok", content=str(value))
        except Exception as exc:
            return ToolResult(status="tool_error", content=f"Tool {name} failed: {exc}")