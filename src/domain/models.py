from pydantic import BaseModel, Field

# requisitos 2.4 / 2.5 / 2.7 (Saídas Controladas e Validação):
# O uso do Pydantic garante a validação programática estrita do esquema JSON retornado pelo LLM.
# Caso o LLM alucine o formato, o Pydantic intercepta o erro, atendendo ao requisito 2.7.

class RAGResponse(BaseModel):
    """
    requisitos 2.3 (Chain-of-thought): A exigência do campo 'raciocinio' força o LLM
    a estruturar seu pensamento antes de gerar a resposta final, reduzindo alucinações.
    """
    raciocinio: str = Field(description="Explicar passo a passo a fundamentação baseada no contexto")
    resposta: str = Field(description="Resposta técnica final")
    confianca: str = Field(description="Nível de confiança: ALTA, MEDIA, BAIXA")

    class Config:
        # requisitos 2.6 (Resiliência): Ignora campos extras (ex: 'pensamentos') 
        # que o LLM local possa tentar injetar, evitando quebra de parsing.
        extra = 'ignore'