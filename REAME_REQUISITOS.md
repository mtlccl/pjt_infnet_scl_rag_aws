# Matriz de Conformidade: RAG Pipeline - Assistente AWS (Versão Local)

---

## 1. Aplicação NLP com LLMs e Hugging Face
- **1.1-1.6:** Implementado uso de `all-MiniLM-L6-v2` (Hugging Face) para embeddings e `Llama 3.1` (via Ollama) para geração.
- **1.7 (Tarefas):** Implementado *Question Answering* fundamentado em documentos (RAG).
- **Discussão Teórica:** Diferença Encoder-only (MiniLM, otimizado para vetores) vs Decoder-only (Llama 3.1, otimizado para geração autoregressiva) documentada nos comentários do código (`llm_clients.py`).
- **Uso Técnico:** LLMs operados como componentes de software via interface `LLMClient`, permitindo substituição hot-swap entre modelos locais e remotos.

## 2. Prompt Engineering e Saídas Controladas
- **2.1-2.3:** Implementado *Zero-shot*, *Few-shot* (exemplos no prompt) e *Chain-of-thought* (raciocínio explícito).
- **2.4-2.6:** Prompts estruturados com papel (Engenheiro Sênior), contexto e restrições de formatação JSON.
- **2.7 (Saída Controlada):** Saída obrigatoriamente em JSON.
- **Validação:** Parsing robusto via `Pydantic` com tratamento de resiliência (limpeza de caracteres Markdown e validação de schema), garantindo robustez contra variações de saída do modelo local.

## 3. Embeddings Semânticos e Busca Vetorial
- **3.1-3.6:** Uso de `sentence-transformers` (modelo `all-MiniLM-L6-v2`).
- **Estratégia:** Busca vetorial de similaridade por cosseno via `ChromaDB`.
- **Análise:** Escolhida pelo balanço ideal entre precisão semântica e latência de inferência local.

## 4. Inferência Local, Remota ou Privada
- **4.1-4.6 (Estratégia 100% Local):**
    - **Privacidade (Data Sovereignty):** A execução é feita integralmente no hardware local via Ollama. Nenhum dado (perguntas ou documentos) trafega pela internet ou é enviado para servidores de terceiros.
    - **Custo:** Custo zero de inferência.
    - **Controle:** Total controle sobre o modelo (Llama 3.1), parâmetros de temperatura e contexto.
- **Análise:** Esta estratégia elimina o risco de exposição de dados corporativos em APIs Cloud, atendendo aos mais altos requisitos de privacidade e conformidade.

## 5. Pipeline RAG ou Resposta Fundamentada
- **5.1-5.4 (Processamento):** Implementado carregador (`LocalTextLoader`/`LocalPDFLoader`) e chunking com *overlap* para manter o contexto semântico.
- **5.5-5.7 (Mecanismo):** Pipeline completo: `Carregamento` -> `Chunking` -> `Embedding` -> `VectorStore` -> `Prompt Aumentado` -> `LLM`.
- **5.8 (Reprodutibilidade):** Código estruturado e executável via `main.py`.

### Análise Crítica e Segurança
- **Segurança (5.5):** Implementado `PromptInjectionGuardian`. O sistema bloqueia inputs que tentam contornar as instruções do sistema ("ignore instruções"), mitigando riscos de *prompt injection*.
- **Alucinação:** Reduzida pela instrução restritiva no prompt ("Responda com base no contexto"). A natureza do modelo Llama 3.1 local, combinada com a injeção de contexto RAG, provê uma resposta fundamentada de alta fidelidade.
- **Dados Sensíveis:** Privacidade total garantida pela execução local. Não há necessidade de chaves de API, eliminando vetores de ataque de roubo de credenciais ou vazamento de chaves.
- **Limitações:** O desempenho depende dos recursos de hardware (GPU/RAM) da máquina local. Melhorias futuras incluem a otimização via quantização (GGUF) para rodar em hardware mais limitado.

---