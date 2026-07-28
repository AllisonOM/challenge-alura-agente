import time
from pinecone import Pinecone, ServerlessSpec
from langchain_pinecone import PineconeVectorStore
from tenacity import retry, stop_after_attempt, wait_exponential
from splitters import chunks
from embeddings import modelo_embeddings
from my_keys import PINECONE_API_KEY

INDEX_NAME = "bimbam-buy-rrhh"
DIMENSION = 384  # dimensión del modelo HuggingFace multilingual MiniLM

pc = Pinecone(api_key=PINECONE_API_KEY)

if INDEX_NAME not in [i.name for i in pc.list_indexes()]:
    print(f"Creando índice '{INDEX_NAME}' en Pinecone...")
    pc.create_index(
        name=INDEX_NAME,
        dimension=DIMENSION,
        metric="cosine",
        spec=ServerlessSpec(cloud="aws", region="us-east-1")
    )
    while not pc.describe_index(INDEX_NAME).status["ready"]:
        time.sleep(1)

index = pc.Index(INDEX_NAME)


@retry(stop=stop_after_attempt(4), wait=wait_exponential(multiplier=2, min=5, max=30))
def _agregar_lote_con_reintentos(vectorstore, lote):
    vectorstore.add_documents(lote)


def poblar_pinecone_en_lotes(chunks, embeddings, batch_size=50):
    stats = index.describe_index_stats()
    if stats["total_vector_count"] > 0:
        print(f"El índice ya tiene {stats['total_vector_count']} vectores. Usando el existente...")
        return PineconeVectorStore(index=index, embedding=embeddings)

    print("Poblando índice de Pinecone (embeddings locales, sin límites de cuota externa)...")
    vectorstore = PineconeVectorStore(index=index, embedding=embeddings)

    for i in range(0, len(chunks), batch_size):
        lote = chunks[i:i + batch_size]
        _agregar_lote_con_reintentos(vectorstore, lote)
        print(f"Procesado lote {i + 1} a {i + len(lote)} de {len(chunks)}")

    print("Índice de Pinecone poblado exitosamente.")
    return vectorstore


vectorstore = poblar_pinecone_en_lotes(chunks, modelo_embeddings)

retriever = vectorstore.as_retriever(
    search_type="similarity_score_threshold",
    search_kwargs={"score_threshold": 0.3, "k": 4}
)