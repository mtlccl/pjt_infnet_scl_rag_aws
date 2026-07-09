import pandas as pd
import re
from src.domain.interfaces import Embedder, VectorStore, LLMClient, SecurityFilter
from src.domain.models import RAGResponse

# requisitos 5.6 / 5.7 (Mecanismo RAG Ponta a Ponta):
# Orquestra as fases de Recuperação (Retrieval) e Geração (Augmented Generation).

class RAGPipeline:
    def __init__(self, embedder: Embedder, vector_store: VectorStore, llm: LLMClient, guardian: SecurityFilter):
        self.embedder = embedder
        self.vector_store = vector_store
        self.llm = llm
        self.guardian = guardian

    def _smart_chunking(self, text: str, chunk_size: int = 150, overlap: int = 30) -> list:
        """
        requisitos 5.2 / 5.3 (Chunking Estratégico):
        Implementa particionamento com 'overlap' (janela deslizante).
        Justificativa: O overlap de 30 palavras impede a perda de contexto semântico caso 
        um conceito técnico seja quebrado exatamente na fronteira entre dois chunks.
        """
        words = re.findall(r'\S+', text)
        return [" ".join(words[i:i+chunk_size]) for i in range(0, len(words), chunk_size - overlap)]

    def load_and_index_dataframe(self, df: pd.DataFrame, text_column: str):
        # requisitos 5.4: Aplicação da estratégia de processamento e indexação.
        raw_texts = df[text_column].astype(str).dropna().tolist()
        chunks = [c for t in raw_texts for c in self._smart_chunking(t)]
        self.vector_store.add_documents(chunks, [{"source": "docs"} for _ in chunks])

    def query(self, user_question: str) -> RAGResponse:
        # requisitos 5.5: Validação de segurança pré-inferência.
        if not self.guardian.is_safe(user_question):
            return RAGResponse(raciocinio="Segurança", resposta="Bloqueado por violação de segurança.", confianca="BAIXA")

        # requisitos 5.6 / 3.3: Embedding da query e Recuperação vetorial do contexto.
        context = "\n".join(self.vector_store.search(self.embedder.embed_text(user_question), 3))
        
        # requisitos 2.1 (Zero-shot): Instruções diretas de persona e tarefa.
        # requisitos 2.2 (Few-shot): Exemplo de saída no prompt para garantir o comportamento desejado.
        # requisitos 2.3 (CoT): Exigência explícita de formulação de raciocínio.
        # requisitos 5.7 (Mitigação): Regra crítica anti-alucinação ("Se não estiver no contexto...").
        system_prompt = (
            f"Contexto AWS fundamentado: {context}.\n"
            "Instrução: Atue como Engenheiro AWS. Responda baseando-se EXCLUSIVAMENTE no contexto acima.\n"
            "Regra crítica: Se a resposta não estiver no contexto, responda que não possui essa informação.\n"
            "Exemplo de saída esperada (JSON):\n"
            '{"raciocinio": "O manual instrui X, portanto Y.", "resposta": "Faça Y.", "confianca": "ALTA"}\n'
            "Responda SEMPRE neste exato formato JSON contendo os campos 'raciocinio', 'resposta' e 'confianca'."
        )
        
        # requisitos 5.7 / 1.7: A resposta gerada é rica e diretamente fundamentada no documento recuperado.
        return self.llm.generate_response(user_question, system_prompt)