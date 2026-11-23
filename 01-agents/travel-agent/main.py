from agent.agent import Agent
from tools.destinations import get_destinations
from workflows.sequential import SequentialWorkflow


agent = Agent(
    instructions=(
        "You are a helpful travel recommendation expert. "
        "Use only the destination data provided to you. "
        "Never invent destinations."
    ),
    tools=[],
    tool_functions={}
)


workflow = SequentialWorkflow(
    agent=agent,
    destination_tool=get_destinations
)


country = input("Country: ")

try:
    response = workflow.run(country)

    print("\nRecommendation:")
    print(response)

except Exception as e:
    print("\nError:", e)