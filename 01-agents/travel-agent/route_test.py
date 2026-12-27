import json

from agent.agent import Agent
from tools.weather import get_weather
from tools.destinations import get_destinations
from tools.booking import book_hotel, cancel_booking
from workflows.hitl import HumanInTheLoopWorkflow


agent = Agent(
    instructions="You are a helpful travel assistant.",
    tools=[],
    tool_functions={}
)

tool_functions = {
    "get_weather": get_weather,
    "get_destinations": get_destinations,
    "book_hotel": book_hotel,
    "cancel_booking": cancel_booking
}

approval_policy = {
    "get_weather": False,
    "get_destinations": False,
    "book_hotel": True,
    "cancel_booking": True
}

workflow = HumanInTheLoopWorkflow(
    agent=agent,
    tool_functions=tool_functions,
    approval_policy=approval_policy
)

while True:

    query = input("\nYou: ")

    if query.strip().lower() == "exit":
        break

    try:
        result = workflow.run(query)

        print("\nAssistant:")
        print(json.dumps(result, indent=2, default=str))

    except Exception as e:
        print("\nError:", e)