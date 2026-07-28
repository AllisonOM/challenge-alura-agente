from pinecone import Pinecone
from my_keys import PINECONE_API_KEY

pc = Pinecone(api_key=PINECONE_API_KEY)
pc.delete_index("bimbam-buy-rrhh")
print("Índice borrado. Ahora corre vectorstore.py de nuevo para recrearlo con dimensión 384.")