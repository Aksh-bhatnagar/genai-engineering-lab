from agent.agent import Agent
from workflows.reflection import ReflectionWorkflow


agent = Agent(
    instructions="You are a helpful travel assistant.",
    tools=[],
    tool_functions={}
)

workflow = ReflectionWorkflow(
    agent=agent,
    max_iterations=3
)

query = input("You: ")

try:
    result = workflow.run(query)

    print("\nAssistant:", result["answer"])
    print("\nPassed:", result["passed"])
    print("Iterations:", result["iterations"])
    print("Remaining feedback:", result["feedback"])

except Exception as e:
    print("Error:", e)