"""Module 3b: the agent. The AI model decides which tool to call; the desk calls it; the model answers.

Use the helpers in model_tools.py: list_tools(), call_model(), call_tool(), tool_reply(),
ai_step() and tool_step().
"""

import time
from typing import TypedDict

from google.genai import types
from langgraph.graph import StateGraph, START, END
from mcp import ClientSession

from model_tools import list_tools, call_model, call_tool, tool_reply, ai_step, tool_step

MAX_AI_CALLS = 4  # a confused model must not loop and spend money


class AgentState(TypedDict):
    """State for the agent loop."""
    contents: list[types.Content]
    ai_calls: int
    tool_results: list[dict]
    reply: str
    steps: list[dict]
    input_tokens: int
    output_tokens: int
    total_tokens: int


async def _model_step(state: AgentState, session: ClientSession, tools: list[dict]) -> AgentState:
    """Call the model with current contents."""
    # Call the model
    result = await call_model(state["contents"], tools)
    
    # Append the model's response to contents
    state["contents"].append(result["content"])
    
    # Increment AI call counter
    state["ai_calls"] += 1
    
    # Append this step
    state["steps"].append(ai_step(state["ai_calls"], result))
    
    # Sum up tokens
    state["input_tokens"] += result["usage_metadata"]["input_tokens"]
    state["output_tokens"] += result["usage_metadata"]["output_tokens"]
    state["total_tokens"] += result["usage_metadata"]["total_tokens"]
    
    # Extract reply text (if any) for final return; skip if still asking for tools
    if not result["tool_calls"] and result["text"]:
        state["reply"] = result["text"]
    
    return state


async def _tool_step(state: AgentState, session: ClientSession, asker_id: str) -> AgentState:
    """Call the tools the model asked for."""
    # Get tool calls from the last model message
    last_content = state["contents"][-1]
    tool_calls = [p.function_call for p in (last_content.parts or []) if p.function_call]
    
    if not tool_calls:
        return state
    
    # Call each tool and collect results
    calls_and_results = []
    for call in tool_calls:
        start = time.time()
        try:
            result = await call_tool(session, call.name, call.args or {}, asker_id=asker_id)
            calls_and_results.append((call, result))
            state["tool_results"].append({"name": call.name, "data": result})
            state["steps"].append(tool_step(call.name, result, round(time.time() - start, 2)))
        except Exception as e:
            calls_and_results.append((call, e))
            state["tool_results"].append({"name": call.name, "data": {"error": str(e)}})
            state["steps"].append(tool_step(call.name, e, round(time.time() - start, 2)))
    
    # Send tool results back to the model
    state["contents"].append(tool_reply(calls_and_results))
    
    return state


async def answer(session: ClientSession, text: str, asker_id: str) -> dict:
    """Answer one message with a LangGraph StateGraph: a model step, a tool step, and a routing edge.

    Start the conversation with the employee's message:
        [types.Content(role="user", parts=[types.Part(text=text)])]
    After the model step, the edge goes to the tool step if the model asked for tools (and fewer
    than MAX_AI_CALLS calls have been made), otherwise it ends. After the tool step, go back to the
    model. Change state only inside the steps; LangGraph ignores state changed in an edge.

    Return a dict with:
    - reply: the model's final text ("" if it stopped at the limit without one);
    - steps: the "What I did" lines in the order they happened (use ai_step() and tool_step());
    - ai_calls, input_tokens, output_tokens, total_tokens: summed over the AI calls;
    - tool_results: a list of {"name": tool name, "data": what the tool returned}.
    """
    # Get available tools
    tools = await list_tools(session)
    
    # Initialize state
    state = AgentState(
        contents=[types.Content(role="user", parts=[types.Part(text=text)])],
        ai_calls=0,
        tool_results=[],
        reply="",
        steps=[],
        input_tokens=0,
        output_tokens=0,
        total_tokens=0,
    )
    
    # Build the StateGraph
    graph = StateGraph(AgentState)
    
    # Add nodes
    async def model_step_node(state: AgentState) -> AgentState:
        return await _model_step(state, session, tools)
    
    async def tool_step_node(state: AgentState) -> AgentState:
        return await _tool_step(state, session, asker_id)
    
    graph.add_node("model", model_step_node)
    graph.add_node("tools", tool_step_node)
    
    # Add edges
    # Start goes to model
    graph.add_edge(START, "model")
    
    # Model decides: if it asked for tools AND we haven't hit the limit, go to tools; else end
    def should_continue(state: AgentState) -> str:
        # Check if the last model message asked for tools
        last_content = state["contents"][-1]
        has_tool_calls = any(p.function_call for p in (last_content.parts or []))
        
        # If we've hit the limit, stop
        if state["ai_calls"] >= MAX_AI_CALLS:
            return END
        
        # If the model asked for tools, go to tools; else end
        if has_tool_calls:
            return "tools"
        else:
            return END
    
    graph.add_conditional_edges("model", should_continue)
    
    # After tools, go back to model
    graph.add_edge("tools", "model")
    
    # Compile and run
    compiled = graph.compile()
    final_state = await compiled.ainvoke(state)
    
    return {
        "reply": final_state["reply"],
        "steps": final_state["steps"],
        "ai_calls": final_state["ai_calls"],
        "input_tokens": final_state["input_tokens"],
        "output_tokens": final_state["output_tokens"],
        "total_tokens": final_state["total_tokens"],
        "tool_results": final_state["tool_results"],
    }
