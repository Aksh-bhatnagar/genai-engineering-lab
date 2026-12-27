import json
import inspect


class HumanInTheLoopWorkflow:

    def __init__(self, agent, tool_functions, approval_policy):
        self.agent = agent
        self.tool_functions = tool_functions
        self.approval_policy = approval_policy

    def propose_action(self, query):

        available_tools = {
            name: str(inspect.signature(function))
            for name, function in self.tool_functions.items()
        }

        prompt = f"""
You are a travel action planner.

Available tools:
{json.dumps(available_tools, indent=2)}

Select exactly one appropriate tool for the user query.

Rules:
- Use only available tools.
- Provide all required arguments.
- Never invent missing arguments.
- If required information is missing, return a clarification.
- If no tool is needed, return a direct response.
- Return valid JSON only.

For a tool action:
{{
    "type": "action",
    "tool": "book_hotel",
    "arguments": {{
        "city": "Tokyo",
        "hotel_name": "Example Hotel",
        "nights": 3
    }}
}}

For missing information:
{{
    "type": "clarification",
    "message": "Ask the user for missing information."
}}

For a general question:
{{
    "type": "response",
    "message": "Answer the user's question."
}}

User query:
{query}
"""

        response = self.agent.run(prompt)

        try:
            action = json.loads(response)
        except (json.JSONDecodeError, TypeError) as e:
            raise ValueError("Invalid action JSON.") from e

        self.validate_action(action)

        return action

    def validate_action(self, action):

        if not isinstance(action, dict):
            raise ValueError("Action must be a dictionary.")

        action_type = action.get("type")

        if action_type in ("clarification", "response"):

            message = action.get("message")

            if not isinstance(message, str) or not message.strip():
                raise ValueError("Invalid response message.")

            return

        if action_type != "action":
            raise ValueError("Invalid action type.")

        tool_name = action.get("tool")
        arguments = action.get("arguments")

        if not isinstance(tool_name, str):
            raise ValueError("Invalid tool name.")

        if tool_name not in self.tool_functions:
            raise ValueError(f"Unknown tool: {tool_name}")

        if not isinstance(arguments, dict):
            raise ValueError("Invalid tool arguments.")

        function = self.tool_functions[tool_name]

        try:
            inspect.signature(function).bind(**arguments)
        except TypeError as e:
            raise ValueError(f"Invalid arguments: {e}") from e

    def requires_approval(self, tool_name):

        # Fail-safe default: unknown policy requires approval.
        return self.approval_policy.get(tool_name, True)

    def request_approval(self, action):

        print("\n--- HUMAN APPROVAL REQUIRED ---")
        print("Tool:", action["tool"])

        print(
            "Arguments:",
            json.dumps(action["arguments"], indent=2)
        )

        decision = input(
            "\nApprove this action? (yes/no): "
        ).strip().lower()

        return decision == "yes"

    def execute_action(self, action):

        tool_name = action["tool"]
        arguments = action["arguments"]

        function = self.tool_functions[tool_name]

        try:
            result = function(**arguments)

            return {
                "status": "success",
                "tool": tool_name,
                "result": result
            }

        except Exception as e:

            return {
                "status": "failed",
                "tool": tool_name,
                "error": str(e)
            }

    def run(self, query):

        action = self.propose_action(query)

        print("\n[Agent] Proposed action:")
        print(json.dumps(action, indent=2))

        if action["type"] != "action":
            return {
                "status": action["type"],
                "message": action["message"]
            }

        tool_name = action["tool"]

        if self.requires_approval(tool_name):

            approved = self.request_approval(action)

            if not approved:
                return {
                    "status": "rejected",
                    "message": "Action cancelled by user."
                }

        return self.execute_action(action)