from langchain_google_genai import ChatGoogleGenerativeAI
from langchain_core.messages import HumanMessage
from my_models import GEMINI_FLASH
from my_keys import GEMINI_API_KEY
# from my_helper import encode_image

# llm = ChatGoogleGenerativeAI(
#     google_api_key=GEMINI_API_KEY,
#     model=GEMINI_FLASH
# )

# imagen = encode_image

# pregunta = "Describe la imagen: "

# mensaje = HumanMessage(
#     content = [
#         {
#             "type":"text",
#             "text":pregunta
#         },
#         {
#             "type":"image_url",
#             "image_url": f'data:image/jpeg;base64,{imagen}'
#         }
#     ]
# )

# respuesta = llm.invoke([mensaje])

# print(respuesta)

llm = ChatGoogleGenerativeAI(
    model=GEMINI_FLASH,
    temperature=0,
    google_api_key=GEMINI_API_KEY
)

respuesta = llm.invoke("Qué es el RAG en Inteligencia Artificial?")

# respuesta.content

print(respuesta.content)