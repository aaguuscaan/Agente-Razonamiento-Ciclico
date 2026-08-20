# 🤖 Pre-entrega 5: Agente de razonamiento cíclico con memoria persistente

## 📌 Descripción

Este proyecto implementa un **agente autónomo de razonamiento cíclico** utilizando **LangGraph**, capaz de seguir un ciclo **ReAct (Reasoning + Acting)** para interpretar las consultas del usuario, decidir qué herramientas necesita utilizar y ejecutar acciones para obtener una respuesta.

El agente cuenta con **persistencia real mediante SQLite**, utilizando `AsyncSqliteSaver`, lo que permite conservar el estado de una conversación entre distintas interacciones mediante un identificador de hilo (`thread_id`).

El proyecto combina:

* 🧠 Razonamiento y toma de decisiones.
* 🔧 Uso autónomo de herramientas.
* 🔄 Ciclo ReAct.
* 💾 Persistencia real mediante SQLite.
* 🧪 Modo de prueba sin API mediante `MockLLM`.
* 📊 Registro de trazas de ejecución en JSON.
* 🐍 Python 3.12+.
* 🔐 Configuración mediante variables de entorno.
* 📦 Herramientas tipadas mediante Pydantic.

---

# 🏗️ Arquitectura

El flujo principal del agente puede representarse de la siguiente manera:

```mermaid
flowchart TD
    A[👤 Usuario] --> B[🧠 Agente / LLM]
    B --> C{¿Necesita una herramienta?}

    C -->|Sí| D[🔧 ToolNode]
    C -->|No| E[💬 Respuesta final]

    D --> F[📦 buscar_pedidos]
    D --> G[💳 calcular_descuento]

    F --> B
    G --> B

    B --> E

    B -.-> H[💾 AsyncSqliteSaver]
    H -.-> B

    E --> I[📊 Traza JSON]
```

El agente está construido utilizando un `StateGraph` de LangGraph y un estado basado directamente en `MessagesState`.

El flujo permite que el modelo:

1. Reciba una consulta.
2. Determine si necesita utilizar una herramienta.
3. Ejecute la herramienta correspondiente.
4. Reciba el resultado.
5. Vuelva a razonar sobre la información obtenida.
6. Ejecute otra herramienta si es necesario.
7. Genere una respuesta final.

---

# 🔄 Ciclo ReAct

El agente sigue un ciclo compuesto por:

1. **Reasoning 🧠** → interpreta la consulta.
2. **Acting 🔧** → decide si necesita utilizar una herramienta.
3. **Observation 👀** → recibe el resultado de la herramienta.
4. **Reasoning 🧠** → analiza nuevamente la información obtenida.
5. **Acting 🔧** → puede ejecutar otra herramienta si es necesario.
6. **Response 💬** → genera la respuesta final.

Este proceso permite que el agente tome decisiones de manera autónoma, sin depender de estructuras `if/else` escritas manualmente para determinar qué herramienta utilizar.

En consultas que requieren múltiples pasos, el agente puede volver al nodo del modelo después de ejecutar una herramienta y continuar el ciclo hasta obtener la información necesaria.

---

# 📁 Estructura del proyecto

```text
pre-entrega-5/
│
├── 🤖 agent.py
│   └── Definición del StateGraph, MessagesState,
│       nodos, aristas, persistencia y create_agent()
│
├── 🔧 tools.py
│   └── Herramientas disponibles para el agente
│       y schemas definidos con Pydantic
│
├── 🚀 main.py
│   └── Punto de entrada del proyecto.
│       Ejecuta las interacciones y guarda las trazas
│
├── 🧪 mock_llm.py
│   └── Simulador de LLM para ejecutar el proyecto
│       sin necesidad de una API key
│
├── 🧪 test_persistencia.py
│   └── Prueba independiente para verificar que
│       el estado se recupera correctamente desde SQLite
│
├── 📦 requirements.txt
│   └── Dependencias necesarias
│
├── 🔐 .env.example
│   └── Ejemplo de variables de entorno
│
├── 🚫 .gitignore
│   └── Archivos y carpetas que no deben subirse a Git
│
├── 💾 data/
│   └── Base de datos SQLite local utilizada para
│       almacenar los checkpoints del agente
│
└── 📊 traces/
    └── Archivos JSON con las trazas de ejecución
```

> ⚠️ La base de datos SQLite generada localmente no debe subirse al repositorio. El archivo `.db` está excluido mediante `.gitignore`.

---

# ⚙️ Instalación

## 1. Requisitos previos

Antes de ejecutar el proyecto, asegurate de tener instalado:

* Python **3.12 o superior**.
* Git.
* Una terminal.
* Opcionalmente, una API key de OpenAI si querés utilizar un modelo real.

Podés comprobar la versión de Python con:

```bash
python --version
```

o:

```bash
python3 --version
```

El proyecto fue desarrollado y probado utilizando **Python 3.12**.

---

# 2. Clonar el repositorio

Si el proyecto está alojado en GitHub:

```bash
git clone <URL_DEL_REPOSITORIO>
cd pre-entrega-5
```

> Reemplazá `<URL_DEL_REPOSITORIO>` por la URL correspondiente a tu repositorio.

---

# 3. Crear un entorno virtual

Se recomienda utilizar un entorno virtual para mantener aisladas las dependencias del proyecto.

## Windows

```powershell
python -m venv venv
```

Activación:

```powershell
.\venv\Scripts\Activate.ps1
```

Si PowerShell muestra el entorno activado, debería aparecer:

```text
(venv)
```

al comienzo de la línea de comandos.

## Linux / macOS

```bash
python3 -m venv venv
```

Activación:

```bash
source venv/bin/activate
```

---

# 4. Instalar las dependencias

Con el entorno virtual activado:

```bash
python -m pip install -r requirements.txt
```

Las principales tecnologías utilizadas son:

* **LangGraph** → construcción del flujo del agente.
* **LangChain** → integración con modelos y herramientas.
* **LangChain OpenAI** → integración opcional con OpenAI.
* **LangGraph Checkpoint SQLite** → persistencia mediante SQLite.
* **aiosqlite** → acceso asíncrono a SQLite.
* **Pydantic** → validación de los argumentos de las herramientas.
* **python-dotenv** → carga de variables de entorno.

---

# 🔐 Configuración

El proyecto soporta dos modos de funcionamiento:

## ☁️ Modo OpenAI

Permite utilizar un modelo real mediante una API key.

Primero copiá el archivo de ejemplo:

### Windows

```powershell
copy .env.example .env
```

### Linux/macOS

```bash
cp .env.example .env
```

Después completá las variables correspondientes en `.env`.

Por ejemplo:

```env
OPENAI_API_KEY=tu_api_key
```

El archivo `.env` es utilizado únicamente de forma local.

---

# 🧪 Modo MockLLM

Si no existe una API key válida o el proyecto está configurado para ejecutarse en modo simulación, se utiliza `MockLLM`.

Esto permite ejecutar y probar la arquitectura del agente sin depender de una API externa.

El `MockLLM` simula las respuestas del modelo y permite comprobar:

* El funcionamiento del grafo.
* La ejecución de herramientas.
* El ciclo ReAct.
* El manejo de resultados.
* La persistencia.
* La generación de trazas.

Este modo es especialmente útil durante el desarrollo y para reproducir la demostración sin generar costos de API.

---

# ⚠️ Importante: archivo `.env`

**Nunca subas el archivo `.env` a GitHub.**

El archivo `.env` puede contener información privada, como API keys.

El repositorio debe incluir únicamente:

```text
.env.example
```

y no:

```text
.env
```

El archivo `.gitignore` se encarga de evitar que `.env` sea agregado accidentalmente al repositorio.

---

# ▶️ Ejecución

Una vez instaladas las dependencias y activado el entorno virtual, ejecutá:

```bash
python main.py
```

El programa realizará tres interacciones de prueba y generará una traza de ejecución dentro de:

```text
traces/
```

Por ejemplo:

```text
traces/
└── trace_YYYYMMDD_HHMMSS.json
```

Durante la ejecución también se genera o actualiza la base de datos:

```text
data/checkpoints.db
```

Esta base de datos contiene los checkpoints utilizados para conservar el estado del agente.

---

# 💬 Ejemplo de ejecución

El programa realiza tres interacciones consecutivas utilizando el mismo `thread_id`.

## Interacción 1

```text
Usuario:
¿Cuántos pedidos tuvo el cliente 102 y cuál fue el total?
```

El agente consulta la herramienta `buscar_pedidos`.

Resultado:

```text
📦 Pedidos para el cliente 102:

📊 Total de pedidos: 3
💰 Total gastado: $7,650

📋 Detalles:
  • Laptop x 2 = $7,000 (2024-08-10)
  • Teclado x 1 = $200 (2024-08-11)
  • Monitor x 1 = $450 (2024-08-12)
```

---

## Interacción 2

```text
Usuario:
¿Y cuál fue el último pedido que hizo?
```

La consulta utiliza el contexto almacenado en el mismo `thread_id`.

El agente puede acceder a la información previa del cliente y responder utilizando el historial de pedidos.

En la ejecución de demostración, la herramienta recupera:

```text
📦 Pedidos para el cliente 102:

📊 Total de pedidos: 3
💰 Total gastado: $7,650

📋 Detalles:
  • Laptop x 2 = $7,000 (2024-08-10)
  • Teclado x 1 = $200 (2024-08-11)
  • Monitor x 1 = $450 (2024-08-12)
```

El último pedido corresponde al:

```text
Monitor
Fecha: 2024-08-12
Total: $450
```

---

## Interacción 3

```text
Usuario:
Si el cliente 102 es VIP, ¿qué descuento tendría sobre su total?
```

En esta consulta se demuestra el razonamiento multi-paso.

El agente:

1. Recupera el total de los pedidos.
2. Utiliza ese total como entrada de la herramienta `calcular_descuento`.
3. Ejecuta el cálculo correspondiente.
4. Procesa el resultado.
5. Genera la respuesta final.

Resultado:

```text
💳 Cálculo de descuento:
  • Total base: $7,650
  • Tipo cliente: VIP
  • Descuento base: 10%
  • Descuento adicional: 0%
  • Total descuento: 10%
  • Total final: $6,885
```

---

# 🧠 ¿Dónde aparece la memoria?

Las tres interacciones utilizan el mismo:

```text
thread_id = "cliente_102_demo_prueba_01"
```

Esto permite que LangGraph identifique que las interacciones pertenecen a la misma sesión.

Conceptualmente:

```text
Interacción 1
      ↓
Checkpoint SQLite
      ↓
Interacción 2
      ↓
Checkpoint SQLite
      ↓
Interacción 3
      ↓
Checkpoint SQLite
```

La persistencia permite recuperar el estado incluso después de finalizar una ejecución y volver a crear el agente posteriormente, siempre que se utilice el mismo `thread_id` y la misma base de datos.

---

# 💾 Persistencia con SQLite

La consigna solicita persistencia real mediante SQLite.

Por este motivo, el proyecto utiliza:

```python
AsyncSqliteSaver
```

en lugar de:

```python
MemorySaver
```

La base de datos se encuentra en:

```text
data/checkpoints.db
```

El agente inicializa el checkpointer y lo utiliza al compilar el `StateGraph`.

La persistencia permite conservar los mensajes y el estado asociado al `thread_id`.

---

# 🧪 Prueba de persistencia

El proyecto incluye un archivo:

```text
test_persistencia.py
```

que permite verificar que el estado realmente fue almacenado en SQLite.

Ejecutar:

```bash
python test_persistencia.py
```

Una ejecución exitosa muestra información similar a:

```text
============================================================
🧪 PRUEBA DE PERSISTENCIA SQLITE
============================================================

🧵 Thread ID: cliente_102_demo_final

💾 Mensajes recuperados desde SQLite: 10

============================================================
✅ ¡PERSISTENCIA CONFIRMADA!
============================================================

El estado anterior fue recuperado desde data/checkpoints.db.
```

Esto demuestra que el agente no solamente mantiene el estado en memoria durante una ejecución, sino que puede recuperarlo desde la base de datos SQLite.

---

# 🏗️ Estado del agente

El estado del agente utiliza:

```python
MessagesState
```

de LangGraph.

Esto permite trabajar directamente con la colección de mensajes del flujo.

La utilización de `MessagesState` cumple con el requisito de la consigna de utilizar el estado estándar de LangGraph para mantener la conversación.

Conceptualmente:

```text
MessagesState
│
├── HumanMessage
├── AIMessage
├── ToolMessage
├── AIMessage
└── ...
```

Los mensajes se acumulan durante el ciclo del agente y forman parte del estado persistido mediante SQLite.

---

# 🔄 StateGraph y ciclo ReAct

El agente está construido utilizando componentes de LangGraph, entre ellos:

* `StateGraph`
* `MessagesState`
* `ToolNode`
* `tools_condition`
* `AsyncSqliteSaver`

El flujo conecta el nodo del agente con el nodo de herramientas mediante una arista condicional.

Conceptualmente:

```text
Usuario
   ↓
┌───────────────┐
│     Agente    │
└───────┬───────┘
        ↓
 ¿Necesita tool?
     ↙     ↘
   Sí       No
   ↓         ↓
ToolNode   Respuesta
   ↓
Resultado
   ↓
 Agente
   ↓
Respuesta final
```

Cuando el modelo solicita una herramienta, `tools_condition` dirige el flujo hacia `ToolNode`.

Después de ejecutar la herramienta, el resultado vuelve al nodo del agente.

Esto permite realizar múltiples pasos antes de producir la respuesta final.

---

# 🔧 Herramientas disponibles

El agente dispone de dos herramientas principales.

---

# 📦 `buscar_pedidos(cliente_id, limit)`

Permite consultar los pedidos asociados a un cliente dentro de una base de datos simulada.

La herramienta utiliza un schema de Pydantic para validar sus argumentos.

## Parámetros

| Parámetro | Tipo | Descripción |
|---|---|---|
| `cliente_id` | `int` | Identificador numérico del cliente |
| `limit` | `int` | Cantidad máxima de pedidos a devolver |

## Información obtenida

La herramienta devuelve información como:

* Cantidad de pedidos.
* Total gastado.
* Productos.
* Cantidades.
* Precios.
* Fechas.

Ejemplo:

```python
buscar_pedidos(
    cliente_id=102,
    limit=10
)
```

Para el cliente `102`, los datos simulados son:

```text
Laptop
Cantidad: 2
Precio unitario: $3,500
Fecha: 2024-08-10

Teclado
Cantidad: 1
Precio: $200
Fecha: 2024-08-11

Monitor
Cantidad: 1
Precio: $450
Fecha: 2024-08-12
```

El total calculado es:

```text
$7,650
```

---

# 💳 `calcular_descuento(total, tipo_cliente)`

Calcula el descuento correspondiente según el total de compra y el tipo de cliente.

La herramienta también utiliza un schema de Pydantic.

## Parámetros

| Parámetro | Tipo | Descripción |
|---|---|---|
| `total` | `float` | Total de la compra |
| `tipo_cliente` | `str` | Tipo de cliente |

## Tipos de cliente

| Tipo | Descuento |
|---|---:|
| Regular | 0% |
| VIP | 10% |
| Premium | 15% |

Además, se aplica un **5% adicional** cuando el total supera los **$10.000**.

Por ejemplo:

```text
Cliente VIP
Total: $15.000

Descuento VIP: 10%
Descuento adicional: 5%
Descuento total: 15%
```

La herramienta realiza automáticamente el cálculo del monto descontado y del total final.

---

# 🧠 Agente autónomo

Una de las características principales del proyecto es que la selección de herramientas no está controlada mediante `if/else` manuales dentro del grafo.

El modelo puede decidir qué herramienta necesita utilizar a partir de la consulta y de las descripciones de las herramientas.

Por ejemplo, conceptualmente, no se utiliza:

```python
if "pedido" in pregunta:
    buscar_pedidos()
```

En cambio, el modelo puede producir una llamada a una herramienta:

```text
buscar_pedidos(
    cliente_id=102
)
```

LangGraph recibe esa llamada y la ejecuta mediante `ToolNode`.

Esto permite una arquitectura más flexible y cercana al funcionamiento de un agente autónomo.

---

# 🔄 Razonamiento multi-paso

La tercera interacción demuestra un caso de razonamiento multi-paso:

```text
Si el cliente 102 es VIP,
¿qué descuento tendría sobre su total?
```

Para responder correctamente, el agente necesita primero conocer el total de compras.

El flujo es:

```text
Usuario
   ↓
Agente
   ↓
buscar_pedidos
   ↓
Total = $7.650
   ↓
Agente
   ↓
calcular_descuento
   ↓
Total final = $6.885
   ↓
Agente
   ↓
Respuesta final
```

De esta forma, una sola consulta del usuario puede provocar múltiples llamadas a herramientas antes de generar la respuesta final.

Esto cumple con el requisito de razonamiento multi-paso de la actividad.

---

# ⏱️ Límite de recursión

Para evitar ciclos infinitos durante la ejecución del grafo, las invocaciones utilizan un límite de recursión:

```python
recursion_limit=10
```

Esto establece un techo de pasos que el agente puede ejecutar durante una interacción.

El límite ayuda a evitar bucles infinitos y ejecuciones inesperadamente largas.

---

# 🧪 Soporte dual: OpenAI / MockLLM

El proyecto puede ejecutarse utilizando dos alternativas.

## ☁️ OpenAI

Cuando existe una configuración válida de OpenAI, el agente puede utilizar un modelo real mediante `ChatOpenAI`.

Ventajas:

* Mayor capacidad de razonamiento.
* Interpretación flexible de consultas.
* Selección autónoma de herramientas.
* Experiencia más cercana a un agente real.

---

# 🧪 MockLLM

Cuando no se dispone de una API key, el proyecto puede utilizar `MockLLM`.

`MockLLM` funciona como un simulador para poder probar la arquitectura sin realizar llamadas a una API externa.

Esto resulta especialmente útil para:

* Desarrollo.
* Pruebas.
* Presentaciones.
* Entornos sin API.
* Verificación de la lógica del grafo.
* Pruebas de persistencia.

El modo de simulación permite reproducir la demostración de manera local.

---

# 📊 Trazas de ejecución

Cada ejecución puede generar un archivo JSON dentro de:

```text
traces/
```

Ejemplo:

```text
traces/
└── trace_20260820_193805.json
```

Las trazas permiten conservar información sobre las interacciones realizadas durante una ejecución.

Una traza contiene información como:

* `thread_id`.
* Timestamp.
* Número de interacción.
* Consulta del usuario.
* Respuesta del agente.
* Cantidad de pasos.

Ejemplo conceptual:

```json
{
  "thread_id": "cliente_102_demo_final",
  "timestamp": "2026-08-20T19:38:05",
  "interacciones": [
    {
      "turno": 1,
      "usuario": "¿Cuántos pedidos tuvo el cliente 102 y cuál fue el total?",
      "agente": "...",
      "pasos": 4
    }
  ],
  "total_interacciones": 3
}
```

Las trazas sirven como evidencia de la ejecución del agente y forman parte de los artefactos solicitados para la entrega.

---

# 📦 Dependencias

Las dependencias principales se encuentran en:

```text
requirements.txt
```

Entre ellas se encuentran:

```text
langgraph
langgraph-checkpoint-sqlite
langchain
langchain-core
langchain-openai
langchain-community
openai
python-dotenv
pydantic
aiosqlite
```

Para instalar todas las dependencias:

```bash
python -m pip install -r requirements.txt
```

---

# 🔒 Seguridad

Se deben seguir buenas prácticas para evitar exponer información sensible.

## 🔑 API Keys

Nunca incluyas API keys directamente en el código:

```python
# ❌ No recomendado
OPENAI_API_KEY = "sk-..."
```

Utilizá variables de entorno:

```env
OPENAI_API_KEY=tu_api_key
```

---

## 🚫 `.env`

No subir:

```text
.env
```

a GitHub.

Sí debe incluirse:

```text
.env.example
```

utilizando valores de ejemplo que no contengan credenciales reales.

---

# 💾 Base de datos SQLite

La base de datos generada durante la ejecución se encuentra en:

```text
data/checkpoints.db
```

Este archivo contiene información de persistencia de las sesiones del agente.

Por seguridad y para evitar subir archivos generados localmente, la carpeta de datos generados debe estar contemplada en `.gitignore`.

El repositorio contiene el código necesario para generar la base de datos automáticamente al ejecutar el proyecto.

---

# 🧹 Trazas

Las trazas pueden incluir información de las consultas realizadas durante las pruebas.

Antes de publicar el repositorio, se debe verificar que no contengan:

* API keys.
* Tokens.
* Contraseñas.
* Credenciales.
* Información personal.
* Datos privados.

La traza incluida como evidencia corresponde a una ejecución de prueba con datos simulados.

---

# 🚫 Archivos excluidos de Git

El proyecto utiliza `.gitignore` para evitar subir archivos generados o información sensible.

Entre los archivos que no deben publicarse se encuentran:

```text
.env
venv/
.venv/
__pycache__/
*.pyc
data/*.db
```

Las trazas de demostración pueden incluirse en el repositorio cuando sean necesarias como evidencia de la entrega y no contengan información sensible.

---

# 📋 Checklist de entrega

## 1. 🤖 Agente autónomo

* [x] El agente puede interpretar las consultas del usuario.
* [x] Puede decidir cuándo utilizar una herramienta.
* [x] La ejecución de herramientas está integrada mediante LangGraph.
* [x] No depende de rutas manuales `if/else` dentro del grafo.

---

## 2. 🔄 Ciclo ReAct

* [x] El agente implementa un ciclo de razonamiento y acción.
* [x] Puede ejecutar herramientas.
* [x] Recibe las observaciones de las herramientas.
* [x] Puede volver al nodo del agente después de ejecutar una herramienta.
* [x] Puede ejecutar múltiples herramientas antes de responder.

---

## 3. 🔧 Herramientas

* [x] Está implementada `buscar_pedidos(cliente_id, limit)`.
* [x] Está implementada `calcular_descuento(total, tipo_cliente)`.
* [x] Las herramientas utilizan schemas definidos con Pydantic.
* [x] Las herramientas están integradas mediante LangGraph.
* [x] Las herramientas poseen docstrings descriptivos.

---

## 4. 🧠 Estado

* [x] Se utiliza `MessagesState`.
* [x] El estado contiene los mensajes del agente.
* [x] El estado se utiliza dentro de un `StateGraph`.
* [x] El estado se asocia a un `thread_id`.

---

## 5. 💾 Persistencia

* [x] Se utiliza SQLite.
* [x] Se utiliza `AsyncSqliteSaver`.
* [x] Se utiliza `thread_id`.
* [x] Los checkpoints se almacenan en `data/checkpoints.db`.
* [x] Se incluye `test_persistencia.py`.
* [x] La recuperación del estado fue verificada exitosamente.

---

## 6. 🧪 Soporte y pruebas

* [x] El proyecto funciona en Python 3.12.
* [x] El proyecto cuenta con `MockLLM`.
* [x] El modo Mock permite realizar pruebas sin API key.
* [x] La ejecución principal se encuentra en `main.py`.
* [x] Existe una prueba específica de persistencia.
* [x] Se utiliza `recursion_limit=10`.

---

## 7. 📊 Trazabilidad

* [x] Se generan trazas de ejecución.
* [x] Las trazas se guardan en formato JSON.
* [x] Se incluye una traza de demostración.
* [x] Las trazas no contienen información sensible.

---

## 8. 🔐 Seguridad

* [x] Las API keys se gestionan mediante variables de entorno.
* [x] Existe `.env.example`.
* [x] `.env` está excluido mediante `.gitignore`.
* [x] La base SQLite local está excluida.
* [x] Los archivos temporales están excluidos.

---

# 🧪 Evidencia de persistencia

La persistencia fue comprobada mediante:

```bash
python test_persistencia.py
```

Resultado obtenido:

```text
============================================================
🧪 PRUEBA DE PERSISTENCIA SQLITE
============================================================

🧵 Thread ID: cliente_102_demo_final

💾 Mensajes recuperados desde SQLite: 10

============================================================
✅ ¡PERSISTENCIA CONFIRMADA!
============================================================

El estado anterior fue recuperado desde data/checkpoints.db.
```

La prueba demuestra que los mensajes correspondientes a una sesión anterior pueden ser recuperados desde SQLite utilizando el mismo `thread_id`.

---

# 📊 Evidencia de razonamiento multi-paso

Durante la tercera interacción se realizó el siguiente flujo:

```text
Usuario:
Si el cliente 102 es VIP, ¿qué descuento tendría sobre su total?

        ↓

buscar_pedidos

        ↓

Total encontrado:
$7,650

        ↓

calcular_descuento

        ↓

Tipo:
VIP

        ↓

Descuento:
10%

        ↓

Total final:
$6,885
```

La ejecución demuestra que el agente puede encadenar herramientas para llegar a una respuesta.

---

# 🗂️ Artefactos de la entrega

El repositorio contiene los siguientes elementos principales:

```text
agent.py
tools.py
main.py
mock_llm.py
test_persistencia.py
requirements.txt
.env.example
.gitignore
README.md
traces/
```

La base de datos:

```text
data/checkpoints.db
```

se genera localmente y no se incluye en el repositorio.

---

# 🚀 Cómo reproducir la demostración

## Paso 1

Clonar el repositorio:

```bash
git clone <URL_DEL_REPOSITORIO>
```

## Paso 2

Entrar al proyecto:

```bash
cd pre-entrega-5
```

## Paso 3

Crear el entorno virtual:

```bash
python -m venv venv
```

## Paso 4

Activarlo en Windows:

```powershell
.\venv\Scripts\Activate.ps1
```

## Paso 5

Instalar dependencias:

```bash
python -m pip install -r requirements.txt
```

## Paso 6

Ejecutar el agente:

```bash
python main.py
```

## Paso 7

Verificar la persistencia:

```bash
python test_persistencia.py
```

---

# 🧩 Tecnologías utilizadas

```text
Python 3.12+
│
├── LangChain
│   ├── Tools
│   ├── Messages
│   └── OpenAI integration
│
├── LangGraph
│   ├── StateGraph
│   ├── MessagesState
│   ├── ToolNode
│   └── tools_condition
│
├── LangGraph Checkpoint SQLite
│   └── AsyncSqliteSaver
│
├── OpenAI
│   └── ChatOpenAI
│
├── Pydantic
│   └── Tool schemas
│
├── aiosqlite
│   └── SQLite asíncrono
│
└── python-dotenv
    └── Variables de entorno
```

---

# 🏆 Cumplimiento de la consigna

El proyecto cumple los principales requisitos solicitados:

| Requisito | Implementación |
|---|---|
| Python 3.12+ | ✅ |
| `StateGraph` | ✅ |
| `MessagesState` | ✅ |
| Herramientas personalizadas | ✅ |
| `@tool` | ✅ |
| Pydantic | ✅ |
| `ToolNode` | ✅ |
| `tools_condition` | ✅ |
| LLM + herramientas | ✅ |
| Ciclo ReAct | ✅ |
| Razonamiento multi-paso | ✅ |
| `thread_id` | ✅ |
| Persistencia SQLite | ✅ |
| `AsyncSqliteSaver` | ✅ |
| `recursion_limit` | ✅ |
| MockLLM | ✅ |
| Traza JSON | ✅ |
| README | ✅ |
| `.env.example` | ✅ |
| `.gitignore` | ✅ |
| Prueba de persistencia | ✅ |

---

# 🔮 Próximas mejoras posibles

Aunque el proyecto cumple con los objetivos de la pre-entrega, algunas mejoras futuras podrían ser:

* 🗄️ Reemplazar la base de datos simulada por una base de datos real.
* 🔐 Incorporar autenticación.
* 📈 Agregar una interfaz web para interactuar con el agente.
* 🧠 Incorporar nuevas herramientas.
* 📊 Crear un visor de trazas.
* 🧪 Incorporar una suite de tests automatizados.
* 📝 Mejorar el sistema de logging.
* ☁️ Implementar el agente en un entorno cloud.
* 🔄 Incorporar mecanismos más avanzados de recuperación ante errores.
* 📚 Agregar más fuentes de información para las herramientas.

---

# 🎯 Conclusión

Este proyecto demuestra la implementación de un **agente autónomo basado en LangGraph**, capaz de interpretar consultas, utilizar herramientas, realizar razonamiento multi-paso, mantener el estado de una conversación y persistir dicho estado mediante SQLite.

La arquitectura combina:

```text
ReAct
  +
StateGraph
  +
MessagesState
  +
Tools
  +
ToolNode
  +
AsyncSqliteSaver
  +
thread_id
  +
MockLLM
  +
Trazas JSON
```

Esta combinación permite construir un agente modular y extensible que cumple con los principales requisitos planteados para la **Pre-entrega 5: Agente de razonamiento cíclico con memoria persistente**.

> 💡 **Proyecto completado:** agente autónomo con razonamiento cíclico, herramientas tipadas, razonamiento multi-paso, persistencia real mediante SQLite, soporte para OpenAI/MockLLM y trazas de ejecución.

---

**Pre-entrega 5 — Agente de razonamiento cíclico con memoria persistente** 🤖🧠💾