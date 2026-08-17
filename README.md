# 🤖 Pre-entrega 5: Agente de razonamiento cíclico con memoria persistente

## 📌 Descripción

Este proyecto implementa un **agente autónomo de razonamiento cíclico** utilizando **LangGraph**, capaz de seguir un ciclo **ReAct (Reasoning + Acting)** para interpretar las consultas del usuario, decidir qué herramientas necesita utilizar y ejecutar acciones para obtener una respuesta.

El agente cuenta con **memoria persistente mediante `MemorySaver`**, lo que le permite mantener el contexto de una conversación entre distintas interacciones utilizando un identificador de hilo (`thread_id`).

El proyecto está pensado como una implementación práctica de un agente que combina:

* 🧠 Razonamiento y toma de decisiones.
* 🔧 Uso autónomo de herramientas.
* 🔄 Ciclo ReAct.
* 💾 Memoria persistente.
* 🧪 Modo de prueba sin API mediante `MockLLM`.
* 📊 Registro de trazas de ejecución.
* 🐍 Python 3.12+.

---

## 🏗️ Arquitectura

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

    B -.-> H[💾 MemorySaver]
    H -.-> B

    E --> I[📊 Traza JSON]
```

### 🔄 Flujo ReAct

El agente sigue un ciclo compuesto por:

1. **Reasoning 🧠** → interpreta la consulta.
2. **Acting 🔧** → decide si necesita utilizar una herramienta.
3. **Observation 👀** → recibe el resultado de la herramienta.
4. **Reasoning 🧠** → analiza nuevamente la información obtenida.
5. **Acting 🔧** → puede ejecutar otra herramienta si es necesario.
6. **Response 💬** → genera la respuesta final.

Este proceso permite que el agente tome decisiones de manera autónoma, sin depender de estructuras `if/else` escritas manualmente para determinar qué herramienta utilizar.

---

## 📁 Estructura del proyecto

```text
pre-entrega-5/
│
├── 🤖 agent.py
│   └── Definición del StateGraph, nodos, aristas,
│       persistencia y función create_agent()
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
├── 📦 requirements.txt
│   └── Dependencias necesarias
│
├── 🔐 .env.example
│   └── Ejemplo de variables de entorno
│
├── 🚫 .gitignore
│   └── Archivos y carpetas que no deben subirse a Git
│
└── 📊 traces/
    └── Archivos JSON con las trazas de ejecución
```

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

---

## 2. Clonar el repositorio

Si el proyecto está alojado en GitHub:

```bash
git clone <URL_DEL_REPOSITORIO>
cd pre-entrega-5
```

> Reemplazá `<URL_DEL_REPOSITORIO>` por la URL correspondiente a tu repositorio.

---

## 3. Crear un entorno virtual

Se recomienda utilizar un entorno virtual para mantener aisladas las dependencias del proyecto.

### Windows

```bash
python -m venv .venv
```

Activación:

```bash
.venv\Scripts\activate
```

### Linux / macOS

```bash
python3 -m venv .venv
```

Activación:

```bash
source .venv/bin/activate
```

Una vez activado, deberías ver `(.venv)` al comienzo de la línea de comandos.

---

## 4. Instalar las dependencias

Con el entorno virtual activado:

```bash
pip install -r requirements.txt
```

Las principales tecnologías utilizadas son:

* **LangChain** → integración con modelos y herramientas.
* **LangGraph** → construcción del flujo del agente.
* **OpenAI** → utilización opcional de un modelo real.
* **Pydantic** → validación de los argumentos de las herramientas.
* **python-dotenv** → carga de variables de entorno.

---

# 🔐 Configuración

El proyecto soporta dos modos de funcionamiento:

### ☁️ Modo OpenAI

Permite utilizar un modelo real mediante una API key.

Primero copiá el archivo de ejemplo:

```bash
copy .env.example .env
```

En Linux/macOS:

```bash
cp .env.example .env
```

Después completá las variables correspondientes en `.env`.

Por ejemplo:

```env
OPENAI_API_KEY=tu_api_key
```

### 🧪 Modo MockLLM

Si no existe una API key válida, el proyecto puede utilizar automáticamente `MockLLM`.

Esto permite ejecutar y probar la lógica del agente sin depender de una API externa.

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

El archivo `.gitignore` debe encargarse de evitar que `.env` sea agregado accidentalmente al repositorio.

---

# ▶️ Ejecución

Una vez instaladas las dependencias y activado el entorno virtual, ejecutá:

```bash
python main.py
```

El programa realizará las tres interacciones de prueba y generará una traza de ejecución dentro de:

```text
traces/
```

Por ejemplo:

```text
traces/
└── trace_YYYYMMDD_HHMMSS.json
```

---

# 💬 Ejemplo de ejecución

El programa realiza tres interacciones consecutivas utilizando la memoria del agente.

```text
==================================================
INTERACCIÓN 1: Consultar pedidos del cliente 102
==================================================
Usuario: ¿Cuántos pedidos tuvo el cliente 102 y cuál fue el total?

Agente: 📦 Pedidos para el cliente 102:
📊 Total de pedidos: 3
💰 Total gastado: $4,150
📋 Detalles:
• Laptop x 2 = $7,000 (2024-08-10)
• Teclado x 1 = $200 (2024-08-11)
• Monitor x 1 = $450 (2024-08-12)


==================================================
INTERACCIÓN 2: Preguntar sobre el último pedido
==================================================
Usuario: ¿Y cuál fue el último pedido que hizo?

Agente: El último pedido fue un Monitor por $450 el 2024-08-12.


==================================================
INTERACCIÓN 3: Calcular descuento
==================================================
Usuario: Si el cliente 102 es VIP, ¿qué descuento tendría sobre su total?

Agente: 💳 Cálculo de descuento:
• Total base: $4,150
• Tipo cliente: VIP
• Descuento: 10%
• Total final: $3,735
```

### 🧠 ¿Dónde aparece la memoria?

La segunda interacción:

```text
¿Y cuál fue el último pedido que hizo?
```

depende del contexto obtenido durante la primera interacción.

El agente puede utilizar la información previamente almacenada en el mismo `thread_id`, demostrando el funcionamiento de la memoria persistente.

---

# 🔧 Herramientas disponibles

El agente dispone de dos herramientas principales.

## 📦 `buscar_pedidos(cliente_id, limit)`

Permite consultar los pedidos asociados a un cliente dentro de una base de datos simulada.

### Parámetros

| Parámetro    | Tipo  | Descripción                           |
| ------------ | ----- | ------------------------------------- |
| `cliente_id` | `int` | Identificador del cliente             |
| `limit`      | `int` | Cantidad máxima de pedidos a devolver |

### Información obtenida

La herramienta devuelve información como:

* Cantidad de pedidos.
* Total gastado.
* Productos.
* Cantidades.
* Precios.
* Fechas.

Ejemplo conceptual:

```python
buscar_pedidos(
    cliente_id=102,
    limit=10
)
```

---

## 💳 `calcular_descuento(total, tipo_cliente)`

Calcula el descuento correspondiente según el total de compra y el tipo de cliente.

### Parámetros

| Parámetro      | Tipo    | Descripción        |
| -------------- | ------- | ------------------ |
| `total`        | `float` | Total de la compra |
| `tipo_cliente` | `str`   | Tipo de cliente    |

### Tipos de cliente

| Tipo    | Descuento |
| ------- | --------: |
| Regular |        0% |
| VIP     |       10% |
| Premium |       15% |

Además, se aplica un **5% adicional** cuando el total supera los **$10.000**.

Por ejemplo:

```text
Cliente VIP
Total: $15.000

Descuento VIP: 10%
Descuento adicional por superar $10.000: 5%
```

La herramienta se encarga de realizar el cálculo correspondiente.

---

# 🧠 Agente autónomo

Una de las características principales del proyecto es que la selección de herramientas **no está controlada mediante `if/else` manuales**.

En lugar de programar algo como:

```python
if "pedido" in pregunta:
    buscar_pedidos()
```

el agente utiliza el modelo y el flujo de **LangGraph** para decidir cuándo necesita una herramienta.

Esto permite una arquitectura más flexible y cercana al funcionamiento de un agente autónomo.

---

# 🔄 StateGraph y ciclo ReAct

El agente está construido utilizando componentes de **LangGraph**, entre ellos:

* `StateGraph`
* `MessagesState`
* `ToolNode`
* `MemorySaver`

El flujo conecta el nodo del agente con el nodo de herramientas.

De esta manera, el agente puede:

```text
Usuario
   ↓
Agente
   ↓
¿Necesita herramienta?
   ↓
ToolNode
   ↓
Resultado
   ↓
Agente
   ↓
Respuesta
```

Si la respuesta requiere múltiples pasos, el ciclo puede repetirse antes de finalizar.

---

# 💾 Memoria persistente

El proyecto utiliza:

```python
MemorySaver
```

como mecanismo de persistencia del estado.

Las conversaciones se identifican mediante un:

```text
thread_id
```

Esto permite que distintas interacciones pertenecientes al mismo hilo compartan contexto.

Conceptualmente:

```text
thread_id = "cliente-102"

Interacción 1
      ↓
MemorySaver
      ↓
Interacción 2
      ↓
MemorySaver
      ↓
Interacción 3
```

Gracias a esto, el agente puede mantener información relevante entre las diferentes consultas.

---

# 🧪 Soporte dual: OpenAI / MockLLM

El proyecto puede ejecutarse utilizando dos alternativas.

## ☁️ OpenAI

Cuando existe una configuración válida de OpenAI, el agente puede utilizar un modelo real mediante `ChatOpenAI`.

Ventajas:

* Mayor capacidad de razonamiento.
* Interpretación flexible de las consultas.
* Selección autónoma de herramientas.
* Experiencia más cercana a un agente real.

---

## 🧪 MockLLM

Cuando no se dispone de una API key, el proyecto puede utilizar `MockLLM`.

`MockLLM` funciona como un simulador para poder probar la arquitectura sin realizar llamadas a una API externa.

Esto resulta especialmente útil para:

* Desarrollo.
* Pruebas.
* Presentaciones.
* Entornos sin conexión a una API.
* Verificación de la lógica del grafo.

La detección del modo de funcionamiento se realiza automáticamente.

---

# 📊 Trazas de ejecución

Cada ejecución puede generar un archivo JSON dentro de:

```text
traces/
```

Estas trazas permiten conservar información sobre la ejecución del agente y facilitan el análisis del comportamiento del sistema.

Ejemplo:

```text
traces/
└── trace_20260817_120500.json
```

Una traza puede contener información relacionada con:

* Interacciones del usuario.
* Respuestas del agente.
* Uso de herramientas.
* Estados del flujo.
* Resultados obtenidos.
* Información de ejecución.

Esto permite analizar posteriormente cómo se desarrolló el ciclo del agente.

---

# 📦 Dependencias

Las dependencias principales se encuentran en:

```text
requirements.txt
```

El proyecto utiliza:

```text
Python 3.12+
LangChain
LangGraph
OpenAI
Pydantic
python-dotenv
```

Para instalar todas las dependencias:

```bash
pip install -r requirements.txt
```

---

# 🔒 Seguridad

Se deben seguir algunas buenas prácticas para evitar exponer información sensible.

### 🔑 API Keys

Nunca incluyas API keys directamente en el código:

```python
# ❌ No recomendado
OPENAI_API_KEY = "sk-..."
```

Utilizá variables de entorno:

```env
OPENAI_API_KEY=tu_api_key
```

y cargalas mediante `python-dotenv`.

### 🚫 `.env`

No subas:

```text
.env
```

a GitHub.

Sí podés subir:

```text
.env.example
```

utilizando valores de ejemplo que no contengan credenciales reales.

### 🧹 Trazas

Antes de publicar el repositorio, verificá que los archivos de `traces/` no contengan:

* API keys.
* Tokens.
* Contraseñas.
* Información personal.
* Credenciales.
* Datos privados.

### 🛡️ Repositorio

También se recomienda revisar el historial de Git antes de publicar el proyecto para asegurarse de que ninguna credencial haya sido agregada accidentalmente en commits anteriores.

---

# 📋 Checklist de entrega

### 1. 🤖 Agente autónomo

* [ ] El agente puede interpretar las consultas del usuario.
* [ ] Decide autónomamente cuándo utilizar una herramienta.
* [ ] No depende de `if/else` manuales para seleccionar herramientas.

### 2. 🔄 Ciclo ReAct

* [ ] El agente implementa razonamiento y acción.
* [ ] Puede ejecutar herramientas.
* [ ] Recibe las observaciones de las herramientas.
* [ ] Puede volver a razonar antes de responder.

### 3. 🔧 Herramientas

* [ ] Está implementada `buscar_pedidos(cliente_id, limit)`.
* [ ] Está implementada `calcular_descuento(total, tipo_cliente)`.
* [ ] Las herramientas utilizan schemas definidos con Pydantic.
* [ ] Las herramientas están integradas mediante LangGraph.

### 4. 💾 Memoria persistente

* [ ] Se utiliza `MemorySaver`.
* [ ] Se utiliza `thread_id`.
* [ ] El agente mantiene contexto entre las interacciones.
* [ ] Se realizan tres interacciones consecutivas.

### 5. 🧪 Soporte y pruebas

* [ ] El proyecto funciona utilizando OpenAI.
* [ ] El proyecto cuenta con `MockLLM`.
* [ ] El modo Mock permite realizar pruebas sin API key.
* [ ] La ejecución principal se encuentra en `main.py`.

### 6. 📊 Trazabilidad

* [ ] Se generan trazas de ejecución.
* [ ] Las trazas se guardan en formato JSON.
* [ ] La carpeta `traces/` se encuentra incluida en el proyecto.
* [ ] Las trazas no contienen información sensible.

---

# ✅ Estado del proyecto

**Estado actual: COMPLETADO** 🎉

* [x] Agente autónomo implementado.
* [x] Ciclo ReAct implementado.
* [x] `StateGraph` configurado.
* [x] `MessagesState` utilizado.
* [x] `ToolNode` integrado.
* [x] Herramienta `buscar_pedidos` implementada.
* [x] Herramienta `calcular_descuento` implementada.
* [x] Schemas Pydantic implementados.
* [x] Memoria mediante `MemorySaver`.
* [x] Persistencia mediante `thread_id`.
* [x] Soporte para OpenAI.
* [x] Soporte para `MockLLM`.
* [x] Detección automática del modo de ejecución.
* [x] Tres interacciones consecutivas.
* [x] Razonamiento multi-paso.
* [x] Generación de trazas JSON.
* [x] Configuración mediante variables de entorno.
* [x] `.gitignore` configurado.
* [x] Documentación completa.

---

# 🚀 Próximas mejoras posibles

Aunque el proyecto se encuentra completo para la entrega, algunas mejoras futuras podrían ser:

* 🗄️ Reemplazar la base de datos simulada por una base de datos real.
* 🔐 Incorporar un sistema de autenticación.
* 📈 Agregar una interfaz web para interactuar con el agente.
* 🧠 Incorporar más herramientas.
* 📊 Crear un visor de trazas.
* 🧪 Agregar tests automatizados.
* 📝 Mejorar el sistema de logging.
* ☁️ Implementar el agente en un entorno cloud.

---

# 👩‍💻 Tecnologías

```text
Python 3.12+
│
├── LangChain
├── LangGraph
│   ├── StateGraph
│   ├── MessagesState
│   ├── ToolNode
│   └── MemorySaver
│
├── OpenAI
│   └── ChatOpenAI
│
├── Pydantic
└── python-dotenv
```

---

## 🎯 Conclusión

Este proyecto demuestra la implementación de un **agente autónomo basado en LangGraph**, capaz de razonar sobre las consultas, utilizar herramientas, mantener memoria entre interacciones y registrar sus ejecuciones.

La combinación de **ReAct + herramientas + memoria persistente + trazabilidad** permite construir una arquitectura modular y extensible, preparada para incorporar nuevas funcionalidades en futuras versiones.

> 💡 **Proyecto completado:** agente autónomo con razonamiento cíclico, herramientas, memoria persistente, soporte dual OpenAI/MockLLM y trazas de ejecución.

---

**Pre-entrega 5 — Agente de razonamiento cíclico con memoria persistente** 🤖🧠💾
