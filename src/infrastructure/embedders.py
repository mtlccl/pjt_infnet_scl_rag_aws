from typing import List
from sentence_transformers import SentenceTransformer
from src.domain.interfaces import Embedder

# requisitos 1.1 / 1.2: Uso de bibliotecas fundamentais de NLP (Hugging Face / sentence-transformers).
# requisitos 3.1 / 3.4: Geração de embeddings semânticos densos para o corpus.

class HuggingFaceEmbedder(Embedder):
    """
    requisitos 1.5 / 1.7 (Discussão Teórica Encoder):
    Utilizei o 'all-MiniLM-L6-v2', um modelo de arquitetura Encoder-only.
    Justificativa: Encoders são otimizados para compreensão bidirecional de texto e mapeamento 
    para espaços vetoriais, sendo a escolha ideal para busca semântica, diferentemente de Decoders.
    
    requisitos 4.1 a 4.6 (Inferência Local):
    O modelo roda 100% no hardware local, garantindo custo zero (4.2) e 
    soberania/privacidade total dos dados vetorizados (4.6).
    """
    def __init__(self, model_name: str = 'all-MiniLM-L6-v2'):
        self.model = SentenceTransformer(model_name)

    def embed_text(self, text: str) -> List[float]:
        return self.model.encode(text).tolist()