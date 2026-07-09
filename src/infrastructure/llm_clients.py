from openai import OpenAI
from src.domain.interfaces import LLMClient
from src.domain.models import RAGResponse

# requisitos 1.4 / 1.6 / 1.7: Uso de modelos de linguagem de grande escala (LLM).

class LocalOllamaClient(LLMClient):
    """
    requisitos 1.5 / 1.7 (Discussão Teórica Decoder):
    Utiliza-se o Llama 3.1 (via Ollama), uma arquitetura Decoder-only, otimizada para geração 
    autoregressiva de texto (Question Answering).
    
    requisitos 4.1 a 4.6 (Estratégia Privada Local):
    A execução via Ollama em localhost isola o fluxo de dados corporativos da internet.
    Justificativa (4.6): Elimina vetores de vazamento de dados sensíveis para APIs de terceiros.
    """
    def __init__(self):
        # requisitos 4.3 (Integração): Conexão programática local simulando protocolo OpenAI.
        self.client = OpenAI(base_url='http://localhost:11434/v1', api_key='ollama')

    def generate_response(self, prompt: str, system_prompt: str) -> RAGResponse:
        # requisitos 2.4 / 2.5: Geração de saída estruturada forçada via 'json_object'.
        try:
            response = self.client.chat.completions.create(
                model="llama3.1",
                response_format={ "type": "json_object" },
                messages=[
                    {"role": "system", "content": system_prompt},
                    {"role": "user", "content": prompt}
                ],
                # requisitos 5.5 (Mitigação de Alucinação): Temperatura baixa (0.2) maximiza o determinismo.
                temperature=0.2 
            )
            content = response.choices[0].message.content
            
            # requisitos 2.6 (Tratamento de fallback): Limpeza de formatação Markdown residual gerada pelo LLM local.
            content = content.replace("```json", "").replace("```", "").strip()
            return RAGResponse.model_validate_json(content)
            
        except Exception as e:
            # requisitos 2.6: Tratamento de exceção de parsing para manter a resiliência do pipeline.
            return RAGResponse(
                raciocinio="Erro de parsing ou inferência local.",
                resposta=f"Falha técnica: {str(e)}",
                confianca="BAIXA"
            )