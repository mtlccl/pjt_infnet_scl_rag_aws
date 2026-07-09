import pandas as pd
from pathlib import Path
from pypdf import PdfReader
from src.domain.interfaces import DocumentLoader

# requisitos 5.1 (Carregamento de Dados):
# Implementação de ingestão de documentos brutos (TXT e PDF) para composição da base de conhecimento do RAG.

class LocalTextLoader(DocumentLoader):
    def __init__(self, file_path: str): 
        self.file_path = file_path
        
    def load_data(self) -> pd.DataFrame:
        text = Path(self.file_path).read_text(encoding="utf-8")
        return pd.DataFrame({"document_text": [text], "source": [self.file_path]})

class LocalPDFLoader(DocumentLoader):
    def __init__(self, file_path: str): 
        self.file_path = file_path
        
    def load_data(self) -> pd.DataFrame:
        # requisitos 5.1: Extração iterativa de texto em arquivos PDF.
        reader = PdfReader(self.file_path)
        texts = [p.extract_text() for p in reader.pages if p.extract_text()]
        return pd.DataFrame({"document_text": texts, "source": [self.file_path] * len(texts)})