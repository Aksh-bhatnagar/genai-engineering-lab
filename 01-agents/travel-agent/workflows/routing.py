
import json


class RoutingWorkflow:

    def __init__(self, agent, weather_tool, destination_tool):
        self.agent = agent
        self.weather_tool = weather_tool
        self.destination_tool = destination_tool

    def route(self, query):

        prompt = f"""
Classify the user's query into exactly one route.

Routes:

1. weather:
   Questions about current weather or weather forecasts.

2. destinations:
   Requests to find, list, or recommend travel destinations
   in a country.

3. general:
   General travel questions, explanations, advice,
   and questions that don't require the weather
   or destination tools.

Examples:

"What is the weather in Tokyo?" -> weather
"Show me destinations in Japan." -> destinations
"What makes Japan a good country to visit?" -> general

Return a valid JSON object using this exact structure:

{{
    "route": "<route_name>",
    "city": "<city_name or null>",
    "country": "<country_name or null>"
}}

Rules:
- Use only weather, destinations, or general as the route.
- For weather, provide city and set country to null.
- For destinations, provide country and set city to null.
- For general, set both city and country to null.
- Return JSON only. Do not include Markdown or explanations.

User query:
{query}
"""

        response = self.agent.run(prompt)

        # Parse JSON safely
        try:
            decision = json.loads(response)
        except (json.JSONDecodeError, TypeError) as e:
            raise ValueError(
                "Router returned invalid JSON."
            ) from e

        if not isinstance(decision, dict):
            raise ValueError(
                "Router must return a JSON object."
            )

        # Extract routing information
        route = decision.get("route")
        city = decision.get("city")
        country = decision.get("country")

        # Validate route
        valid_routes = {
            "weather",
            "destinations",
            "general"
        }

        if route not in valid_routes:
            raise ValueError(
                f"Invalid route returned by router: {route}"
            )

        # Validate required parameters
        if route == "weather" and not city:
            raise ValueError(
                "Weather route requires a city."
            )

        if route == "destinations" and not country:
            raise ValueError(
                "Destinations route requires a country."
            )

        return decision

    def run(self, query):

        # Get routing decision
        decision = self.route(query)

        selected_route = decision["route"]
        city = decision.get("city")
        country = decision.get("country")

        # Execute selected handler
        if selected_route == "weather":

            result = self.weather_tool(city)

        elif selected_route == "destinations":

            result = self.destination_tool(country)

        else:

            result = self.agent.run(query)

        return result
