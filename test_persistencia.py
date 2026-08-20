import asyncio
from agent import create_agent


THREAD_ID = "cliente_102_demo_prueba_01"


async def main():

    print("\n" + "=" * 60)
    print("🧪 PRUEBA DE PERSISTENCIA SQLITE")
    print("=" * 60)

    print(f"🧵 Thread ID: {THREAD_ID}")

    # create_agent() devuelve un context manager asíncrono
    async with create_agent() as app:

        config = {
            "configurable": {
                "thread_id": THREAD_ID
            }
        }

        # Recuperar estado guardado
        state = await app.aget_state(config)

        messages = state.values.get("messages", [])

        print(
            f"\n💾 Mensajes recuperados desde SQLite: "
            f"{len(messages)}"
        )

        if messages:

            print("\n" + "=" * 60)
            print("✅ ¡PERSISTENCIA CONFIRMADA!")
            print("=" * 60)

            print(
                "\nEl estado anterior fue recuperado "
                "desde data/checkpoints.db."
            )

            print("\nÚltimos mensajes recuperados:")

            for message in messages[-6:]:

                content = getattr(
                    message,
                    "content",
                    ""
                )

                print(
                    f"\n[{message.type}] {content}"
                )

        else:

            print("\n⚠️ No hay mensajes guardados.")
            print(
                "Primero ejecutá python main.py "
                "con este mismo thread_id."
            )

    print("\n" + "=" * 60)
    print("🔒 Conexión SQLite cerrada")
    print("=" * 60)


if __name__ == "__main__":
    asyncio.run(main())