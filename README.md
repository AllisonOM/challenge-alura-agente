# BimBam Buy — Asistente interno de políticas (RAG + LangGraph)

Agente de IA que responde preguntas en lenguaje natural sobre políticas internas de
BimBam Buy (E-commerce), usando RAG sobre documentos PDF y un flujo de decisión con
LangGraph que decide si puede responder solo, si necesita más información, o si debe
abrir un ticket humano.

## Arquitectura

```
Usuario (Streamlit)
        │
        ▼
   nodo "triaje"  ──▶  clasifica la pregunta con Gemini (AUTO_RESOLVER / PEDIR_INFO / ABRIR_TICKET)
        │                └─▶ guarda la sectorización en Postgres
        ▼
 ┌──────────────┬────────────────┬─────────────────┐
 │ auto_resolver │  pedir_info    │  abrir_ticket    │
 │ (RAG: FAISS   │  (respuesta    │  (genera ticket  │
 │  + Gemini)    │   genérica)    │   con urgencia)  │
 └──────┬────────┴────────────────┴─────────────────┘
        │ si el RAG falla, reevalúa según palabras clave
        ▼
    respuesta final + citaciones
```

- **LangGraph**: orquesta el flujo (`agent_LangGraph.py`, `class_and_funtions_LangGraph.py`).
- **LangChain**: prompts, chain de RAG y carga/splitting de documentos.
- **Gemini** (`langchain-google-genai`): LLM para triaje y generación de respuestas, y
  modelo de embeddings para el vectorstore.
- **FAISS**: vectorstore local, persistido en disco (`faiss_index/`) para no
  re-embeber los documentos en cada arranque.
- **Postgres**: guarda cada sectorización (pregunta, decisión, urgencia, campos
  faltantes, fecha) para trazabilidad y analítica posterior.
- **Streamlit** (`app.py`): interfaz web de chat para cualquier persona colaboradora.

## Ejemplos de preguntas que resuelve

| Pregunta | Decisión | Resultado |
|---|---|---|
| "¿Cuántos días tengo para reportar un producto dañado en el envío?" | AUTO_RESOLVER | Responde con la política citando el documento fuente |
| "Tengo una duda sobre una política" | PEDIR_INFO | Pide más contexto al usuario |
| "Necesito una excepción para aprobar un reembolso especial" | ABRIR_TICKET | Genera un ticket con nivel de urgencia |

## Cómo ejecutarlo localmente

1. Cloná el repo e instalá dependencias:
   ```bash
   pip install -r requirements.txt
   ```
2. Copiá `.env.example` como `.env` y completá tus claves (Gemini, Postgres). El
   `.env` real **no se sube al repo** (ver `.gitignore`).
3. Colocá al menos un PDF en la carpeta `documents/`.
4. Corré la interfaz:
   ```bash
   streamlit run app.py
   ```
   La primera ejecución construye el índice FAISS (puede tardar según el tamaño de
   los documentos); las siguientes lo reutilizan desde `faiss_index/`.

## Cómo ejecutarlo con Docker

```bash
docker compose up --build
```

Esto levanta dos contenedores: `db` (Postgres) y `app` (Streamlit + el agente),
disponible en `http://localhost:8501`. La tabla `interacciones` se crea sola en el
primer arranque.

## Deploy en OCI

> Captura o enlace de la aplicación corriendo en OCI: **(pendiente de agregar)**

## Variables de entorno necesarias

Ver `.env.example`. Nunca subir el `.env` real (contiene API keys y credenciales de
base de datos).
