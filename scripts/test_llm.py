import sys
from pathlib import Path

racine_projet = Path(__file__).parent.parent
sys.path.insert(0, str(racine_projet))

from src.pipeline.rag.llm_backends.factory_llm import creer_llm
from src.utils.logger import configurer_logger

logger = configurer_logger()

logger.info("=== Test du Backend LLM ===")

backend = creer_llm()

if backend and backend.est_disponible():
    logger.info(f"Backend LLM disponible: {type(backend).__name__}")
    
    logger.info("Test de generation...")
    reponse = backend.generer(
        prompt_systeme="Tu es un assistant utile.",
        prompt_utilisateur="Dis-moi bonjour en francais.",
        temperature=0.3,
        max_tokens=50
    )
    
    if reponse:
        logger.info(f"Reponse generee: {reponse[:100]}...")
    else:
        logger.error("Aucune reponse generee")
else:
    logger.error("Aucun backend LLM disponible")

