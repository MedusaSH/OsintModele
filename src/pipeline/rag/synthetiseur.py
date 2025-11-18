from typing import List, Dict, Any, Optional
from datetime import datetime, timezone
import uuid

from src.utils.logger import configurer_logger
from src.utils.config import config_globale
from src.models.schema import DocumentOSINT, RapportOSINT
from src.pipeline.indexation.indexeur_faiss import IndexeurFAISS
from src.pipeline.embeddings.generateur_embeddings import GenerateurEmbeddings
from src.pipeline.rag.llm_backends.factory_llm import creer_llm
from src.pipeline.rag.llm_backends.base_llm import BaseLLM

logger = configurer_logger()


class SynthetiseurRAG:
    def __init__(self, indexeur: IndexeurFAISS, generateur_embeddings: GenerateurEmbeddings, backend_llm: Optional[str] = None):
        self.indexeur = indexeur
        self.generateur_embeddings = generateur_embeddings
        
        self.llm: Optional[BaseLLM] = creer_llm(backend_llm)
        
        if not self.llm or not self.llm.est_disponible():
            logger.warning("Aucun backend LLM disponible. La génération de rapports sera désactivée.")
        
        self.temperature = config_globale.obtenir("rag.temperature", 0.3)
        self.max_tokens = config_globale.obtenir("rag.max_tokens", 2000)
        self.top_k = config_globale.obtenir("rag.top_k_retrieval", 5)
        self.score_min = config_globale.obtenir("rag.score_min_credibilite", 0.5)
    
    def generer_rapport(self, requete: str, documents: List[DocumentOSINT]) -> Optional[RapportOSINT]:
        if not self.llm or not self.llm.est_disponible():
            logger.error("Backend LLM non disponible")
            return None
        
        documents_pertinents = self._recuperer_documents_pertinents(requete, documents)
        
        if not documents_pertinents:
            logger.warning("Aucun document pertinent trouvé pour la requête")
            return None
        
        contexte = self._construire_contexte(documents_pertinents)
        prompt_utilisateur = self._construire_prompt(requete, contexte)
        prompt_systeme = self._obtenir_prompt_systeme()
        
        max_tokens_optimise = min(self.max_tokens, 2000)
        
        try:
            contenu_rapport = self.llm.generer(
                prompt_systeme=prompt_systeme,
                prompt_utilisateur=prompt_utilisateur,
                temperature=self.temperature,
                max_tokens=max_tokens_optimise
            )
            
            if not contenu_rapport:
                logger.error("Aucune réponse générée par le LLM")
                return None
            
            citations = self._extraire_citations(documents_pertinents)
            sources = [doc.url for doc in documents_pertinents]
            score_confiance = self._calculer_score_confiance(documents_pertinents)
            
            rapport = RapportOSINT(
                rapport_id=str(uuid.uuid4()),
                titre=f"Rapport OSINT: {requete[:50]}",
                contenu=contenu_rapport,
                sources=sources,
                citations=citations,
                score_confiance_global=score_confiance,
                date_generation=datetime.now(timezone.utc),
                requete_origine=requete,
                metriques={
                    "nombre_sources": len(documents_pertinents),
                    "score_min": min([doc.score_credibilite for doc in documents_pertinents]),
                    "score_max": max([doc.score_credibilite for doc in documents_pertinents])
                }
            )
            
            logger.info(f"Rapport généré: {rapport.rapport_id}")
            return rapport
            
        except Exception as e:
            logger.error(f"Erreur lors de la génération du rapport: {e}")
            return None
    
    def _recuperer_documents_pertinents(self, requete: str, documents: List[DocumentOSINT]) -> List[DocumentOSINT]:
        if not self.generateur_embeddings.modele:
            logger.error("Modèle d'embeddings non disponible pour la recherche")
            return []
        
        embedding_requete = self.generateur_embeddings.modele.encode(
            requete,
            convert_to_numpy=True,
            normalize_embeddings=True
        )
        
        resultats_recherche = self.indexeur.rechercher(embedding_requete, k=self.top_k)
        
        ids_pertinents = {doc_id for doc_id, score in resultats_recherche}
        documents_pertinents = [
            doc for doc in documents
            if doc.doc_id in ids_pertinents and doc.score_credibilite >= self.score_min
        ]
        
        return documents_pertinents[:self.top_k]
    
    def _construire_contexte(self, documents: List[DocumentOSINT]) -> str:
        contexte_parts = []
        limite_caracteres_par_doc = 400
        for i, doc in enumerate(documents, 1):
            texte_tronque = doc.texte[:limite_caracteres_par_doc]
            contexte_parts.append(
                f"[Source {i}]\n"
                f"URL: {doc.url}\n"
                f"Titre: {doc.titre or 'Sans titre'}\n"
                f"Date: {doc.timestamp_utc.isoformat()}\n"
                f"Score crédibilité: {doc.score_credibilite:.2f}\n"
                f"Contenu: {texte_tronque}{'...' if len(doc.texte) > limite_caracteres_par_doc else ''}\n"
            )
        return "\n".join(contexte_parts)
    
    def _construire_prompt(self, requete: str, contexte: str) -> str:
        return f"""Requête utilisateur: {requete}

Contexte extrait de sources OSINT:
{contexte}

Instructions:
1. Analysez les informations fournies dans le contexte
2. Synthétisez une réponse complète et factuelle
3. Citez explicitement chaque source utilisée avec son URL
4. Indiquez le niveau de confiance de chaque information
5. Mentionnez les limitations ou incertitudes si présentes
6. Ne générez aucune information non présente dans le contexte fourni"""
    
    def _obtenir_prompt_systeme(self) -> str:
        return """Vous êtes un assistant OSINT expert et éthique. Votre rôle est de synthétiser des informations provenant de sources publiques en respectant strictement les règles suivantes:

1. Traçabilité: Chaque information doit être liée à sa source avec URL et date
2. Fiabilité: Indiquez le score de crédibilité des sources utilisées
3. Objectivité: Présentez les faits sans biais, en distinguant faits et opinions
4. Limites: N'inventez jamais d'informations non présentes dans le contexte
5. Conformité: Respectez le RGPD et les lois sur la vie privée
6. Citations: Formatez les citations comme [Source N] suivi de l'URL

Répondez toujours en français, de manière claire et structurée."""
    
    def _extraire_citations(self, documents: List[DocumentOSINT]) -> List[Dict[str, Any]]:
        citations = []
        for i, doc in enumerate(documents, 1):
            citations.append({
                "numero": i,
                "url": str(doc.url),
                "titre": doc.titre,
                "date": doc.timestamp_utc.isoformat(),
                "score_credibilite": doc.score_credibilite
            })
        return citations
    
    def _calculer_score_confiance(self, documents: List[DocumentOSINT]) -> float:
        if not documents:
            return 0.0
        
        scores = [doc.score_credibilite for doc in documents]
        return sum(scores) / len(scores)

