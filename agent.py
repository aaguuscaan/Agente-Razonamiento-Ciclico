import json
import logging
import os
from contextlib import asynccontextmanager
from datetime import datetime

from dotenv import load_dotenv
from langchain_openai import ChatOpenAI

from langgraph.graph import StateGraph, START, END, MessagesState
from langgraph.prebuilt import ToolNode, tools_condition
from langgraph.checkpoint.sqlite.aio import AsyncSqliteSaver

from tools import tools


# ============================================================
# CONFIGURACIÓN
# ============================================================

load_dotenv()

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s | %(levelname)s | %(message)s",
)


# ============================================================
# ESTADO DEL AGENTE
# ============================================================

class AgentState(MessagesState):
    """
    Estado del agente.

    Hereda directamente de MessagesState, como requiere
    la consigna.
    """
    pass


# ============================================================
# MODELO
# ============================================================

api_key = os.getenv("OPENAI_API_KEY")

if api_key and api_key != "tu_api_key_aqui":
    model = ChatOpenAI(
        model="gpt-4o",
        temperature=0,
        api_key=api_key,
    )

    logging.info("✅ Usando OpenAI (modo real)")

else:
    from mock_llm import MockLLM

    model = MockLLM()

    logging.info(
        "⚠️ Usando MockLLM (modo simulación sin API)"
    )


# ============================================================
# MODELO + TOOLS
# ============================================================

model_with_tools = model.bind_tools(tools)

tool_node = ToolNode(tools)


# ============================================================
# NODO PRINCIPAL
# ============================================================

async def call_model(state: AgentState):
    """
    Ejecuta el modelo utilizando todo el historial
    almacenado en state["messages"].
    """

    response = await model_with_tools.ainvoke(
        state["messages"]
    )

    return {
        "messages": [response]
    }


# ============================================================
# CONSTRUCCIÓN DEL GRAFO
# ============================================================

workflow = StateGraph(AgentState)

workflow.add_node(
    "agent",
    call_model
)

workflow.add_node(
    "tools",
    tool_node
)

workflow.add_edge(
    START,
    "agent"
)

workflow.add_conditional_edges(
    "agent",
    tools_condition,
    {
        "tools": "tools",
        "__end__": END,
    }
)

workflow.add_edge(
    "tools",
    "agent"
)


# ============================================================
# CREACIÓN DEL AGENTE CON SQLITE
# ============================================================

@asynccontextmanager
async def create_agent():
    """
    Crea el agente utilizando AsyncSqliteSaver.

    IMPORTANTE:
    AsyncSqliteSaver.from_conn_string() es un
    context manager asíncrono.

    Por eso debe utilizarse con:

        async with create_agent() as app:
            ...

    El archivo SQLite queda persistido en disco.
    """

    os.makedirs("data", exist_ok=True)

    db_path = "data/checkpoints.db"

    logging.info(
        "📁 Base de datos SQLite: %s",
        db_path
    )

    async with AsyncSqliteSaver.from_conn_string(
        db_path
    ) as checkpointer:

        # Inicializamos las tablas de checkpoints.
        await checkpointer.setup()

        logging.info(
            "✅ AsyncSqliteSaver inicializado correctamente"
        )

        logging.info(
            "💾 Persistencia REAL habilitada mediante SQLite"
        )

        app = workflow.compile(
            checkpointer=checkpointer
        )

        logging.info(
            "✅ Agente compilado con SQLite"
        )

        yield app

    logging.info(
        "🔒 Conexión SQLite cerrada correctamente"
    )


# ============================================================
# GUARDAR TRAZAS
# ============================================================

def save_trace(
    trace_data: dict,
    filename: str = "trace.json"
):
    """
    Guarda una traza de ejecución en formato JSON.
    """

    os.makedirs(
        "traces",
        exist_ok=True
    )

    if filename == "trace.json":

        timestamp = datetime.now().strftime(
            "%Y%m%d_%H%M%S"
        )

        filename = (
            f"traces/trace_{timestamp}.json"
        )

    with open(
        filename,
        "w",
        encoding="utf-8"
    ) as f:

        json.dump(
            trace_data,
            f,
            indent=2,
            ensure_ascii=False,
            default=str,
        )

    logging.info(
        "✅ Traza guardada en: %s",
        filename
    )


# ============================================================
# FUNCIÓN DE PRUEBA DE PERSISTENCIA
# ============================================================

async def test_persistence(
    message: str,
    thread_id: str = "universidad-demo"
):
    """
    Ejecuta una interacción utilizando un thread_id.

    Si se vuelve a ejecutar posteriormente con el mismo
    thread_id y el mismo archivo SQLite, LangGraph recuperará
    el estado anterior.
    """

    config = {
        "configurable": {
            "thread_id": thread_id
        }
    }

    async with create_agent() as app:

        logging.info(
            "🧵 Thread ID: %s",
            thread_id
        )

        logging.info(
            "💬 Mensaje: %s",
            message
        )

        result = await app.ainvoke(
            {
                "messages": [
                    {
                        "role": "user",
                        "content": message,
                    }
                ]
            },
            config=config,
        )

        return result


# ============================================================
# EJECUCIÓN DIRECTA
# ============================================================

async def main():

    thread_id = "universidad-demo"

    result = await test_persistence(
        message="Hola, soy Agustina. Recordá mi nombre.",
        thread_id=thread_id,
    )

    print("\n" + "=" * 60)
    print("RESPUESTA DEL AGENTE")
    print("=" * 60)

    last_message = result["messages"][-1]

    print(last_message.content)

    print("=" * 60)


if __name__ == "__main__":
    import asyncio

    asyncio.run(main())

