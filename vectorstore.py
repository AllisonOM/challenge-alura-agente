# from langchain_community.vectorstores import FAISS
# from splitters import chunks
# from embeddings import modelo_embeddings

# vectorstore = FAISS.from_documents(chunks, modelo_embeddings)

# retriever = vectorstore.as_retriever(
#     search_type="similarity_score_threshold",
#     search_kwargs={"score_threshold": 0.3, "k": 4}
# )


import os
import time
from langchain_community.vectorstores import FAISS
from splitters import chunks
from embeddings import modelo_embeddings


def crear_vectorstore_en_lotes(chunks, embeddings, batch_size=90, espera=60):
    vectorstore = None
    for i in range(0, len(chunks), batch_size):
        lote = chunks[i:i + batch_size]
        if vectorstore is None:
            vectorstore = FAISS.from_documents(lote, embeddings)
        else:
            vectorstore.add_documents(lote)
        print(f"Procesado lote {i} - {i + len(lote)} de {len(chunks)}")
        if i + batch_size < len(chunks):
            time.sleep(espera)
    return vectorstore


vectorstore = crear_vectorstore_en_lotes(chunks, modelo_embeddings)

retriever = vectorstore.as_retriever(
    search_type="similarity_score_threshold",
    search_kwargs={"score_threshold": 0.3, "k": 4}
)