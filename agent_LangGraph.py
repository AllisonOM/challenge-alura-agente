from langgraph.graph import START, END, StateGraph
from class_and_funtions_LangGraph import *


def construir_grafo():
    workflow = StateGraph(AgentState)

    workflow.add_node("triaje", nodo_triaje)
    workflow.add_node("auto_resolver", nodo_auto_resolver)
    workflow.add_node("pedir_info", nodo_pedir_info)
    workflow.add_node("abrir_ticket", nodo_abrir_ticket)

    workflow.add_edge(START, "triaje")
    workflow.add_conditional_edges("triaje", arista_decision_triaje, {
        "rag": "auto_resolver",
        "info": "pedir_info",
        "ticket": "abrir_ticket"
    })
    workflow.add_conditional_edges("auto_resolver", arista_decision_rag, {
        "info": "pedir_info",
        "ticket": "abrir_ticket",
        "ok": END
    })
    workflow.add_edge("pedir_info", END)
    workflow.add_edge("abrir_ticket", END)

    return workflow.compile()


grafo = construir_grafo()


if __name__ == "__main__":
    PREGUNTA = "Compré un producto pero la caja llegó aplastada y el equipo no enciende. ¿Tengo que tramitarlo por garantía o como daño por el envío, y cuántos días tengo para avisar?"

    respuesta = grafo.invoke({"pregunta": PREGUNTA})
    print(f"PREGUNTA: {PREGUNTA}")
    print(f"DECISIÓN: {respuesta['triaje']['decision']} | URGENCIA: {respuesta['triaje']['urgencia']} | ACCIÓN FINAL: {respuesta['accion_final']}")
    print(f"RESPUESTA: {respuesta['respuesta']}")
    if respuesta['citaciones']:
        for i, citacion in enumerate(respuesta['citaciones']):
            print(f"   - CITACIÓN {i + 1}:")
            print(f"     Camino del documento: {citacion.metadata['file_path']}")
            print(f"     Contenido: {citacion.page_content.replace(chr(10), '')}")

    graph_bytes = grafo.get_graph().draw_mermaid_png()
    with open("diagrama_grafo.png", "wb") as f:
        f.write(graph_bytes)
    print("Diagrama guardado exitosamente como 'diagrama_grafo.png'")