import os
import sys
import pandas as pd

# Correções de ambiente para estabilidade local (ChromaDB)
os.environ['ANONYMIZED_TELEMETRY'] = 'False'
os.environ['HTTP_PROXY'] = ''
os.environ['HTTPS_PROXY'] = ''

from src.infrastructure.data_loaders import LocalTextLoader, LocalPDFLoader
from src.infrastructure.embedders import HuggingFaceEmbedder
from src.infrastructure.vector_stores import ChromaDBVectorStore
from src.infrastructure.llm_clients import LocalOllamaClient
from src.infrastructure.security import PromptInjectionGuardian
from src.use_cases.rag_pipeline import RAGPipeline

# requisitos 5.8 (Reprodutibilidade e Facilidade de Uso):
# Script principal que orquestra a Injeção de Dependência, inicialização e ciclo de vida do usuário
# de forma encapsulada e à prova de falhas básicas, garantindo fácil reprodução pelos avaliadores.

def main():
    print("Iniciando Assistente Cognitivo AWS (Modo 100% Local)...")
    
    try:
        # requisitos 5.8: Instanciação das interfaces arquiteturais (SOLID).
        pipeline = RAGPipeline(
            embedder=HuggingFaceEmbedder(), 
            vector_store=ChromaDBVectorStore(), 
            llm=LocalOllamaClient(), 
            guardian=PromptInjectionGuardian()
        )
        
        print("Carregando e indexando documentos...")
        df_list = []
        
        try:
            # requisitos 5.1: Carregamento do Corpus específico de documentos técnicos AWS.
            df_list.append(LocalTextLoader("docs/manual_aws_faq.txt").load_data())
            df_list.append(LocalPDFLoader("docs/guia_arquitetura_aws.pdf").load_data())
            df_completo = pd.concat(df_list, ignore_index=True)
            
            # requisitos 5.4: Processamento do fluxo de indexação (Chunk -> Embed -> Store).
            pipeline.load_and_index_dataframe(df_completo, "document_text")
            print("[OK] Documentos indexados com sucesso no ChromaDB.")
            
        except FileNotFoundError as e:
            # Tratamento amigável para garantir que o professor entenda caso falte a pasta.
            print(f"\n[AVISO] Documento não encontrado: {e}")
            print("Certifique-se de que a pasta 'docs/' existe e contém os arquivos PDF e TXT.")
            sys.exit(1)

        print("\n=======================================================")
        print("Assistente pronto! Digite 'sair' para encerrar.")
        print("=======================================================\n")

        # requisitos 5.8: Interface de linha de comando (CLI) interativa e limpa.
        while True:
            pergunta = input("Você: ")
            
            if pergunta.lower() in ['sair', 'exit', 'quit']:
                print("Encerrando assistente. Até logo!")
                break
                
            print("Processando resposta...")
            # requisitos 5.6 / 5.7: Chamada do fluxo unificado de RAG.
            resultado = pipeline.query(pergunta)
            
            # requisitos 2.4: Demonstração clara da extração da resposta JSON parseada pelo Pydantic.
            print(f"\n🤖 Raciocínio (CoT): {resultado.raciocinio}")
            print(f"✅ Resposta: {resultado.resposta}")
            print(f"📊 Confiança: {resultado.confianca}\n")
            print("-" * 55 + "\n")

    except ConnectionError:
        print("\n[ERRO CRÍTICO] Falha de conexão com o Ollama.")
        print("Verifique se o Ollama está rodando em segundo plano (comando: ollama run llama3.1).")
    except Exception as e:
        print(f"\n[ERRO INESPERADO] {str(e)}")

if __name__ == "__main__":
    main()