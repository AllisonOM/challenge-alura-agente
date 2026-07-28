from langchain_google_genai import GoogleGenerativeAIEmbeddings
from my_models import GEMINI_EMBEDDINGS
from my_keys import GEMINI_API_KEY

modelo_embeddings = GoogleGenerativeAIEmbeddings(
    model=GEMINI_EMBEDDINGS,
    google_api_key=GEMINI_API_KEY
)