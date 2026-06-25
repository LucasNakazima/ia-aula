from typing import TypedDict, Annotated
from rich import print
from langgraph.graph import END, START, StateGraph,add_messages
import operator

class State(TypedDict):
    nodes_path: Annotated[list[str], add_messages]
    
def node_a(state:State) -> None:
    output_state:State = {"nodes_path": ["A"]}
    print('> node_a', f"state: {output_state}")
    return output_state

def node_b(state:State) -> None:
    output_state:State = {"nodes_path": ["B"]}
    print('> node_b', f"state: {output_state}")
    return output_state

builder = StateGraph(State)

builder.add_node("A", node_a)
builder.add_node("B", node_b)

builder.add_edge(START, "A")
builder.add_edge("A", "B")
builder.add_edge("B", END)

graph = builder.compile()

response = graph.invoke({"nodes_path": []})

print(response)
