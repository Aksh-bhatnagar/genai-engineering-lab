from typing import Dict, TypedDict
from langgraph.graph import StateGraph

class AgentState(TypedDict):
    message: str
    
def complement_node(state: AgentState) -> AgentState:
    state['message'] = state["message"] + ", you're doing an amazing job learning LangGraph!"
    return state

graph = StateGraph(AgentState)
graph.add_node("complement", complement_node)
graph.set_entry_point("complement")
graph.set_finish_point("complement")

app = graph.compile()

result = app.invoke({"message": "Bob"})

print(result["message"])