from typing import Optional
from openai import OpenAI
from src.utils.logger import configurer_logger
from src.utils.config import config_globale
from src.pipeline.rag.llm_backends.base_llm import BaseLLM

logger = configurer_logger()


class LLMOpenAI(BaseLLM):
    def __init__(self, modele: str = "gpt-4", api_key: Optional[str] = None):
        self.modele = modele
        api_key = api_key or config_globale.obtenir("rag.api_key", "")
        if api_key:
            self.client = OpenAI(api_key=api_key)
            self._disponible = True
        else:
            self.client = None
            self._disponible = False
            logger.warning("Clé API OpenAI non configurée")
    
    def est_disponible(self) -> bool:
        return self._disponible
    
    def generer(self, prompt_systeme: str, prompt_utilisateur: str, temperature: float = 0.3, max_tokens: int = 2000) -> Optional[str]:
        if not self.client:
            logger.error("Client OpenAI non disponible")
            return None
        
        try:
            response = self.client.chat.completions.create(
                model=self.modele,
                messages=[
                    {"role": "system", "content": prompt_systeme},
                    {"role": "user", "content": prompt_utilisateur}
                ],
                temperature=temperature,
                max_tokens=max_tokens
            )
            
            return response.choices[0].message.content
            
        except Exception as e:
            logger.error(f"Erreur lors de la génération avec OpenAI: {e}")
            return None

