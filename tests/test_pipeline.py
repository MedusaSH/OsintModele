import pytest
from datetime import datetime, timezone
from src.models.schema import DocumentOSINT
from src.pipeline.nettoyage.normalisateur import Normalisateur
from src.pipeline.extraction.extracteur_entites import ExtracteurEntites
from src.pipeline.extraction.calculateur_credibilite import CalculateurCredibilite
from src.compliance.checklist_conformite import ChecklistConformite


def test_normalisation():
    normalisateur = Normalisateur()
    
    doc = DocumentOSINT(
        doc_id="test_001",
        source="test",
        url="https://example.com",
        timestamp_utc=datetime.now(timezone.utc),
        texte="  Texte   avec   espaces   multiples  \n\n\n",
        titre="  Titre  "
    )
    
    doc_normalise = normalisateur.normaliser_document(doc)
    
    assert "  " not in doc_normalise.texte
    assert doc_normalise.titre == "Titre"
    assert doc_normalise.langue in ["fr", "en"]


def test_validation_document():
    normalisateur = Normalisateur()
    
    doc_valide = DocumentOSINT(
        doc_id="test_002",
        source="test",
        url="https://example.com",
        timestamp_utc=datetime.now(timezone.utc),
        texte="Ceci est un texte suffisamment long pour être validé par le système de validation."
    )
    
    doc_invalide = DocumentOSINT(
        doc_id="test_003",
        source="test",
        url="https://example.com",
        timestamp_utc=datetime.now(timezone.utc),
        texte="Court"
    )
    
    assert normalisateur.valider_document(doc_valide) == True
    assert normalisateur.valider_document(doc_invalide) == False


def test_calcul_credibilite():
    calculateur = CalculateurCredibilite()
    
    doc = DocumentOSINT(
        doc_id="test_004",
        source="lemonde.fr",
        url="https://www.lemonde.fr/article.html",
        timestamp_utc=datetime.now(timezone.utc),
        texte="Article de test avec suffisamment de contenu pour être évalué correctement." * 20,
        titre="Titre de l'article"
    )
    
    score = calculateur.calculer_score(doc)
    
    assert 0.0 <= score <= 1.0
    assert score > 0.5


def test_checklist_conformite():
    checklist = ChecklistConformite()
    
    doc_conforme = DocumentOSINT(
        doc_id="test_005",
        source="test",
        url="https://example.com",
        timestamp_utc=datetime.now(timezone.utc),
        texte="Document conforme avec toutes les informations requises pour la validation.",
        hash_contenu="abc123",
        score_credibilite=0.7
    )
    
    doc_non_conforme = DocumentOSINT(
        doc_id="test_006",
        source="test",
        url="",
        timestamp_utc=datetime.now(timezone.utc),
        texte="Court"
    )
    
    resultat_conforme = checklist.verifier_document(doc_conforme)
    resultat_non_conforme = checklist.verifier_document(doc_non_conforme)
    
    assert resultat_conforme["conforme"] == True
    assert resultat_non_conforme["conforme"] == False
    assert len(resultat_non_conforme["violations"]) > 0


if __name__ == "__main__":
    pytest.main([__file__, "-v"])

