from langchain.tools import tool
from langchain.chat_models import init_chat_model
from langchain_core.messages import SystemMessage, HumanMessage, BaseMessage,AIMessage,ToolMessage
from langchain_core.tools import BaseTool
from rich import print


@tool
def multiply(a: float, b: float) -> float:
    """Multiplica dois números e retorna o resultado."""
    return a * b


llm = init_chat_model("google_genai:gemini-2.5-flash")

system_message = SystemMessage(
    "You are a helpful assistant. You have acces to tools. When the user asks"
    "for something, fist look if you have a tool that solves that problem"
)
human_message = HumanMessage("Qual é o resultado da multiplicação de 5 e 10?")
messages: list[BaseMessage] = [system_message, human_message]


tools: list[BaseTool] = [multiply]
tools_by_name = {tool.name: tool for tool in tools}

llm_with_tools = llm.bind_tools(tools)

result = llm_with_tools.invoke(messages)
messages.append(result)

if isinstance(result, AIMessage) and getattr(result, 'tool_calls', None):
    call = result.tool_calls[-1]
    name, args, id_ = call['name'], call['args'], call['id']
    try:
     content = tools_by_name[name].invoke(args)
     status = 'success'
    except (KeyError, IndexError, TypeError, ValueError) as e:
        content = f"Error: {e}"
        status = 'error'

    tool_message = ToolMessage(
        content=content,
        tool_call_id=id_,
        status=status
    )
    messages.append(tool_message)
print(messages)
