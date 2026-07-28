# 🛒 BimBam Buy — Asistente de Atención y RR.HH. con IA (LangGraph + RAG)

![Python](https://img.shields.io/badge/Python-3.10%2B-blue?logo=python)
![LangGraph](https://img.shields.io/badge/Orquestación-LangGraph-orange)
![LangChain](https://img.shields.io/badge/Framework-LangChain-green)
![Streamlit](https://img.shields.io/badge/UI-Streamlit-red?logo=streamlit)
![Pinecone](https://img.shields.io/badge/VectorDB-Pinecone-blue)
![OCI](https://img.shields.io/badge/Deploy-OCI%20Compute-red?logo=oracle)

Un agente conversacional inteligente basado en **Grafos de Estado (LangGraph)** y **RAG (Retrieval-Augmented Generation)** diseñado para automatizar y gestionar el triaje de consultas sobre políticas internas, reembolsos, garantías y soporte en la plataforma e-commerce **BimBam Buy**.

---

## 🛠️ Tecnologías Utilizadas

* **Lenguaje Principal**: **Python** (escribir el código base de la aplicación).
* **Orquestación del Agente**: **LangChain / LangGraph** (montar el agente y definir el flujo de trabajo mediante estados y condicionales).
* **Procesamiento de Documentos / Datos**: **PyPDF / Pandas** (lectura, estructuración y fragmentación de archivos de políticas y manuales) y **HuggingFace Embeddings** (`sentence-transformers/paraphrase-multilingual-MiniLM-L12-v2`).
* **Modelos de Lenguaje (LLM)**: **Gemma**, **ChatGPT**, **Cohere** o **Google Gemini** (`gemini-2.5-flash` / `gemini-1.5-flash`) para el procesamiento del lenguaje y toma de decisiones.
* **Vector Database**: **Pinecone** para almacenamiento y búsqueda semántica de alta precisión.
* **Interfaz de Usuario (Frontend)**: **Streamlit**.
* **Deploy (Implementación)**: **OCI Compute (Oracle Cloud Infrastructure)** ejecutando una instancia en la nube.

---

## 🏗️ Arquitectura de la Solución

El flujo del agente no es una cadena lineal simple; se basa en un **Grafo de Estados Dirigido (StateGraph)** que realiza un triaje inteligente de cada mensaje entrante para decidir la acción más adecuada:


```
              ┌─────────┐
              │  START  │
              └────┬────┘
                   │
                   ▼
           ┌───────────────┐
           │  nodo_triaje  │
           └───────┬───────┘
                   │
         (Decisión de Triaje)
       ┌───────────┼───────────┐
       │           │           │
       ▼           ▼           ▼



┌──────────────┐ ┌─────────┐ ┌──────────────┐
│auto_resolver │ │pedir_inf│ │ abrir_ticket │
└──────┬───────┘ └────┬────┘ └──────┬───────┘
│              │             │
(Resultado RAG)       │             │
┌────┴────┐         │             │
▼         ▼         │             │
[ OK ]   [ Fallo ]    │             │
│         │         │             │
│    ┌────┴────┐    │             │
│    ▼         ▼    │             │
│ (ticket)  (info)  │             │
│    │         │    │             │
│    └────┬────┘    │             │
│         │         │             │
▼         ▼         ▼             ▼
┌─────────────────────────────────────┐
│                 END                 │
└─────────────────────────────────────┘

```

### Explicación de Nodos y Decisiones:
1. **`nodo_triaje`**: Analiza el mensaje del usuario devolviendo un JSON estructurado con la clasificación (`AUTO_RESOLVER`, `PEDIR_INFO`, `ABRIR_TICKET`), la urgencia (`BAJA`, `MEDIANA`, `ALTA`) y campos faltantes.
2. **`nodo_auto_resolver`**: Realiza una búsqueda RAG en Pinecone. Si halla los documentos pertinentes, responde citando las fuentes exactas.
3. **`nodo_pedir_info`**: Solicita aclaraciones al usuario si la pregunta es muy ambigua o le falta contexto.
4. **`nodo_abrir_ticket`**: Redirige la consulta a la creación de un ticket cuando se solicitan excepciones, autorizaciones especiales o fallos en el auto-resolve.

---

## 💡 Ejemplos de Preguntas y Respuestas Resolubles

| Tipo de Caso | Pregunta de Ejemplo | Acción del Agente |
| :--- | :--- | :--- |
| **Búsqueda RAG (Auto-resolver)** | *"¿Cuántos días tengo para reclamar un producto dañado en el envío?"* | **AUTO_RESOLVER** — Busca en las políticas y responde citando el documento. |
| **Información Ambigua** | *"Tengo una duda con una política."* | **PEDIR_INFO** — Pide al usuario que especifique el tema o contexto. |
| **Escalación a Ticket** | *"Necesito una excepción para acceder a un descuento especial."* | **ABRIR_TICKET** — Asigna nivel de urgencia y genera el ticket correspondiente. |
| **Garantía / Reembolso** | *"¿Puedo pedir reembolso si me cobraron dos veces la misma compra?"* | **AUTO_RESOLVER / ABRIR_TICKET** — Detalla el procedimiento o abre ticket de seguimiento según el caso. |

---

## 🚀 Instrucciones para Ejecutar el Proyecto

### 1. Clona el Repositorio
```bash
git clone [https://github.com/tu-usuario/tu-repositorio.git](https://github.com/tu-usuario/tu-repositorio.git)
cd tu-repositorio

```

### 2. Configura el Entorno Virtual

```bash
python3 -m venv .venv
source .venv/bin/activate   # En Linux/macOS
# .venv\Scripts\activate    # En Windows

```

### 3. Instala las Dependencias

```bash
pip install -r requirements.txt

```

### 4. Variables de Entorno (`.env`)

Crea un archivo `.env` en la raíz del proyecto con las claves necesarias:

```env
GEMINI_API_KEY="tu_api_key"
PINECONE_API_KEY="tu_api_key_pinecone"
COHERE_API_KEY="tu_api_key_cohere"

```

### 5. Ejecución Local

* **Probar el agente en consola**:
```bash
python agent_LangGraph.py

```


* **Lanzar la interfaz web (Streamlit)**:
```bash
streamlit run app.py

```


Abre tu navegador en `http://localhost:8501`.

---

## ☁️ Deploy en OCI Compute (Oracle Cloud Infrastructure)

El proyecto está implementado y desplegado en una instancia virtual de **OCI Compute**.

### Comprobación del Deploy:

* **Enlace de la Aplicación en Vivo**: [http://tu-ip-publica-oci:8501](https://www.google.com/search?q=http://tu-ip-publica-oci:8501)
* **Captura de pantalla de la aplicación corriendo en OCI**:
