from typing import Optional
import anthropic
from src.utils.logger import configurer_logger
from src.utils.config import config_globale
from src.pipeline.rag.llm_backends.base_llm import BaseLLM

logger = configurer_logger()


class LLMClaude(BaseLLM):
    def __init__(self, modele: str = "claude-3-haiku-20240307", api_key: Optional[str] = None):
        self.modele = modele
        api_key = api_key or config_globale.obtenir("rag.claude_api_key", "")
        
        if not api_key:
            logger.warning("Clé API Claude non configurée")
            self.client = None
            self._disponible = False
        else:
            try:
                self.client = anthropic.Anthropic(api_key=api_key)
                self._disponible = True
                logger.info(f"Client Claude initialisé avec modèle: {self.modele}")
            except Exception as e:
                logger.error(f"Erreur lors de l'initialisation de Claude: {e}")
                self.client = None
                self._disponible = False
    
    def est_disponible(self) -> bool:
        return self._disponible
    
    def generer(self, prompt_systeme: str, prompt_utilisateur: str, temperature: float = 0.3, max_tokens: int = 2000) -> Optional[str]:
        if not self.client:
            logger.error("Client Claude non disponible")
            return None
        
        try:
            max_tokens_optimise = min(max_tokens, 4000)
            
            message = self.client.messages.create(
                model=self.modele,
                max_tokens=max_tokens_optimise,
                temperature=temperature,
                system=prompt_systeme,
                messages=[
                    {"role": "user", "content": prompt_utilisateur}
                ]
            )
            
            if message.content and len(message.content) > 0:
                contenu = message.content[0].text
                logger.info(f"Réponse Claude générée ({len(contenu)} caractères, {message.usage.input_tokens} tokens d'entrée, {message.usage.output_tokens} tokens de sortie)")
                return contenu
            
            return None
            
        except anthropic.RateLimitError as e:
            logger.error(f"Limite de taux Claude atteinte: {e}")
            return None
        except anthropic.APIError as e:
            logger.error(f"Erreur API Claude: {e}")
            return None
        except Exception as e:
            logger.error(f"Erreur lors de la génération avec Claude: {e}")
            return None

