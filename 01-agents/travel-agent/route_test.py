from agent.agent import Agent
from tools.weather import get_weather
from tools.destinations import get_destinations
from workflows.routing import RoutingWorkflow


agent = Agent(
    instructions=(
        "You are a helpful travel assistant. "
        "Use only the information provided by tools. "
        "Never invent tool results."
    ),
    tools=[],
    tool_functions={}
)


workflow = RoutingWorkflow(
    agent=agent,
    weather_tool=get_weather,
    destination_tool=get_destinations
)


query = input("You: ")

try:
    response = workflow.run(query)
    print("\nAssistant:", response)

except Exception as e:
    print("\nError:", e)