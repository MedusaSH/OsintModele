import httpx
from typing import Optional
from src.utils.logger import configurer_logger
from src.pipeline.rag.llm_backends.base_llm import BaseLLM

logger = configurer_logger()


class LLMOllama(BaseLLM):
    def __init__(self, modele: str = "llama3.2", base_url: str = "http://localhost:11434"):
        self.modele = modele
        self.base_url = base_url
        self.client = httpx.Client(timeout=120.0)
        self._disponible = self._verifier_disponibilite()
    
    def _verifier_disponibilite(self) -> bool:
        try:
            response = self.client.get(f"{self.base_url}/api/tags")
            if response.status_code == 200:
                logger.info(f"Ollama disponible sur {self.base_url}")
                return True
        except Exception as e:
            logger.warning(f"Ollama non disponible: {e}")
        return False
    
    def est_disponible(self) -> bool:
        return self._disponible
    
    def generer(self, prompt_systeme: str, prompt_utilisateur: str, temperature: float = 0.3, max_tokens: int = 2000) -> Optional[str]:
        if not self._disponible:
            logger.error("Ollama non disponible")
            return None
        
        try:
            prompt_complet = f"{prompt_systeme}\n\n{prompt_utilisateur}"
            
            response = self.client.post(
                f"{self.base_url}/api/generate",
                json={
                    "model": self.modele,
                    "prompt": prompt_complet,
                    "stream": False,
                    "options": {
                        "temperature": temperature,
                        "num_predict": max_tokens
                    }
                }
            )
            
            if response.status_code == 200:
                resultat = response.json()
                return resultat.get("response", "")
            else:
                logger.error(f"Erreur Ollama: {response.status_code} - {response.text}")
                return None
                
        except Exception as e:
            logger.error(f"Erreur lors de la génération avec Ollama: {e}")
            return None

