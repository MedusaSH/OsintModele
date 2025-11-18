from typing import List, Dict, Any
from datetime import datetime, timedelta
import numpy as np

from src.models.schema import DocumentOSINT, RapportOSINT
from src.utils.logger import configurer_logger

logger = configurer_logger()


class CalculateurMetriques:
    def __init__(self):
        pass
    
    def calculer_metriques_ner(self, documents: List[DocumentOSINT]) -> Dict[str, Any]:
        if not documents:
            return {}
        
        total_entites = sum(len(doc.entites) for doc in documents)
        types_entites = {}
        confiances_moyennes = []
        
        for doc in documents:
            for entite in doc.entites:
                type_ent = entite.type.value
                types_entites[type_ent] = types_entites.get(type_ent, 0) + 1
                confiances_moyennes.append(entite.confiance)
        
        return {
            "nombre_documents": len(documents),
            "total_entites": total_entites,
            "moyenne_entites_par_document": total_entites / len(documents) if documents else 0,
            "distribution_types": types_entites,
            "confiance_moyenne": np.mean(confiances_moyennes) if confiances_moyennes else 0.0,
            "confiance_ecart_type": np.std(confiances_moyennes) if confiances_moyennes else 0.0
        }
    
    def calculer_metriques_classification(self, documents: List[DocumentOSINT]) -> Dict[str, Any]:
        if not documents:
            return {}
        
        categories = {}
        scores_credibilite = []
        
        for doc in documents:
            if doc.categorie:
                categories[doc.categorie] = categories.get(doc.categorie, 0) + 1
            scores_credibilite.append(doc.score_credibilite)
        
        return {
            "nombre_documents": len(documents),
            "distribution_categories": categories,
            "score_credibilite_moyen": np.mean(scores_credibilite) if scores_credibilite else 0.0,
            "score_credibilite_mediane": np.median(scores_credibilite) if scores_credibilite else 0.0,
            "score_credibilite_min": np.min(scores_credibilite) if scores_credibilite else 0.0,
            "score_credibilite_max": np.max(scores_credibilite) if scores_credibilite else 0.0
        }
    
    def calculer_metriques_retrieval(self, resultats_recherche: List[Dict[str, Any]]) -> Dict[str, Any]:
        if not resultats_recherche:
            return {}
        
        scores_pertinence = [r.get("score", 0.0) for r in resultats_recherche]
        
        return {
            "nombre_resultats": len(resultats_recherche),
            "score_moyen": np.mean(scores_pertinence) if scores_pertinence else 0.0,
            "score_max": np.max(scores_pertinence) if scores_pertinence else 0.0,
            "score_min": np.min(scores_pertinence) if scores_pertinence else 0.0,
            "diversite_sources": len(set(r.get("source", "") for r in resultats_recherche))
        }
    
    def calculer_metriques_synthese(self, rapports: List[RapportOSINT]) -> Dict[str, Any]:
        if not rapports:
            return {}
        
        scores_confiance = [r.score_confiance_global for r in rapports]
        nombres_sources = [r.metriques.get("nombre_sources", 0) for r in rapports]
        durees = [r.metriques.get("duree_generation_secondes", 0) for r in rapports if "duree_generation_secondes" in r.metriques]
        
        return {
            "nombre_rapports": len(rapports),
            "score_confiance_moyen": np.mean(scores_confiance) if scores_confiance else 0.0,
            "sources_moyennes_par_rapport": np.mean(nombres_sources) if nombres_sources else 0.0,
            "duree_generation_moyenne": np.mean(durees) if durees else 0.0,
            "longueur_contenu_moyenne": np.mean([len(r.contenu) for r in rapports]) if rapports else 0.0
        }
    
    def calculer_metriques_pipeline(self, documents_traites: List[DocumentOSINT], durees: Dict[str, float]) -> Dict[str, Any]:
        return {
            "documents_traites": len(documents_traites),
            "taux_succes": 1.0 if documents_traites else 0.0,
            "durees_etapes": durees,
            "duree_totale": sum(durees.values()) if durees else 0.0,
            "debit_documents_par_seconde": len(documents_traites) / sum(durees.values()) if durees and sum(durees.values()) > 0 else 0.0
        }
    
    def calculer_metriques_qualite(self, documents: List[DocumentOSINT]) -> Dict[str, Any]:
        if not documents:
            return {}
        
        longueurs_textes = [len(doc.texte) for doc in documents]
        documents_avec_entites = sum(1 for doc in documents if doc.entites)
        documents_avec_categorie = sum(1 for doc in documents if doc.categorie)
        documents_avec_geo = sum(1 for doc in documents if doc.geo)
        
        return {
            "longueur_texte_moyenne": np.mean(longueurs_textes) if longueurs_textes else 0.0,
            "longueur_texte_mediane": np.median(longueurs_textes) if longueurs_textes else 0.0,
            "taux_documents_avec_entites": documents_avec_entites / len(documents) if documents else 0.0,
            "taux_documents_avec_categorie": documents_avec_categorie / len(documents) if documents else 0.0,
            "taux_documents_avec_geo": documents_avec_geo / len(documents) if documents else 0.0,
            "langues_detectees": list(set(doc.langue for doc in documents if doc.langue))
        }
    
    def generer_rapport_metriques_complet(
        self,
        documents: List[DocumentOSINT],
        rapports: List[RapportOSINT],
        durees_pipeline: Dict[str, float] = None
    ) -> Dict[str, Any]:
        return {
            "date_generation": datetime.utcnow().isoformat(),
            "metriques_ner": self.calculer_metriques_ner(documents),
            "metriques_classification": self.calculer_metriques_classification(documents),
            "metriques_synthese": self.calculer_metriques_synthese(rapports),
            "metriques_qualite": self.calculer_metriques_qualite(documents),
            "metriques_pipeline": self.calculer_metriques_pipeline(documents, durees_pipeline or {})
        }

