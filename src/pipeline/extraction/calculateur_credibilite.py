from typing import Dict, Any
import tldextract
from urllib.parse import urlparse

from src.utils.logger import configurer_logger
from src.models.schema import DocumentOSINT

logger = configurer_logger()


class CalculateurCredibilite:
    def __init__(self):
        self.domaines_fiables = {
            "lemonde.fr": 0.9,
            "lefigaro.fr": 0.85,
            "liberation.fr": 0.85,
            "france24.com": 0.85,
            "rfi.fr": 0.85,
            "bbc.com": 0.9,
            "reuters.com": 0.9,
            "ap.org": 0.9,
            "gov.fr": 0.95,
            "gouv.fr": 0.95
        }
        
        self.domaines_suspects = {
            "wordpress.com": 0.3,
            "blogspot.com": 0.3,
            "tumblr.com": 0.3
        }
    
    def calculer_score(self, document: DocumentOSINT) -> float:
        score_base = 0.5
        
        score_domaine = self._evaluer_domaine(document.url)
        score_contenu = self._evaluer_contenu(document)
        score_metadonnees = self._evaluer_metadonnees(document)
        
        score_final = (score_base * 0.2 + score_domaine * 0.4 + score_contenu * 0.3 + score_metadonnees * 0.1)
        
        return max(0.0, min(1.0, score_final))
    
    def _evaluer_domaine(self, url: str) -> float:
        try:
            domaine_info = tldextract.extract(url)
            domaine_complet = f"{domaine_info.domain}.{domaine_info.suffix}"
            
            if domaine_complet in self.domaines_fiables:
                return self.domaines_fiables[domaine_complet]
            
            if domaine_complet in self.domaines_suspects:
                return self.domaines_suspects[domaine_complet]
            
            if domaine_info.suffix in [".gov", ".gouv", ".edu", ".org"]:
                return 0.75
            
            if domaine_info.suffix in [".com", ".fr", ".net"]:
                return 0.6
            
            return 0.5
        except:
            return 0.5
    
    def _evaluer_contenu(self, document: DocumentOSINT) -> float:
        score = 0.5
        
        if len(document.texte) > 500:
            score += 0.1
        
        if len(document.texte) > 1000:
            score += 0.1
        
        if document.titre and len(document.titre) > 10:
            score += 0.05
        
        if document.entites and len(document.entites) > 3:
            score += 0.1
        
        if document.langue == "fr":
            score += 0.05
        
        return min(1.0, score)
    
    def _evaluer_metadonnees(self, document: DocumentOSINT) -> float:
        score = 0.5
        
        if document.metadonnees.get("auteur"):
            score += 0.2
        
        if document.metadonnees.get("date_publication"):
            score += 0.1
        
        if document.hash_contenu:
            score += 0.1
        
        return min(1.0, score)

