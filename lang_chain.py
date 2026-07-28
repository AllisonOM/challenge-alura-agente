from langchain_google_genai import ChatGoogleGenerativeAI
from my_models import GEMINI_FLASH
from my_keys import GEMINI_API_KEY

llm = ChatGoogleGenerativeAI(
    model=GEMINI_FLASH,
    temperature=0,
    google_api_key=GEMINI_API_KEY
)

if __name__ == "__main__":
    respuesta = llm.invoke("Qué es el RAG en Inteligencia Artificial?")
    print(respuesta.content)