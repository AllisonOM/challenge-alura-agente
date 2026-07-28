from typing import Literal, List, Dict
from pydantic import BaseModel, Field
from lang_chain import llm
from langchain_core.messages import SystemMessage, HumanMessage

PROMPT_TRIAJE = """
  Eres un especialista en triaje del BimBam Buy E-commerce multiplataforma enfocado en la experiencia de compra digital ágil y segura.
  Dado el mensaje del usuario, devuelve SÓLO un JSON con:\n
  {\n
    "decision": "AUTO_RESOLVER" | "PEDIR_INFO" | "ABRIR_TICKET",\n
    "urgencia": "BAJA" | "MEDIANA" | "ALTA",\n
    "campos_faltantes": ["..."]\n
  }\n
  Reglas:\n
  - **AUTO_RESOLVER**: Preguntas claras sobre las reglas o procedimientos descritos en las políticas (Ej.: "¿Puedo reembolsar el internet para trabajo remoto?").
  - **PEDIR_INFO**: Mensajes imprecisos o sin información para identificar el tema o el contexto (Ej.: "Necesito ayuda con una política", "Tengo una duda").
  - **ABRIR_TICKET**: Solicitudes de excepciones, autorización, aprobación o acceso especial, o cuando el usuario solicita explícitamente abrir un ticket.
  Analiza el mensaje y decide la acción más adecuada.
"""

class TriajeOut(BaseModel):
    decision : Literal["AUTO_RESOLVER", "PEDIR_INFO", "ABRIR_TICKET"]
    urgencia: Literal["BAJA", "MEDIANA", "ALTA"]
    campos_faltantes: List[str] = Field(default_factory=list)


chain_de_triaje = llm.with_structured_output(TriajeOut)

def triaje(mensaje: str) -> Dict:
    salida: TriajeOut = chain_de_triaje.invoke(
        [
            SystemMessage(content=PROMPT_TRIAJE),
            HumanMessage(content=mensaje)
        ]
    )

    return salida.model_dump()