from typing import List, Dict, Any
from datetime import datetime
from src.models.schema import DocumentOSINT, RapportOSINT

class ChecklistConformite:
    def __init__(self):
        self.regles_rgpd = [
            "collecte_sources_publiques",
            "pas_de_pii_sans_consentement",
            "traçabilite_obligatoire",
            "droit_opposition",
            "retention_limitee"
        ]
        
        self.regles_ethique = [
            "respect_tos",
            "delai_entre_requetes",
            "user_agent_identifie",
            "respect_robots_txt",
            "pas_de_scraping_agressif"
        ]
        
        self.regles_qualite = [
            "source_url_presente",
            "horodatage_utc",
            "hash_contenu",
            "score_credibilite",
            "citations_sources"
        ]
    
    def verifier_document(self, document: DocumentOSINT) -> Dict[str, Any]:
        resultats = {
            "conforme": True,
            "violations": [],
            "avertissements": [],
            "score_conformite": 0.0
        }
        
        violations = []
        avertissements = []
        points = 0
        points_max = 0
        
        points_max += 1
        if not document.url:
            violations.append("URL source manquante")
        else:
            points += 1
        
        points_max += 1
        if not document.timestamp_utc:
            violations.append("Horodatage UTC manquant")
        else:
            points += 1
        
        points_max += 1
        if not document.hash_contenu:
            avertissements.append("Hash de contenu manquant (recommandé pour déduplication)")
        else:
            points += 1
        
        points_max += 1
        if document.score_credibilite < 0.3:
            avertissements.append("Score de crédibilité très faible")
        points += 1
        
        points_max += 1
        if not document.source:
            violations.append("Nom de source manquant")
        else:
            points += 1
        
        points_max += 1
        if not document.texte or len(document.texte) < 50:
            violations.append("Contenu texte insuffisant")
        else:
            points += 1
        
        points_max += 1
        if "pii" in document.metadonnees.get("flags", []):
            violations.append("PII détectée sans consentement explicite")
        else:
            points += 1
        
        resultats["violations"] = violations
        resultats["avertissements"] = avertissements
        resultats["score_conformite"] = points / points_max if points_max > 0 else 0.0
        resultats["conforme"] = len(violations) == 0
        
        return resultats
    
    def verifier_rapport(self, rapport: RapportOSINT) -> Dict[str, Any]:
        resultats = {
            "conforme": True,
            "violations": [],
            "avertissements": [],
            "score_conformite": 0.0
        }
        
        violations = []
        avertissements = []
        points = 0
        points_max = 0
        
        points_max += 1
        if not rapport.sources or len(rapport.sources) == 0:
            violations.append("Aucune source citée dans le rapport")
        else:
            points += 1
        
        points_max += 1
        if not rapport.citations or len(rapport.citations) == 0:
            violations.append("Aucune citation détaillée")
        else:
            points += 1
        
        points_max += 1
        if rapport.score_confiance_global < 0.5:
            avertissements.append("Score de confiance global faible")
        points += 1
        
        points_max += 1
        if not rapport.requete_origine:
            avertissements.append("Requête d'origine non enregistrée")
        else:
            points += 1
        
        points_max += 1
        if "limitations" not in rapport.contenu.lower() and "incertitude" not in rapport.contenu.lower():
            avertissements.append("Aucune mention des limitations ou incertitudes")
        else:
            points += 1
        
        for citation in rapport.citations:
            if not citation.get("url"):
                violations.append(f"Citation sans URL: {citation.get('numero')}")
                break
        
        resultats["violations"] = violations
        resultats["avertissements"] = avertissements
        resultats["score_conformite"] = points / points_max if points_max > 0 else 0.0
        resultats["conforme"] = len(violations) == 0
        
        return resultats
    
    def generer_rapport_conformite(self, documents: List[DocumentOSINT], rapports: List[RapportOSINT]) -> Dict[str, Any]:
        verifications_docs = [self.verifier_document(doc) for doc in documents]
        verifications_rapports = [self.verifier_rapport(rapp) for rapp in rapports]
        
        total_violations = sum(len(v["violations"]) for v in verifications_docs + verifications_rapports)
        total_avertissements = sum(len(v["avertissements"]) for v in verifications_docs + verifications_rapports)
        
        score_moyen_docs = sum(v["score_conformite"] for v in verifications_docs) / len(verifications_docs) if verifications_docs else 0.0
        score_moyen_rapports = sum(v["score_conformite"] for v in verifications_rapports) / len(verifications_rapports) if verifications_rapports else 0.0
        
        return {
            "date_verification": datetime.utcnow().isoformat(),
            "documents_verifies": len(documents),
            "rapports_verifies": len(rapports),
            "total_violations": total_violations,
            "total_avertissements": total_avertissements,
            "score_conformite_documents": score_moyen_docs,
            "score_conformite_rapports": score_moyen_rapports,
            "conforme_global": total_violations == 0,
            "details_documents": verifications_docs,
            "details_rapports": verifications_rapports
        }

