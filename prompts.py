from langchain_core.prompts import ChatPromptTemplate 
from langchain_classic.chains.combine_documents import create_stuff_documents_chain
from typing import Dict
from lang_chain import llm
from vectorstore import retriever
from test_messages import mensajes_de_prueba


prompt_rag = ChatPromptTemplate.from_messages([
    ("system", """
    Eres el especialista en RR.HH. de la empresa BimBam Buy de E-commerce multiplataforma.
    Responde siempre utilizando los conocimientos del contexto que te fue pasado.
    Si no hay información sobre la pregunta en los datos, responde sólo 'No lo sé'.
    """),
    ("human", "Contexto: {context} \nPregunta del empleado: {input}")
])

document_chain = create_stuff_documents_chain(llm, prompt_rag)



def busqueda_de_respuestas_RAG(pregunta: str) -> Dict:
    documentos_relacionados = retriever.invoke(pregunta)

    if not documentos_relacionados:
        return{
            "respuesta": "No lo sé",
            "citaciones": [],
            "documentos_encontrados": False
        }
    
    answer = document_chain.invoke({
        "input": pregunta,
        "context": documentos_relacionados
    })

    texto_respuesta = answer.content.strip() if hasattr(answer, "content") else str(answer).strip()

    if texto_respuesta.rstrip(".!?") == 'No lo sé':
        return{
            "respuesta": "No lo sé",
            "citaciones": [],
            "documentos_encontrados": False
        }
    
    return{
            "respuesta": texto_respuesta,
            "citaciones": documentos_relacionados,
            "documentos_encontrados": True
        }



# r = busqueda_de_respuestas_RAG("Traté de pagar en la página pero me sale pago rechazado. Ya chequé mi tarjeta y tiene saldo, ¿qué más puedo hacer o por qué pasa esto?")

# print("Respuesta:", r["respuesta"])
# print("Documentos encontrados:", r["documentos_encontrados"])
# print("\nFuentes citadas:")
# for doc in r["citaciones"]:
#     fuente = doc.metadata.get("source", "desconocido")
#     pagina = doc.metadata.get("page", "?")
#     print(f"- {fuente} (página {pagina})")

for pregunta in mensajes_de_prueba:
    respuesta_RAG = busqueda_de_respuestas_RAG(pregunta)
    print(f"PREGUNTA: {pregunta}")
    print(f"RESPUESTA: {respuesta_RAG['respuesta']}")
    print("--------------------")