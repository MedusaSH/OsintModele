import httpx
from typing import Optional
from src.utils.logger import configurer_logger
from src.utils.config import config_globale
from src.pipeline.rag.llm_backends.base_llm import BaseLLM

logger = configurer_logger()


class LLMHuggingFaceAPI(BaseLLM):
    def __init__(self, modele: str = "mistralai/Mistral-7B-Instruct-v0.2", api_key: Optional[str] = None):
        self.modele = modele
        self.api_key = api_key or config_globale.obtenir("rag.huggingface_api_key", "")
        self.base_url = "https://router.huggingface.co/hf-inference/models"
        self.client = httpx.Client(timeout=60.0)
        self._disponible = bool(self.api_key) or True
    
    def est_disponible(self) -> bool:
        return self._disponible
    
    def generer(self, prompt_systeme: str, prompt_utilisateur: str, temperature: float = 0.3, max_tokens: int = 2000) -> Optional[str]:
        try:
            prompt_complet = f"{prompt_systeme}\n\n{prompt_utilisateur}"
            
            headers = {
                "Content-Type": "application/json"
            }
            if self.api_key:
                headers["Authorization"] = f"Bearer {self.api_key}"
            
            url = f"https://router.huggingface.co/hf-inference/models/{self.modele}"
            
            response = self.client.post(
                url,
                headers=headers,
                json={
                    "inputs": prompt_complet,
                    "parameters": {
                        "temperature": temperature,
                        "max_new_tokens": max_tokens,
                        "return_full_text": False
                    }
                }
            )
            
            if response.status_code == 200:
                resultat = response.json()
                if isinstance(resultat, list) and len(resultat) > 0:
                    return resultat[0].get("generated_text", "")
                elif isinstance(resultat, dict):
                    return resultat.get("generated_text", "")
            elif response.status_code == 503:
                logger.warning("Modèle en cours de chargement, réessayez dans quelques secondes")
            else:
                logger.error(f"Erreur Hugging Face API: {response.status_code} - {response.text}")
            
            return None
            
        except Exception as e:
            logger.error(f"Erreur lors de la génération avec Hugging Face API: {e}")
            return None

