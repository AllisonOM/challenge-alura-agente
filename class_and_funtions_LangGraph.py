from typing import TypedDict, Optional
from prompts import busqueda_de_respuestas_RAG
from prompt_for_triaje import triaje

class AgentState(TypedDict, total = False):
    pregunta: str
    triaje: dict
    respuesta: Optional[str]
    citaciones: Optional[list]
    rag_exitoso: bool
    accion_final: str


def nodo_triaje(state: AgentState) -> AgentState:
    print("Ejecutando nodo triaje...")
    return{"triaje": triaje(state["pregunta"])}



def nodo_auto_resolver(state: AgentState) -> AgentState:
    print("Ejecutando nodo 'auto_resolver'...")
    respuesta_RAG = busqueda_de_respuestas_RAG(state["pregunta"])

    update: AgentState = {
        "respuesta": respuesta_RAG["respuesta"],
        "citaciones": respuesta_RAG["citaciones"],
        "rag_exitoso": respuesta_RAG["documentos_encontrados"]
    }

    if respuesta_RAG["documentos_encontrados"]:
        update["accion_final"] = "AUTO_RESOLVER"
    
    return update



def nodo_pedir_info(state: AgentState) -> AgentState:
    print("Ejecutando nodo 'pedir_info'...")
    return {
        "respuesta": "Necesito más información sobre tu solicitud.",
        "citaciones": [],
        "accion_final": "PEDIR_INFO"
    }



def nodo_abrir_ticket(state: AgentState) -> AgentState:
    print("Ejecutando nodo 'abrir_ticket'...")

    tri = state['triaje']

    return {
        "respuesta": f"Abrir ticket con urgencia {tri['urgencia']}. Pedido: {state['pregunta']}.",
        "citaciones": [],
        "accion_final": "ABRIR_TICKET"
    }


def arista_decision_triaje(state: AgentState) -> str:
    print("Decidiendo el flujo después del nodo 'triaje'...")
    tri = state["triaje"]

    if tri["decision"] == "AUTO_RESOLVER":
        return "rag"
    elif tri['decision'] == "PEDIR_INFO":
        return "info"
    else:
        return "ticket"
    

def arista_decision_rag(state: AgentState) -> str:
    print("Decidiendo el flujo después del nodo 'auto_resolver'...")

    if state["rag_exitoso"]:
        print("RAG con éxito, finalizando el flujo.")
        return "ok"
    
    KEYWORDS_ABRIR_TICKET = ["aprobación", "aprobar", "excepción", "liberación", "autorización", "autorizar", "abrir ticket", "acceso especial"]

    if any(keyword in state['pregunta'].lower() for keyword in KEYWORDS_ABRIR_TICKET):
        print("RAG ha fallado, pero hay palabras relacionadas con abrir ticket.")
        return "ticket"
    
    print("RAG ha fallado, pediré más información al usuario.")
    return "info"