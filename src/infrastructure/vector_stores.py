from typing import List, Dict, Any
import chromadb
from src.domain.interfaces import VectorStore

# requisitos 3.2 / 3.3 / 3.6 (Busca Vetorial): Implementação concreta de Vector Store usando ChromaDB.

class ChromaDBVectorStore(VectorStore):
    """
    requisitos 3.5 (Análise Crítica da Busca):
    O ChromaDB utiliza similaridade de cosseno para calcular a distância entre os vetores.
    Justificativa: A busca semântica resolve o problema de polissemia e sinônimos (ex: "AWS EC2" 
    sendo compreendido como "Servidor Virtual"), algo que expressões regulares ou SQL não fariam.
    """
    def __init__(self, collection_name: str = "aws_knowledge_base"):
        # requisitos 5.4: Persistência física do banco vetorial para evitar reindexação a cada execução.
        self.client = chromadb.PersistentClient(path="./chroma_db")
        self.collection = self.client.get_or_create_collection(name=collection_name)
        self.doc_id_counter = 0

    def add_documents(self, documents: List[str], metadatas: List[Dict[str, Any]]):
        # requisitos 5.4 (Indexação): Ingestão dos chunks no banco.
        ids = [str(i) for i in range(self.doc_id_counter, self.doc_id_counter + len(documents))]
        self.doc_id_counter += len(documents)
        self.collection.add(documents=documents, metadatas=metadatas, ids=ids)

    def search(self, query_embedding: List[float], top_k: int = 3) -> List[str]:
        # requisitos 3.3: Execução da busca dos Top-K fragmentos mais relevantes.
        results = self.collection.query(query_embeddings=[query_embedding], n_results=top_k)
        return results['documents'][0] if results['documents'] else []