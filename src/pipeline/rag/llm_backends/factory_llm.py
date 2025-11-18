from typing import Optional
from src.utils.logger import configurer_logger
from src.utils.config import config_globale
from src.pipeline.rag.llm_backends.base_llm import BaseLLM
from src.pipeline.rag.llm_backends.llm_ollama import LLMOllama
from src.pipeline.rag.llm_backends.llm_huggingface import LLMHuggingFace
from src.pipeline.rag.llm_backends.llm_huggingface_api import LLMHuggingFaceAPI
from src.pipeline.rag.llm_backends.llm_openai import LLMOpenAI
from src.pipeline.rag.llm_backends.llm_claude import LLMClaude

logger = configurer_logger()


def creer_llm(backend: Optional[str] = None) -> Optional[BaseLLM]:
    backend = backend or config_globale.obtenir("rag.backend", "ollama")
    modele = config_globale.obtenir("rag.modele_llm", "")
    
    logger.info(f"Création du backend LLM: {backend}")
    
    if backend == "ollama":
        modele_ollama = modele or config_globale.obtenir("rag.modele_ollama", "llama3.2")
        base_url = config_globale.obtenir("rag.ollama_url", "http://localhost:11434")
        llm = LLMOllama(modele=modele_ollama, base_url=base_url)
        if llm.est_disponible():
            return llm
        logger.warning("Ollama non disponible, tentative avec un autre backend...")
    
    if backend == "huggingface" or backend == "hf":
        modele_hf = modele or config_globale.obtenir("rag.modele_huggingface", "mistralai/Mistral-7B-Instruct-v0.2")
        llm = LLMHuggingFace(modele=modele_hf)
        if llm.est_disponible():
            return llm
        logger.warning("Hugging Face local non disponible, tentative avec l'API...")
    
    if backend == "huggingface_api" or backend == "hf_api":
        modele_hf_api = modele or config_globale.obtenir("rag.modele_huggingface_api", "mistralai/Mistral-7B-Instruct-v0.2")
        api_key = config_globale.obtenir("rag.huggingface_api_key", "")
        llm = LLMHuggingFaceAPI(modele=modele_hf_api, api_key=api_key)
        if llm.est_disponible():
            return llm
    
    if backend == "openai":
        modele_openai = modele or config_globale.obtenir("rag.modele_openai", "gpt-4")
        api_key = config_globale.obtenir("rag.api_key", "")
        llm = LLMOpenAI(modele=modele_openai, api_key=api_key)
        if llm.est_disponible():
            return llm
    
    if backend == "claude" or backend == "anthropic":
        modele_claude = modele or config_globale.obtenir("rag.modele_claude", "claude-3-haiku-20240307")
        api_key = config_globale.obtenir("rag.claude_api_key", "")
        llm = LLMClaude(modele=modele_claude, api_key=api_key)
        if llm.est_disponible():
            return llm
    
    logger.error(f"Aucun backend LLM disponible. Backend demandé: {backend}")
    logger.info("Backends disponibles:")
    logger.info("  - ollama: Modèle local gratuit (nécessite Ollama installé)")
    logger.info("  - huggingface: Modèle local gratuit (nécessite GPU recommandé)")
    logger.info("  - huggingface_api: API Hugging Face gratuite (limitations)")
    logger.info("  - claude: API Anthropic Claude (optimisé consommation)")
    logger.info("  - openai: API OpenAI payante")
    
    return None

