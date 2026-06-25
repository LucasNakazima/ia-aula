from typing import TypedDict, Annotated, Sequence
from rich import print
from langchain_core.messages import BaseMessage, HumanMessage
from langgraph.checkpoint.memory import InMemorySaver
from langgraph.graph import StateGraph, START, END, add_messages
from langchain.chat_models import init_chat_model
from langgraph.graph.state import RunnableConfig
from rich.markdown import Markdown

llm = init_chat_model("google_genai:gemini-2.5-flash")


class AgentState(TypedDict):
    messages: Annotated[Sequence[BaseMessage], add_messages]


def call_llm(state: AgentState):
    llm_result = llm.invoke(state["messages"])
    return {"messages": [llm_result]}


builder = StateGraph(
    AgentState, context=None, input_schema=AgentState, output_schema=AgentState
)

builder.add_node("call_llm", call_llm)
builder.add_edge(START, "call_llm")
builder.add_edge("call_llm", END)

checkpointer = InMemorySaver()
graph = builder.compile(checkpointer=checkpointer)
config = RunnableConfig(
    configurable={
        "thread_id": 1,
    }
)

if __name__ == "__main__":
    while True:
        user_input = input("Digite sua mensagem (ou 'sair' para encerrar): ")
        if user_input.lower() == "sair":
            break

        human_message = HumanMessage(user_input)
        result = graph.invoke({"messages": [human_message]}, config=config)
        print(result["messages"][-1].content)
        print(Markdown("---"))