from langchain_text_splitters import RecursiveCharacterTextSplitter
from uploaded_docs import docs

splitter = RecursiveCharacterTextSplitter(chunk_size=1000, chunk_overlap=100)
chunks = splitter.split_documents(docs)

# Descomenta solo si necesitas depurar el splitting:
# for chunk in chunks:
#     print(chunk)
#     print("---------------------")