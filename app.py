import os
import sys
import logging
import traceback
from typing import Dict, Any, List, Tuple

import streamlit as st

# Setup logging configuration
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger("BimBamBuyApp")

st.set_page_config(
    page_title="BimBam Buy — Asistente de Políticas",
    page_icon="🛍️",
    layout="wide",
    initial_sidebar_state="expanded"
)

st.markdown("""
<style>
    /* Custom Styling for BimBam Buy Interface */
    .main .block-container {
        padding-top: 2rem;
        padding-bottom: 3rem;
        max-width: 1100px;
    }
    
    .stAppViewContainer {
        background-color: #f8fafc;
    }

    /* Badge styles for actions */
    .badge-container {
        display: flex;
        align-items: center;
        gap: 10px;
        margin-bottom: 12px;
        flex-wrap: wrap;
    }

    .badge {
        display: inline-flex;
        align-items: center;
        gap: 6px;
        padding: 4px 12px;
        border-radius: 9999px;
        font-size: 0.825rem;
        font-weight: 600;
        text-transform: uppercase;
        letter-spacing: 0.025em;
    }

    .badge-auto {
        background-color: #d1fae5;
        color: #065f46;
        border: 1px solid #a7f3d0;
    }

    .badge-info {
        background-color: #fef3c7;
        color: #92400e;
        border: 1px solid #fde68a;
    }

    .badge-ticket {
        background-color: #fee2e2;
        color: #991b1b;
        border: 1px solid #fca5a5;
    }

    .urgency-badge {
        padding: 4px 10px;
        border-radius: 6px;
        font-size: 0.8rem;
        font-weight: 600;
        display: inline-flex;
        align-items: center;
        gap: 4px;
    }

    .urgency-baja {
        background-color: #e0f2fe;
        color: #0369a1;
        border: 1px solid #bae6fd;
    }

    .urgency-media {
        background-color: #fef9c3;
        color: #854d0e;
        border: 1px solid #fef08a;
    }

    .urgency-alta {
        background-color: #ffe4e6;
        color: #9f1239;
        border: 1px solid #fecdd3;
    }

    .source-card {
        background-color: #ffffff;
        border: 1px solid #e2e8f0;
        border-left: 4px solid #3b82f6;
        border-radius: 6px;
        padding: 12px;
        margin-bottom: 10px;
    }

    .source-title {
        font-weight: 600;
        color: #1e293b;
        font-size: 0.9rem;
        margin-bottom: 4px;
    }

    .source-content {
        font-size: 0.85rem;
        color: #475569;
        font-family: monospace;
        background-color: #f1f5f9;
        padding: 8px;
        border-radius: 4px;
        white-space: pre-wrap;
    }

    /* Missing fields callout */
    .missing-fields-box {
        background-color: #fffbeb;
        border: 1px solid #fef3c7;
        border-left: 4px solid #f59e0b;
        padding: 10px 14px;
        border-radius: 6px;
        margin-top: 10px;
        margin-bottom: 10px;
        font-size: 0.875rem;
        color: #b45309;
    }
</style>
""", unsafe_allow_html=True)

@st.cache_resource
def load_agent():
    """
    Attempts to import the LangGraph compiled graph from 'agent_LangGraph.py'.
    If the file or dependencies are missing (e.g. testing standalone UI),
    returns a mock object that mimics the expected structure.
    """
    try:
        from agent_LangGraph import grafo
        logger.info("Successfully imported 'grafo' from 'agent_LangGraph'.")
        return grafo, None
    except ImportError as e:
        logger.warning(f"Could not import agent_LangGraph: {e}. Loading mock agent fallback.")
        
        class MockGrafo:
            def invoke(self, inputs: Dict[str, Any]) -> Dict[str, Any]:
                pregunta = inputs.get("pregunta", "").lower()
                
                # Mock citation objects matching LangChain Document standard
                class MockDoc:
                    def __init__(self, content: str, meta: Dict[str, Any]):
                        self.page_content = content
                        self.metadata = meta

                if "devolucion" in pregunta or "reembolso" in pregunta:
                    return {
                        "triaje": {
                            "decision": "POLITICA_DEVOLUCIONES",
                            "urgencia": "media",
                            "campos_faltantes": []
                        },
                        "respuesta": "La política de devoluciones de BimBam Buy permite cambios e igualaciones hasta 30 días posteriores a la compra con ticket original. El producto debe encontrarse en su empaque cerrado sin sellos rotos.",
                        "citaciones": [
                            MockDoc(
                                content="Sección 4.2 - Devoluciones y Reembolsos. Todo artículo devuelto dentro del período de 30 días califica para reembolso completo en la misma forma de pago.",
                                metadata={"documento": "Manual_Politicas_Internas_2026.pdf", "seccion": "4.2"}
                            )
                        ],
                        "accion_final": "AUTO_RESOLVER"
                    }
                elif "ticket" in pregunta or "urgente" in pregunta:
                    return {
                        "triaje": {
                            "decision": "ESCALAR_SOPORTE",
                            "urgencia": "alta",
                            "campos_faltantes": ["ID_Empleado", "Sistema_Afectado"]
                        },
                        "respuesta": "Hemos identificado que esta consulta requiere la intervención del equipo de soporte Nivel 2. Por favor proporcione su ID de empleado y el sistema afectado para completar la apertura del ticket.",
                        "citaciones": [
                            MockDoc(
                                content="Protocolo de Escalado TI: Casos críticos deben turnarse directamente al área técnica mediante ticket.",
                                metadata={"documento": "Protocolo_TI_v3.pdf", "seccion": "1.8"}
                            )
                        ],
                        "accion_final": "PEDIR_INFO"
                    }
                else:
                    return {
                        "triaje": {
                            "decision": "INFORMACION_GENERAL",
                            "urgencia": "baja",
                            "campos_faltantes": []
                        },
                        "respuesta": "Para consultas generales de compras internas, las solicitudes menores a $500 USD son aprobadas automáticamente por el gerente directo en la plataforma ERP.",
                        "citaciones": [
                            MockDoc(
                                content="Normativa de Compras Directas: Montos de hasta $500 USD no requieren cotización triple.",
                                metadata={"documento": "Guia_Compras_Enero_2026.pdf", "seccion": "2.1"}
                            )
                        ],
                        "accion_final": "AUTO_RESOLVER"
                    }

        return MockGrafo(), "Modo Demostración: backend 'agent_LangGraph.py' no detectado. Utilizando respuestas simuladas."

grafo_agent, load_warning = load_agent()

def extract_citation_data(citation: Any) -> Tuple[str, Dict[str, Any]]:
    """
    Safely extracts page_content and metadata from LangChain Document objects or standard dicts.
    """
    content = ""
    metadata = {}

    # Extract page content
    if hasattr(citation, "page_content"):
        content = citation.page_content
    elif isinstance(citation, dict) and "page_content" in citation:
        content = citation["page_content"]
    elif isinstance(citation, str):
        content = citation

    # Extract metadata
    if hasattr(citation, "metadata"):
        metadata = citation.metadata if isinstance(citation.metadata, dict) else {}
    elif isinstance(citation, dict) and "metadata" in citation:
        metadata = citation["metadata"] if isinstance(citation["metadata"], dict) else {}

    return content, metadata


def render_action_badge(action: str) -> str:
    """Renders HTML badge for the final agent action."""
    action_upper = (action or "AUTO_RESOLVER").upper()
    if action_upper == "AUTO_RESOLVER":
        return '<span class="badge badge-auto">⚡ AUTO RESOLVER</span>'
    elif action_upper == "PEDIR_INFO":
        return '<span class="badge badge-info">ℹ️ PEDIR INFORMACIÓN</span>'
    elif action_upper == "ABRIR_TICKET":
        return '<span class="badge badge-ticket">🎫 ABRIR TICKET</span>'
    else:
        return f'<span class="badge badge-auto">{action_upper}</span>'


def render_urgency_badge(urgency: str) -> str:
    """Renders HTML badge for urgency levels."""
    urg_lower = str(urgency or "media").lower()
    if "alta" in urg_lower or "high" in urg_lower or "critica" in urg_lower:
        return '<span class="urgency-badge urgency-alta">🔴 Urgencia Alta</span>'
    elif "baja" in urg_lower or "low" in urg_lower:
        return '<span class="urgency-badge urgency-baja">🟢 Urgencia Baja</span>'
    else:
        return '<span class="urgency-badge urgency-media">🟡 Urgencia Media</span>'


if "messages" not in st.session_state:
    st.session_state.messages = []

if "pending_prompt" not in st.session_state:
    st.session_state.pending_prompt = None

with st.sidebar:
    st.image("https://placehold.co/300x90/2563eb/ffffff?text=BimBam+Buy", use_container_width=True)
    st.title("🤖 BimBam Buy")
    st.caption("Asistente Virtual de Políticas Internas")
    
    st.divider()

    st.markdown("### 💡 Preguntas de Ejemplo")
    st.write("Haz clic en cualquiera para probar la consulta al agente:")

    sample_questions = [
        "¿Cuál es la política de reembolsos para devoluciones de clientes?",
        "¿Cómo solicito una aprobación para compras superiores a $500 USD?",
        "Tengo un problema crítico con un proveedor y necesito abrir un ticket urgente",
        "¿Cuáles son los pasos si faltan datos en una solicitud de reembolso?"
    ]

    for q in sample_questions:
        if st.button(q, key=f"btn_{q}", use_container_width=True):
            st.session_state.pending_prompt = q

    st.divider()

    if st.button("🗑️ Limpiar Conversación", type="secondary", use_container_width=True):
        st.session_state.messages = []
        st.rerun()

    st.markdown("---")
    st.markdown("#### ⚙️ Estado del Backend")
    if load_warning:
        st.warning(load_warning, icon="⚠️")
    else:
        st.success("Conectado a `agent_LangGraph.py`", icon="✅")

    st.caption("🔒 *Seguridad: API keys configuradas vía variables de entorno.*")

st.title("🛍️ BimBam Buy — Asistente de Políticas Internas")
st.markdown("""
Bienvenido al centro de soporte interno. Puedes consultar dudas sobre políticas de compras, 
devoluciones, normativas operativas o escalado de tickets.
""")

if not st.session_state.messages:
    st.info("👋 ¡Hola! ¿En qué puedo ayudarte hoy? Escribe tu consulta abajo o selecciona una de la barra lateral.")

for msg in st.session_state.messages:
    with st.chat_message(msg["role"]):
        if msg["role"] == "user":
            st.write(msg["content"])
        else:
            # Metadata & Badges bar
            metadata = msg.get("metadata", {})
            action = metadata.get("accion_final", "AUTO_RESOLVER")
            urgency = metadata.get("urgencia", "media")
            missing_fields = metadata.get("campos_faltantes", [])
            citations = metadata.get("citaciones", [])

            # Render Badges
            st.markdown(
                f'<div class="badge-container">'
                f'{render_action_badge(action)}'
                f'{render_urgency_badge(urgency)}'
                f'</div>',
                unsafe_allow_html=True
            )

            # Answer Text
            st.markdown(msg["content"])

            # Missing fields warning if applicable
            if missing_fields:
                fields_str = ", ".join([f"`{f}`" for f in missing_fields])
                st.markdown(
                    f'<div class="missing-fields-box">'
                    f'⚠️ <b>Información requerida adicional:</b> Se necesitan los siguientes datos para completar la solicitud: {fields_str}'
                    f'</div>',
                    unsafe_allow_html=True
                )

            # Collapsible Citations Panel
            if citations:
                with st.expander(f"📚 Fuentes y Documentos Citados ({len(citations)})", expanded=False):
                    for idx, cit in enumerate(citations, 1):
                        content, meta = extract_citation_data(cit)
                        doc_name = meta.get("documento") or meta.get("source") or meta.get("title") or f"Documento {idx}"
                        section = meta.get("seccion") or meta.get("page") or ""
                        section_str = f" - Sección/Página: {section}" if section else ""

                        st.markdown(f"**📄 Documento:** `{doc_name}`{section_str}")
                        if content:
                            st.code(content, language="markdown")
                        st.divider()

prompt = st.chat_input("Escribe tu consulta sobre políticas internas...")

# Handle trigger from sidebar sample button
if st.session_state.pending_prompt:
    prompt = st.session_state.pending_prompt
    st.session_state.pending_prompt = None

if prompt:
    # Append user message
    st.session_state.messages.append({"role": "user", "content": prompt})
    
    # Render user prompt immediately
    with st.chat_message("user"):
        st.write(prompt)

    # Process response with assistant message container
    with st.chat_message("assistant"):
        with st.spinner("🔍 Consultando políticas internas y evaluando triaje con LangGraph..."):
            try:
                # Invoke backend LangGraph agent
                response_dict = grafo_agent.invoke({"pregunta": prompt})

                # Safely parse agent outputs
                triaje = response_dict.get("triaje", {})
                if not isinstance(triaje, dict):
                    triaje = {}

                respuesta_text = response_dict.get("respuesta", "No se obtuvo respuesta del agente.")
                citaciones = response_dict.get("citaciones", [])
                accion_final = response_dict.get("accion_final", "AUTO_RESOLVER")
                urgencia = triaje.get("urgencia", "media")
                campos_faltantes = triaje.get("campos_faltantes", [])

                # Render response UI elements
                st.markdown(
                    f'<div class="badge-container">'
                    f'{render_action_badge(accion_final)}'
                    f'{render_urgency_badge(urgency)}'
                    f'</div>',
                    unsafe_allow_html=True
                )

                st.markdown(respuesta_text)

                if campos_faltantes:
                    fields_str = ", ".join([f"`{f}`" for f in campos_faltantes])
                    st.markdown(
                        f'<div class="missing-fields-box">'
                        f'⚠️ <b>Información requerida adicional:</b> Se necesitan los siguientes datos para completar la solicitud: {fields_str}'
                        f'</div>',
                        unsafe_allow_html=True
                    )

                if citaciones:
                    with st.expander(f"📚 Fuentes y Documentos Citados ({len(citaciones)})", expanded=False):
                        for idx, cit in enumerate(citaciones, 1):
                            content, meta = extract_citation_data(cit)
                            doc_name = meta.get("documento") or meta.get("source") or meta.get("title") or f"Documento {idx}"
                            section = meta.get("seccion") or meta.get("page") or ""
                            section_str = f" - Sección/Página: {section}" if section else ""

                            st.markdown(f"**📄 Documento:** `{doc_name}`{section_str}")
                            if content:
                                st.code(content, language="markdown")
                            st.divider()

                # Save assistant output to history
                st.session_state.messages.append({
                    "role": "assistant",
                    "content": respuesta_text,
                    "metadata": {
                        "accion_final": accion_final,
                        "urgencia": urgencia,
                        "campos_faltantes": campos_faltantes,
                        "citaciones": citaciones,
                        "triaje": triaje
                    }
                })

            except Exception as err:
                error_details = traceback.format_exc()
                logger.error(f"Error invoking LangGraph agent: {err}\n{error_details}")

                # User-friendly error message without breaking page
                st.error("❌ Ocurrió un error al procesar tu solicitud. Por favor intenta de nuevo o contacta al administrador.", icon="🚨")
                with st.expander("🛠️ Detalles técnicos del error"):
                    st.code(str(err), language="python")

"""
================================================================================
INSTALACIÓN Y DESPLIEGUE (DOCKER / LOCAL)
================================================================================

1. Ejecución Local Directa:
--------------------------------------------------------------------------------
   $ pip install streamlit
   $ streamlit run app.py

2. Archivo Dockerfile de referencia:
--------------------------------------------------------------------------------
   ```dockerfile
   FROM python:3.11-slim

   WORKDIR /app

   COPY requirements.txt .
   RUN pip install --no-cache-dir -r requirements.txt

   COPY . .

   EXPOSE 8501

   ENV STREAMLIT_SERVER_PORT=8501
   ENV STREAMLIT_SERVER_ADDRESS=0.0.0.0

   CMD ["streamlit", "run", "app.py", "--server.port=8501", "--server.address=0.0.0.0"]
   ```

3. Construcción y Ejecución en Docker:
--------------------------------------------------------------------------------
   $ docker build -t bimbambuy-chat .
   $ docker run -p 8501:8501 --env-file .env bimbambuy-chat

================================================================================
"""