import json
import logging
import os
from typing import Annotated, List
from typing_extensions import TypedDict

from langchain_core.messages import BaseMessage
from langchain_openai import ChatOpenAI
from dotenv import load_dotenv

from langgraph.graph import StateGraph, START, END
from langgraph.graph.message import add_messages
from langgraph.prebuilt import ToolNode, tools_condition
from langgraph.checkpoint.memory import MemorySaver

from tools import tools

# Cargar variables de entorno
load_dotenv()

logging.basicConfig(level=logging.INFO)

class AgentState(TypedDict):
    messages: Annotated[List[BaseMessage], add_messages]

# MODELO CON HERRAMIENTAS (OpenAI con fallback a Mock)

# Intentar usar OpenAI real
try:
    # Verificar si hay API key
    api_key = os.getenv("OPENAI_API_KEY")
    
    if api_key and api_key != "tu_api_key_aqui":
        model = ChatOpenAI(
            model="gpt-4o",
            temperature=0,
            api_key=api_key
        )
        logging.info("✅ Usando OpenAI (modo real)")
    else:
        # Fallback a Mock si no hay API key
        from mock_llm import MockLLM
        model = MockLLM()
        logging.info("⚠️ Usando MockLLM (modo simulación sin API)")
        
except ImportError:
    # Si no está instalado langchain_openai o mock_llm
    try:
        from mock_llm import MockLLM
        model = MockLLM()
        logging.info("⚠️ Usando MockLLM (modo simulación sin API)")
    except ImportError:
        logging.error("❌ No se pudo cargar OpenAI ni MockLLM. Asegurate de tener las dependencias instaladas.")
        raise

model_with_tools = model.bind_tools(tools)

async def call_model(state: AgentState):
    response = await model_with_tools.ainvoke(state["messages"])
    return {"messages": [response]}

tool_node = ToolNode(tools)

workflow = StateGraph(AgentState)

workflow.add_node("agent", call_model)
workflow.add_node("tools", tool_node)

workflow.add_edge(START, "agent")

workflow.add_conditional_edges(
    "agent",
    tools_condition,
    {
        "tools": "tools",
        "__end__": END
    }
)

workflow.add_edge("tools", "agent")

def create_agent():
    """Crea y compila el agente con persistencia en memoria."""
    memory = MemorySaver()
    app = workflow.compile(checkpointer=memory)
    return app


def save_trace(trace_data: dict, filename: str = "trace.json"):
    import os
    from datetime import datetime
    
    os.makedirs("traces", exist_ok=True)
    
    if filename == "trace.json":
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        filename = f"traces/trace_{timestamp}.json"
    
    with open(filename, "w", encoding="utf-8") as f:
        json.dump(trace_data, f, indent=2, ensure_ascii=False)
    
    logging.info(f"✅ Traza guardada en: {filename}")