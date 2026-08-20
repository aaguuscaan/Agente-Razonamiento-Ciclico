import asyncio
import logging
from datetime import datetime

from langchain_core.messages import HumanMessage

from agent import create_agent, save_trace


logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s | %(levelname)s | %(message)s"
)


async def run_agent_with_trace():

    # ============================================================
    # CONFIGURACIÓN
    # ============================================================

    thread_id = "cliente_102_demo_prueba_01"

    config = {
        "configurable": {
            "thread_id": thread_id
        }
    }

    trace = {
        "thread_id": thread_id,
        "timestamp": datetime.now().isoformat(),
        "interacciones": []
    }

    logging.info("\n" + "=" * 50)
    logging.info("🚀 INICIANDO AGENTE")
    logging.info("=" * 50)
    logging.info(f"🧵 thread_id: {thread_id}")

    # ============================================================
    # AGENTE
    # ============================================================

    async with create_agent() as app:

        # ========================================================
        # INTERACCIÓN 1
        # ========================================================

        logging.info("\n" + "=" * 50)
        logging.info(
            "INTERACCIÓN 1: Consultar pedidos del cliente 102"
        )
        logging.info("=" * 50)

        mensaje1 = (
            "¿Cuántos pedidos tuvo el cliente 102 "
            "y cuál fue el total?"
        )

        logging.info(f"Usuario: {mensaje1}")

        result1 = await app.ainvoke(
            {
                "messages": [
                    HumanMessage(content=mensaje1)
                ]
            },
            config=config,
            recursion_limit=10
        )

        respuesta1 = result1["messages"][-1].content

        logging.info("Agente:")
        logging.info(respuesta1)

        trace["interacciones"].append({
            "turno": 1,
            "usuario": mensaje1,
            "agente": respuesta1,
            "pasos": len(result1["messages"])
        })

        # ========================================================
        # INTERACCIÓN 2
        # ========================================================

        logging.info("\n" + "=" * 50)
        logging.info(
            "INTERACCIÓN 2: Preguntar sobre "
            "el último pedido (con memoria)"
        )
        logging.info("=" * 50)

        mensaje2 = (
            "¿Y cuál fue el último pedido que hizo?"
        )

        logging.info(f"Usuario: {mensaje2}")

        result2 = await app.ainvoke(
            {
                "messages": [
                    HumanMessage(content=mensaje2)
                ]
            },
            config=config,
            recursion_limit=10
        )

        respuesta2 = result2["messages"][-1].content

        logging.info("Agente:")
        logging.info(respuesta2)

        trace["interacciones"].append({
            "turno": 2,
            "usuario": mensaje2,
            "agente": respuesta2,
            "pasos": len(result2["messages"])
        })

        # ========================================================
        # INTERACCIÓN 3
        # ========================================================

        logging.info("\n" + "=" * 50)
        logging.info(
            "INTERACCIÓN 3: Calcular descuento "
            "(razonamiento multi-paso)"
        )
        logging.info("=" * 50)

        mensaje3 = (
            "Si el cliente 102 es VIP, "
            "¿qué descuento tendría sobre su total?"
        )

        logging.info(f"Usuario: {mensaje3}")

        result3 = await app.ainvoke(
            {
                "messages": [
                    HumanMessage(content=mensaje3)
                ]
            },
            config=config,
            recursion_limit=10
        )

        respuesta3 = result3["messages"][-1].content

        logging.info("Agente:")
        logging.info(respuesta3)

        trace["interacciones"].append({
            "turno": 3,
            "usuario": mensaje3,
            "agente": respuesta3,
            "pasos": len(result3["messages"])
        })

        # ========================================================
        # GUARDAR TRAZA
        # ========================================================

        trace["total_interacciones"] = len(
            trace["interacciones"]
        )

        save_trace(trace)

        # ========================================================
        # RESUMEN
        # ========================================================

        logging.info("\n" + "=" * 50)
        logging.info("📊 RESUMEN DE LA EJECUCIÓN")
        logging.info("=" * 50)

        logging.info(
            f"  • thread_id: {thread_id}"
        )

        logging.info(
            f"  • Interacciones: "
            f"{len(trace['interacciones'])}"
        )

        logging.info(
            "  • Persistencia: SQLite"
        )

        logging.info(
            "  • Checkpointer: AsyncSqliteSaver"
        )

        logging.info(
            "  • Traza guardada en: traces/"
        )

        logging.info("=" * 50)

    logging.info(
        "🔒 Conexión SQLite cerrada correctamente."
    )

    logging.info(
        "💾 Los checkpoints permanecen en "
        "data/checkpoints.db"
    )


async def main():

    try:
        await run_agent_with_trace()

    except Exception as e:

        logging.error(
            f"❌ Error en la ejecución: {e}"
        )

        raise


if __name__ == "__main__":
    print("🔥 ENTRANDO A MAIN.PY")
    asyncio.run(main())