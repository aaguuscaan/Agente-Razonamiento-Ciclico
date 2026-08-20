from pydantic import BaseModel, Field
from langchain_core.tools import tool


# ============================================================
# BASE DE DATOS SIMULADA
# ============================================================

ORDENES = {
    102: [
        {
            "id": 1,
            "producto": "Laptop",
            "cantidad": 2,
            "precio": 3500,
            "fecha": "2024-08-10"
        },
        {
            "id": 2,
            "producto": "Teclado",
            "cantidad": 1,
            "precio": 200,
            "fecha": "2024-08-11"
        },
        {
            "id": 3,
            "producto": "Monitor",
            "cantidad": 1,
            "precio": 450,
            "fecha": "2024-08-12"
        },
    ],

    103: [
        {
            "id": 4,
            "producto": "Mouse",
            "cantidad": 3,
            "precio": 75,
            "fecha": "2024-08-09"
        },
    ],

    104: [
        {
            "id": 5,
            "producto": "Laptop",
            "cantidad": 1,
            "precio": 3500,
            "fecha": "2024-08-10"
        },
        {
            "id": 6,
            "producto": "Monitor",
            "cantidad": 2,
            "precio": 900,
            "fecha": "2024-08-13"
        },
    ]
}


# ============================================================
# TOOL 1 — BUSCAR PEDIDOS
# ============================================================

class BuscarPedidosInput(BaseModel):

    cliente_id: int = Field(
        description="ID numérico del cliente para buscar sus pedidos",
        ge=1
    )

    limit: int = Field(
        default=5,
        description="Número máximo de pedidos a devolver"
    )


@tool(args_schema=BuscarPedidosInput)
def buscar_pedidos(
    cliente_id: int,
    limit: int = 5
) -> str:
    """
    Busca los pedidos de un cliente específico.

    Usar esta herramienta cuando el usuario pregunte:
    - cuántos pedidos tiene un cliente;
    - cuánto gastó;
    - cuáles fueron sus compras;
    - cuál fue su último pedido;
    - o cualquier información relacionada con su historial
      de pedidos.

    Devuelve la cantidad de pedidos, el total gastado y
    el detalle de cada pedido.
    """

    if cliente_id not in ORDENES:
        return (
            f"❌ Cliente {cliente_id} "
            "no encontrado en la base de datos."
        )

    pedidos = ORDENES[cliente_id][:limit]

    total = sum(
        p["precio"] * p["cantidad"]
        for p in pedidos
    )

    respuesta = (
        f"📦 Pedidos para el cliente {cliente_id}:\n\n"
    )

    respuesta += (
        f"📊 Total de pedidos: {len(pedidos)}\n"
    )

    respuesta += (
        f"💰 Total gastado: ${total:,.0f}\n\n"
    )

    respuesta += "📋 Detalles:\n"

    for pedido in pedidos:

        subtotal = (
            pedido["precio"] *
            pedido["cantidad"]
        )

        respuesta += (
            f"  • {pedido['producto']} "
            f"x {pedido['cantidad']} = "
            f"${subtotal:,.0f} "
            f"({pedido['fecha']})\n"
        )

    return respuesta


# ============================================================
# TOOL 2 — CALCULAR DESCUENTO
# ============================================================

class DescuentoInput(BaseModel):

    total: float = Field(
        description="Monto total sobre el cual calcular el descuento",
        gt=0
    )

    tipo_cliente: str = Field(
        default="regular",
        description=(
            "Tipo de cliente: regular, vip o premium"
        )
    )


@tool(args_schema=DescuentoInput)
def calcular_descuento(
    total: float,
    tipo_cliente: str = "regular"
) -> str:
    """
    Calcula el descuento aplicable sobre un total.

    Reglas:
    - Regular: 0%
    - VIP: 10%
    - Premium: 15%
    - Si el total supera $10.000 se agrega un 5% adicional.

    Usar esta herramienta cuando el usuario pregunte
    cuánto descuento corresponde o cuál sería el total
    final después del descuento.
    """

    tipo_cliente = tipo_cliente.lower()

    if tipo_cliente not in [
        "regular",
        "vip",
        "premium"
    ]:
        return (
            f"❌ Tipo de cliente '{tipo_cliente}' no válido. "
            "Usá 'regular', 'vip' o 'premium'."
        )

    descuentos = {
        "regular": 0.0,
        "vip": 0.10,
        "premium": 0.15
    }

    descuento_base = descuentos[tipo_cliente]

    descuento_adicional = (
        0.05
        if total > 10000
        else 0.0
    )

    descuento_total = (
        descuento_base +
        descuento_adicional
    )

    monto_descuento = (
        total *
        descuento_total
    )

    total_final = (
        total -
        monto_descuento
    )

    return (
        f"💳 Cálculo de descuento:\n"
        f"  • Total base: ${total:,.0f}\n"
        f"  • Tipo cliente: {tipo_cliente.upper()}\n"
        f"  • Descuento base: {descuento_base * 100:.0f}%\n"
        f"  • Descuento adicional: {descuento_adicional * 100:.0f}%\n"
        f"  • Total descuento: {descuento_total * 100:.0f}%\n"
        f"  • Total final: ${total_final:,.0f}"
    )


# ============================================================
# LISTA DE HERRAMIENTAS
# ============================================================

tools = [
    buscar_pedidos,
    calcular_descuento
]