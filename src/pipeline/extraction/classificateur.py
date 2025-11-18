from typing import List, Optional
from transformers import pipeline, AutoTokenizer, AutoModelForSequenceClassification
import torch

from src.utils.logger import configurer_logger
from src.utils.config import config_globale
from src.models.schema import DocumentOSINT

logger = configurer_logger()


class Classificateur:
    def __init__(self):
        self.categories = config_globale.obtenir(
            "extraction.classification.categories",
            ["cybersecurite", "politique", "economie", "technologie", "societe"]
        )
        self.modele_charge = False
        self.classificateur = None
        self.tokenizer = None
        self.modele = None
    
    def _charger_modele(self):
        if self.modele_charge:
            return
        
        modele_nom = config_globale.obtenir("extraction.classification.modele", "camembert-base")
        
        try:
            self.classificateur = pipeline(
                "text-classification",
                model=modele_nom,
                device=0 if torch.cuda.is_available() else -1
            )
            self.modele_charge = True
            logger.info(f"Modèle de classification {modele_nom} chargé")
        except Exception as e:
            logger.warning(f"Impossible de charger le modèle {modele_nom}: {e}")
            logger.info("Utilisation de la classification par mots-clés")
            self.modele_charge = False
    
    def classifier_document(self, document: DocumentOSINT) -> DocumentOSINT:
        self._charger_modele()
        
        texte = f"{document.titre or ''} {document.texte}"
        
        if self.classificateur:
            try:
                resultat = self.classificateur(texte[:512], top_k=1)
                if resultat and len(resultat) > 0:
                    document.categorie = resultat[0]['label']
                    score_confiance = resultat[0].get('score', 0.5)
                    if score_confiance > document.score_credibilite:
                        document.score_credibilite = score_confiance
            except Exception as e:
                logger.error(f"Erreur lors de la classification: {e}")
                document.categorie = self._classification_par_mots_cles(texte)
        else:
            document.categorie = self._classification_par_mots_cles(texte)
        
        return document
    
    def _classification_par_mots_cles(self, texte: str) -> str:
        texte_lower = texte.lower()
        
        mots_cles = {
            "cybersecurite": ["cybersécurité", "hack", "malware", "ransomware", "phishing", "vulnérabilité", "sécurité informatique"],
            "politique": ["élection", "gouvernement", "ministre", "parlement", "politique", "parti"],
            "economie": ["économie", "bourse", "entreprise", "finance", "marché", "croissance", "inflation"],
            "technologie": ["technologie", "ia", "intelligence artificielle", "innovation", "startup", "digital"],
            "societe": ["société", "social", "culture", "éducation", "santé", "environnement"]
        }
        
        scores = {}
        for categorie, mots in mots_cles.items():
            score = sum(1 for mot in mots if mot in texte_lower)
            scores[categorie] = score
        
        if scores:
            categorie_max = max(scores, key=scores.get)
            if scores[categorie_max] > 0:
                return categorie_max
        
        return "autre"

