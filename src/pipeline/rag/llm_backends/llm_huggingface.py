from typing import Optional
import torch
from transformers import AutoTokenizer, AutoModelForCausalLM, pipeline

from src.utils.logger import configurer_logger
from src.pipeline.rag.llm_backends.base_llm import BaseLLM

logger = configurer_logger()


class LLMHuggingFace(BaseLLM):
    def __init__(self, modele: str = "mistralai/Mistral-7B-Instruct-v0.2"):
        self.modele_nom = modele
        self.tokenizer = None
        self.modele = None
        self.pipe = None
        self.device = "cuda" if torch.cuda.is_available() else "cpu"
        self._charger_modele()
    
    def _charger_modele(self):
        try:
            logger.info(f"Chargement du modèle Hugging Face: {self.modele_nom}")
            self.pipe = pipeline(
                "text-generation",
                model=self.modele_nom,
                device_map="auto" if self.device == "cuda" else None,
                torch_dtype=torch.float16 if self.device == "cuda" else torch.float32,
                model_kwargs={"low_cpu_mem_usage": True}
            )
            logger.info(f"Modèle chargé sur {self.device}")
        except Exception as e:
            logger.error(f"Erreur lors du chargement du modèle: {e}")
            logger.info("Tentative avec un modèle plus léger...")
            try:
                self.modele_nom = "microsoft/DialoGPT-medium"
                self.pipe = pipeline("text-generation", model=self.modele_nom)
            except Exception as e2:
                logger.error(f"Impossible de charger un modèle Hugging Face: {e2}")
                self.pipe = None
    
    def est_disponible(self) -> bool:
        return self.pipe is not None
    
    def generer(self, prompt_systeme: str, prompt_utilisateur: str, temperature: float = 0.3, max_tokens: int = 2000) -> Optional[str]:
        if not self.pipe:
            logger.error("Modèle Hugging Face non disponible")
            return None
        
        try:
            prompt_complet = f"{prompt_systeme}\n\n{prompt_utilisateur}"
            
            resultats = self.pipe(
                prompt_complet,
                max_length=max_tokens,
                temperature=temperature,
                do_sample=True,
                num_return_sequences=1,
                truncation=True,
                pad_token_id=self.pipe.tokenizer.eos_token_id
            )
            
            if resultats and len(resultats) > 0:
                texte_genere = resultats[0]["generated_text"]
                texte_reponse = texte_genere[len(prompt_complet):].strip()
                return texte_reponse
            
            return None
            
        except Exception as e:
            logger.error(f"Erreur lors de la génération avec Hugging Face: {e}")
            return None

