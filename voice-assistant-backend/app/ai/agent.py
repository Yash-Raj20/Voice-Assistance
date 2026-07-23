"""
AI Agent Implementation using LangGraph and LangChain.
"""

from typing import Any, AsyncGenerator, Dict, List, cast

from langchain_core.messages import BaseMessage, HumanMessage, SystemMessage, AIMessage
from langchain_openai import ChatOpenAI
from langgraph.graph import START, StateGraph, MessagesState
from langgraph.prebuilt import ToolNode

from app.config.settings import get_settings
from app.core.logging import get_logger

logger = get_logger(__name__)

# Basic system prompt for the Voice Assistant
SYSTEM_PROMPT = """You are a helpful, intelligent, and concise AI Voice Assistant.
Your goal is to assist the user efficiently. Since your responses might be spoken out loud, 
keep them natural, conversational, and avoid overly complex formatting like large markdown tables 
unless specifically asked.
"""


def build_agent_graph():
    """Builds and compiles the LangGraph state graph for the agent."""
    settings = get_settings()
    
    # Initialize the LLM
    llm = ChatOpenAI(
        model=settings.openai_model,
        temperature=0.7,
        api_key=settings.openai_api_key.get_secret_value() if settings.openai_api_key else None,
    )
    
    # Define available tools
    from app.ai.tools import AVAILABLE_TOOLS
    tools: List[Any] = AVAILABLE_TOOLS
    
    if tools:
        llm_with_tools = llm.bind_tools(tools)
    else:
        llm_with_tools = llm

    # Define the core generation node
    async def call_model(state: MessagesState):
        messages = state["messages"]
        # Prepend system message if not present
        if not messages or not isinstance(messages[0], SystemMessage):
            messages = [SystemMessage(content=SYSTEM_PROMPT)] + messages
            
        response = await llm_with_tools.ainvoke(messages)
        return {"messages": [response]}

    # Build the graph
    workflow = StateGraph(MessagesState)
    workflow.add_node("agent", call_model)
    
    # If tools exist, add tool node and conditional edges
    if tools:
        tool_node = ToolNode(tools)
        workflow.add_node("tools", tool_node)
        
        # Simple routing logic
        def should_continue(state: MessagesState):
            last_message = state["messages"][-1]
            if last_message.tool_calls:
                return "tools"
            return "__end__"
            
        workflow.add_conditional_edges("agent", should_continue)
        workflow.add_edge("tools", "agent")
        
    workflow.add_edge(START, "agent")
    
    return workflow.compile()


# Compile the graph once to be reused
agent_graph = build_agent_graph()
