import json


class Orchestrator:

    def __init__(self, agent, workflows):
        self.agent = agent
        self.workflows = workflows

    def classify(self, query):

        prompt = f"""
Classify the user request into exactly one route.

Available routes:

- general: General travel questions.
- routing: Simple weather or destination queries.
- planning: Requests requiring multiple tool operations.
- reflection: Creating detailed itineraries or recommendations
  requiring quality evaluation.
- hitl: Booking, cancelling or other sensitive actions.
- supervisor: Complex requests requiring specialized agents.

Rules:
- Sensitive actions must use hitl.
- Prefer the simplest suitable workflow.
- Return JSON only.

Expected format:
{{
    "route": "planning"
}}

User query:
{query}
"""

        response = self.agent.run(prompt)

        try:
            decision = json.loads(response)
        except (json.JSONDecodeError, TypeError) as e:
            raise ValueError("Invalid routing response.") from e

        if not isinstance(decision, dict):
            raise ValueError("Invalid routing structure.")

        route = decision.get("route")

        if not isinstance(route, str):
            raise ValueError("Invalid route type.")

        valid_routes = {"general"} | set(self.workflows)

        if route not in valid_routes:
            raise ValueError(f"Unknown route: {route}")

        return route

    def run(self, query):

        route = self.classify(query)

        print(f"\n[Orchestrator] Selected route: {route}")

        if route == "general":
            return self.agent.run(query)

        workflow = self.workflows[route]

        return workflow.run(query)