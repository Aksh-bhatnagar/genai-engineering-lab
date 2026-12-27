import json

from agent.agent import Agent

from tools.weather import get_weather
from tools.destinations import get_destinations
from tools.research import ResearchTool
from tools.booking import book_hotel, cancel_booking

from workflows.routing import RoutingWorkflow
from workflows.planning import PlanningWorkflow
from workflows.reflection import ReflectionWorkflow
from workflows.hitl import HumanInTheLoopWorkflow
from workflows.orchestrator import Orchestrator


agent = Agent(
    instructions="You are a helpful travel assistant.",
    tools=[],
    tool_functions={}
)

research_tool = ResearchTool()


# Read-only tools

read_tools = {
    "get_weather": get_weather,
    "get_destinations": get_destinations,
    "research": research_tool.search
}


# Sensitive tools

action_tools = {
    **read_tools,
    "book_hotel": book_hotel,
    "cancel_booking": cancel_booking
}


approval_policy = {
    "get_weather": False,
    "get_destinations": False,
    "research": False,
    "book_hotel": True,
    "cancel_booking": True
}


# Workflow registry

workflows = {
    "routing": RoutingWorkflow(
        agent=agent,
        weather_tool=get_weather,
        destination_tool=get_destinations
    ),

    "planning": PlanningWorkflow(
        agent=agent,
        tool_functions=read_tools
    ),

    "reflection": ReflectionWorkflow(
        agent=agent,
        max_iterations=3
    ),

    "hitl": HumanInTheLoopWorkflow(
        agent=agent,
        tool_functions=action_tools,
        approval_policy=approval_policy
    )
}


orchestrator = Orchestrator(
    agent=agent,
    workflows=workflows
)


while True:

    query = input("\nYou: ")

    if query.strip().lower() == "exit":
        break

    try:
        result = orchestrator.run(query)

        if isinstance(result, (dict, list)):
            print(
                "\nAssistant:",
                json.dumps(result, indent=2, default=str)
            )
        else:
            print("\nAssistant:", result)

    except Exception as e:
        print("\nError:", e)