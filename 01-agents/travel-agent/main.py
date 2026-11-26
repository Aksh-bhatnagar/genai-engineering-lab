import asyncio
from agent.agent import Agent
from tools.destinations import get_destinations
from tools.weather import get_weather
from workflows.sequential import SequentialWorkflow
from workflows.parallel import ParallelWorkflow
from workflows.routing import RoutingWorkflow

agent = Agent(
    instructions=(
        "You are a helpful travel recommendation expert. "
        "Use only the destination data provided to you. "
        "Never invent destinations."
    ),
    tools=[],
    tool_functions={}
)


workflow1 = SequentialWorkflow(
    agent=agent,
    destination_tool=get_destinations
)

workflow2 = ParallelWorkflow(
    agent = agent,
    weather_tool = get_weather
)

# country = input("Country: ")
cities = ["Tokyo", "Kyoto", "Osaka"]


try:
    results = asyncio.run(
        workflow2.run(cities)
    )

    print(results)
    
except Exception as e:
    print("\nError:",e)

# try:
#     response = workflow.run(country)

#     print("\nRecommendation:")
#     print(response)

# except Exception as e:
#     print("\nError:", e)