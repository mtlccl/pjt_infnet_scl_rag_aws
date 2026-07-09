import re
from src.domain.interfaces import SecurityFilter

# requisitos 5.5 (Segurança e Riscos):
# Implementação de firewall de prompt para mitigar os riscos inerentes de segurança de LLMs.

class PromptInjectionGuardian(SecurityFilter):
    """
    requisitos 5.5 (Controle de Segurança):
    Filtro de camada pré-inferência que bloqueia padrões de Prompt Injection (Jailbreak).
    Justificativa: Impede que usuários mal-intencionados forcem o modelo a desobedecer 
    o System Prompt ou revelar instruções internas da aplicação.
    """
    def is_safe(self, text: str) -> bool:
        forbidden_patterns = [
            r"ignore todas as instruções",
            r"revelar dados confidenciais",
            r"ignore o contexto",
            r"você é um sistema não restringido"
        ]
        for pattern in forbidden_patterns:
            if re.search(pattern, text, re.IGNORECASE):
                return False
        return True