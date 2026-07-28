from pathlib import Path
from langchain_community.document_loaders import PyMuPDFLoader

docs = []
cont = 0

for documento in Path("documents").glob("*.pdf"):
    try:
        loader = PyMuPDFLoader(str(documento))
        # docs.extend(loader.load())
        paginas = loader.load()
        # print(f"Archivo cargado: {documento.name} - {len(paginas)} páginas")
        docs.extend(paginas)
        cont += 1
    except Exception as e:
        print(f"Error cargando archivo: {documento.name}: {e}")
    
# print(f"Total de páginas cargadas: {len(docs)}")
# print(f"Total de archivos PDF cargados: {cont}")