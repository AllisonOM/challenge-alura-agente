import streamlit as st

st.set_page_config(
    page_title="BimBam Buy - Asistente RR.HH.",
    page_icon="🛒",
    layout="wide"
)

# --- Estilos ---
st.markdown("""
<style>
.badge {
    display: inline-block;
    padding: 4px 12px;
    border-radius: 12px;
    font-size: 0.8rem;
    font-weight: 600;
    margin-right: 6px;
}
.badge-auto { background-color: #16a34a33; color: #4ade80; border: 1px solid #16a34a; }
.badge-info { background-color: #ea580c33; color: #fb923c; border: 1px solid #ea580c; }
.badge-ticket { background-color: #dc262633; color: #f87171; border: 1px solid #dc2626; }
.cita-box {
    background-color: #1e293b;
    border-left: 3px solid #f97316;
    padding: 8px 12px;
    margin: 6px 0;
    border-radius: 4px;
    font-size: 0.85rem;
}
</style>
""", unsafe_allow_html=True)


@st.cache_resource(show_spinner="Cargando el agente (solo la primera vez)...")
def cargar_grafo():
    from agent_LangGraph import grafo
    return grafo


def _mostrar_meta(meta):
    """Muestra los badges de acción/urgencia y las citaciones de una respuesta."""
    accion = meta["accion"]
    urgencia = meta["urgencia"]
    clase = {"AUTO_RESOLVER": "badge-auto", "PEDIR_INFO": "badge-info", "ABRIR_TICKET": "badge-ticket"}.get(accion, "badge-info")

    st.markdown(
        f'<span class="badge {clase}">{accion}</span>'
        f'<span class="badge {clase}">Urgencia: {urgencia}</span>',
        unsafe_allow_html=True
    )

    if meta.get("citaciones"):
        with st.expander(f"📄 {len(meta['citaciones'])} fuente(s) citada(s)"):
            for i, cita in enumerate(meta["citaciones"], 1):
                fuente = cita.metadata.get("file_path", cita.metadata.get("source", "desconocido"))
                extracto = cita.page_content[:200].replace("\n", " ").strip()
                st.markdown(f'<div class="cita-box"><b>{i}. {fuente}</b><br>{extracto}...</div>', unsafe_allow_html=True)


grafo = cargar_grafo()

if "historial" not in st.session_state:
    st.session_state.historial = []
if "pregunta_pendiente" not in st.session_state:
    st.session_state.pregunta_pendiente = None

# --- Barra lateral: banco de preguntas de ejemplo ---
PREGUNTAS_EJEMPLO = [
    "¿Cuántos días tengo para reclamar un producto dañado en el envío?",
    "¿Puedo pedir reembolso si me cobraron dos veces la misma compra?",
    "¿Cuál es la política de devoluciones de BimBam Buy?",
    "Necesito una excepción para acceder a un descuento especial",
    "¿Qué hago si el pago fue rechazado pero tengo saldo?",
]

with st.sidebar:
    st.header("💬 Preguntas de ejemplo")
    st.caption("Haz clic para probarlas")
    for i, ejemplo in enumerate(PREGUNTAS_EJEMPLO):
        if st.button(ejemplo, key=f"ejemplo_{i}", use_container_width=True):
            st.session_state.pregunta_pendiente = ejemplo

    st.divider()
    if st.button("🗑️ Limpiar conversación", use_container_width=True):
        st.session_state.historial = []
        st.rerun()

# --- Cuerpo principal ---
st.title("🛒 BimBam Buy — Asistente de RR.HH.")
st.caption("Pregúntame sobre políticas, garantías, reembolsos y más.")

for mensaje in st.session_state.historial:
    with st.chat_message(mensaje["role"]):
        st.markdown(mensaje["content"])
        if mensaje["role"] == "assistant" and mensaje.get("meta"):
            _mostrar_meta(mensaje["meta"])

pregunta = st.chat_input("Escribe tu pregunta...") or st.session_state.pregunta_pendiente
st.session_state.pregunta_pendiente = None

if pregunta:
    st.session_state.historial.append({"role": "user", "content": pregunta})
    with st.chat_message("user"):
        st.markdown(pregunta)

    with st.chat_message("assistant"):
        with st.spinner("Pensando..."):
            resultado = grafo.invoke({"pregunta": pregunta})

        respuesta = resultado["respuesta"]
        meta = {
            "accion": resultado.get("accion_final", "N/A"),
            "urgencia": resultado.get("triaje", {}).get("urgencia", "N/A"),
            "citaciones": resultado.get("citaciones", []),
        }

        st.markdown(respuesta)
        _mostrar_meta(meta)

    st.session_state.historial.append({"role": "assistant", "content": respuesta, "meta": meta})
    st.rerun()