from langgraph.graph import StateGraph, END
from langgraph.prebuilt import ToolNode
from langchain_google_genai import ChatGoogleGenerativeAI
from langchain_core.messages import SystemMessage, HumanMessage
from agent.tools import scrape_page, diff_content, analyse_changes
from agent.prompts import SYSTEM_PROMPT
from datetime import date
from typing import TypedDict, Annotated
import operator
import os

tools = [scrape_page, diff_content, analyse_changes]

llm = ChatGoogleGenerativeAI(
    model="gemini-2.0-flash",
    google_api_key=os.getenv("GOOGLE_API_KEY"),
    temperature=0.1
).bind_tools(tools)

class AgentState(TypedDict):
    messages: Annotated[list, operator.add]


def call_model(state: AgentState):
    response = llm.invoke(state["messages"])
    return {"messages": [response]}


def should_continue(state: AgentState) -> str:
    last_message = state["messages"][-1]
    if hasattr(last_message, "tool_calls") and last_message.tool_calls:
        return "tools"
    return END


def build_graph():
    graph = StateGraph(AgentState)
    graph.add_node("agent", call_model)
    graph.add_node("tools", ToolNode(tools))
    graph.set_entry_point("agent")
    graph.add_conditional_edges("agent", should_continue)
    graph.add_edge("tools", "agent")
    return graph.compile()


async def run_agent(competitor_list: list) -> str:
    graph = build_graph()

    urls_summary = "\n".join(
        f"- {c['name']}: {', '.join(c['urls'])}"
        for c in competitor_list
    )

    today = str(date.today())
    system = SYSTEM_PROMPT.replace("{today}", today)

    init_messages = [
        SystemMessage(content=system),
        HumanMessage(content=f"Please analyse these competitors now:\n\n{urls_summary}")
    ]

    result = await graph.ainvoke(
        {"messages": init_messages},
        config={"recursion_limit": 50}
    )

    return result["messages"][-1].content