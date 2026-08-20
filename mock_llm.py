import re

from typing import List, Any

from langchain_core.messages import AIMessage


class MockLLM:
    """
    Simulador determinista de un LLM para pruebas sin API.

    Demuestra un ciclo ReAct multi-paso:

        Usuario
            ↓
        buscar_pedidos
            ↓
        analizar resultado
            ↓
        calcular_descuento
            ↓
        analizar resultado
            ↓
        respuesta final

    También permite demostrar persistencia entre interacciones.
    """

    def __init__(self):
        self.step = 0

    def invoke(self, messages: List[Any]):
        return self._get_response(messages)

    async def ainvoke(self, messages: List[Any]):
        return self._get_response(messages)

    def _get_response(self, messages: List[Any]):

        self.step += 1

        # ============================================================
        # SEGURIDAD
        # ============================================================

        if self.step > 20:
            return AIMessage(
                content=(
                    "⚠️ Se alcanzó el límite de pasos "
                    "del agente."
                )
            )

        # ============================================================
        # BUSCAR MENSAJES HUMANOS
        # ============================================================

        user_messages = []

        for message in messages:

            if hasattr(message, "type"):

                if message.type == "human":
                    user_messages.append(
                        str(message.content).lower()
                    )

            elif isinstance(message, dict):

                if message.get("type") == "human":
                    user_messages.append(
                        str(
                            message.get(
                                "content",
                                ""
                            )
                        ).lower()
                    )

        last_user_message = (
            user_messages[-1]
            if user_messages
            else ""
        )

        # ============================================================
        # BUSCAR TOOL MESSAGES
        # ============================================================

        tool_results = []

        for message in messages:

            if hasattr(message, "type"):

                if message.type == "tool":
                    tool_results.append(
                        str(message.content)
                    )

            elif isinstance(message, dict):

                if message.get("type") == "tool":
                    tool_results.append(
                        str(
                            message.get(
                                "content",
                                ""
                            )
                        )
                    )
        # ============================================================
        # IDENTIFICAR RESULTADOS
        # ============================================================

        buscar_resultado = None
        descuento_resultado = None

        for result in tool_results:

            if "Pedidos para el cliente" in result:
                buscar_resultado = result

            if "Cálculo de descuento" in result:
                descuento_resultado = result

        # ============================================================
        # PASO 1
        #
        # Todavía no hay resultados de herramientas.
        # Debemos consultar pedidos.
        # ============================================================

        if not tool_results:

            if (
                "pedido" in last_user_message
                or "pedidos" in last_user_message
                or "cliente" in last_user_message
                or "último" in last_user_message
            ):

                print(
                    "  → Llamando a buscar_pedidos"
                )

                return AIMessage(
                    content="",
                    tool_calls=[
                        {
                            "name": "buscar_pedidos",
                            "args": {
                                "cliente_id": 102,
                                "limit": 3
                            },
                            "id": "buscar_pedidos_1"
                        }
                    ]
                )

        # ============================================================
        # PASO 2
        #
        # Tenemos pedidos pero la pregunta pide descuento.
        # ============================================================

        if (
            buscar_resultado
            and not descuento_resultado
        ):

            necesita_descuento = (
                "descuento" in last_user_message
                or "vip" in last_user_message
                or "premium" in last_user_message
            )

            if necesita_descuento:

                # ----------------------------------------------------
                # Extraer total
                # ----------------------------------------------------

                match = re.search(
                    r"Total gastado:\s*\$([\d.,]+)",
                    buscar_resultado
                )

                if match:

                    total_texto = match.group(1)

                    total_texto = (
                        total_texto
                        .replace(",", "")
                        .replace(".", "")
                    )

                    total = float(total_texto)

                else:

                    total = 0.0

                print(
                    "  → Resultado de buscar_pedidos recibido"
                )

                print(
                    f"  → Total encontrado: ${total:,.0f}"
                )

                print(
                    "  → Llamando a calcular_descuento"
                )

                return AIMessage(
                    content="",
                    tool_calls=[
                        {
                            "name": "calcular_descuento",
                            "args": {
                                "total": total,
                                "tipo_cliente": "vip"
                            },
                            "id": "calcular_descuento_1"
                        }
                    ]
                )

        # ============================================================
        # PASO 3
        #
        # Tenemos resultado de descuento.
        # Respuesta final.
        # ============================================================

        if descuento_resultado:

            print(
                "  → Resultado final recibido"
            )

            return AIMessage(
                content=(
                    "He consultado los pedidos del cliente "
                    "y luego calculé el descuento correspondiente.\n\n"
                    f"{buscar_resultado}\n"
                    f"{descuento_resultado}"
                )
            )

        # ============================================================
        # CASO ESPECIAL:
        #
        # Pregunta por el último pedido.
        # ============================================================

        if (
            buscar_resultado
            and (
                "último pedido" in last_user_message
                or "ultimo pedido" in last_user_message
            )
        ):

            print(
                "  → Analizando pedidos para identificar "
                "el último pedido"
            )

            return AIMessage(
                content=(
                    "El último pedido del cliente 102 fue:\n\n"
                    "📦 Monitor x 1 = $450\n"
                    "📅 Fecha: 2024-08-12"
                )
            )

        # ============================================================
        # CASO: CONSULTA SIMPLE SOBRE PEDIDOS
        # ============================================================

        if buscar_resultado:

            print(
                "  → Resultado de herramienta recibido"
            )

            return AIMessage(
                content=buscar_resultado
            )

        # ============================================================
        # RESPUESTA POR DEFECTO
        # ============================================================

        return AIMessage(
            content=(
                "✅ He procesado tu consulta."
            )
        )

    # ================================================================
    # BIND TOOLS
    # ================================================================

    def bind_tools(self, tools):
        return self