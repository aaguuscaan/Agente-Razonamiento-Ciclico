# mock_llm.py - Simulador de LLM para pruebas sin API
from langchain_core.messages import AIMessage
from typing import List, Any

class MockLLM:
    """
    Simula un LLM para pruebas sin API key.
    Recuerda qué herramientas ya usó y usa los resultados reales.
    """
    
    def __init__(self):
        self.step = 0
        self.tools_used = {}
    
    def invoke(self, messages: List[Any]):
        return self._get_response(messages)
    
    async def ainvoke(self, messages: List[Any]):
        return self._get_response(messages)
    
    def _get_response(self, messages: List[Any]):
        self.step += 1
        
        # Buscar el último mensaje de herramienta (ToolMessage)
        tool_result = None
        last_user_message = None
        
        for msg in messages:
            if hasattr(msg, 'type') and msg.type == 'human':
                last_user_message = msg.content.lower()
            elif hasattr(msg, 'type') and msg.type == 'tool':
                tool_result = msg.content
            elif isinstance(msg, dict) and msg.get('type') == 'tool':
                tool_result = msg.get('content')
        
        # Si hay un resultado de herramienta, USARLO
        if tool_result:
            print(f"  → Usando resultado de herramienta")
            return AIMessage(content=tool_result)
        
        # Si no hay resultado, decidir si llamar a una herramienta
        if last_user_message:
            tool_calls = []
            
            if ("pedidos" in last_user_message or "cliente" in last_user_message) and not self.tools_used.get("buscar_pedidos", False):
                tool_calls.append({
                    "name": "buscar_pedidos",
                    "args": {"cliente_id": 102, "limit": 3},
                    "id": f"call_{self.step}"
                })
                self.tools_used["buscar_pedidos"] = True
                print(f"  → Llamando a buscar_pedidos")
            
            elif ("descuento" in last_user_message or "vip" in last_user_message) and not self.tools_used.get("calcular_descuento", False):
                tool_calls.append({
                    "name": "calcular_descuento",
                    "args": {"total": 4150.0, "tipo_cliente": "vip"},
                    "id": f"call_{self.step}"
                })
                self.tools_used["calcular_descuento"] = True
                print(f"  → Llamando a calcular_descuento")
            
            if tool_calls:
                return AIMessage(content="", tool_calls=tool_calls)
        
        # Respuesta por defecto
        return AIMessage(content="✅ He procesado tu consulta. ¿Necesitas ayuda con algo más?")
    
    def bind_tools(self, tools):
        return self