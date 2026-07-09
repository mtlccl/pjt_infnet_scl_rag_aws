from abc import ABC, abstractmethod
from typing import List, Dict, Any
import pandas as pd
from src.domain.models import RAGResponse

# requisitos 5.8 (Reprodutibilidade e Arquitetura): 
# O uso de interfaces (Abstract Base Classes) garante a Inversão de Dependência (SOLID),
# permitindo que a aplicação seja modular, testável e reprodutível.

class SecurityFilter(ABC):
    # requisitos 5.5 (Controles de Segurança): Define o contrato para mitigação de riscos (Prompt Injection).
    @abstractmethod
    def is_safe(self, text: str) -> bool: pass

class VectorStore(ABC):
    # requisitos 3.3 (Busca Vetorial): Contrato para armazenamento e busca de vetores densos.
    @abstractmethod
    def add_documents(self, documents: List[str], metadatas: List[Dict[str, Any]]): pass
    @abstractmethod
    def search(self, query_embedding: List[float], top_k: int) -> List[str]: pass

class LLMClient(ABC):
    # requisitos 1.3 / 1.4: Contrato para interação com Modelos de Linguagem de Grande Escala.
    @abstractmethod
    def generate_response(self, prompt: str, system_prompt: str) -> RAGResponse: pass

class Embedder(ABC):
    # requisitos 3.1 (Embeddings): Contrato para transformação de texto livre em vetores semânticos.
    @abstractmethod
    def embed_text(self, text: str) -> List[float]: pass

class DocumentLoader(ABC):
    # requisitos 5.1 (Ingestão de Dados): Contrato para extração de texto de fontes não estruturadas.
    @abstractmethod
    def load_data(self) -> pd.DataFrame: pass