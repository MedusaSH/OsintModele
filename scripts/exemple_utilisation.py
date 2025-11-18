import sys
from pathlib import Path

racine_projet = Path(__file__).parent.parent
sys.path.insert(0, str(racine_projet))

from src.pipeline.pipeline_principal import PipelineOSINT
from src.pipeline.rag.synthetiseur import SynthetiseurRAG
from src.stockage.gestionnaire_mongodb import GestionnaireMongoDB
from src.compliance.checklist_conformite import ChecklistConformite
from src.metriques.calculateur_metriques import CalculateurMetriques
from src.utils.logger import configurer_logger

logger = configurer_logger()


def exemple_collecte_rss():
    logger.info("=== Exemple: Collecte depuis flux RSS ===")
    
    pipeline = PipelineOSINT()
    url_flux = "https://www.lemonde.fr/rss/une.xml"
    
    documents = pipeline.collecter_et_traiter_rss(url_flux, "lemonde")
    logger.info(f"Documents collectés et traités: {len(documents)}")
    
    try:
        stockage = GestionnaireMongoDB()
        if stockage.client:
            stockage.sauvegarder_documents_batch(documents)
            logger.info(f"{len(documents)} documents sauvegardés dans MongoDB")
        else:
            logger.warning("MongoDB non disponible, documents non sauvegardés")
    except Exception as e:
        logger.warning(f"Impossible de sauvegarder dans MongoDB: {e}")
    
    return documents


def exemple_collecte_web():
    logger.info("=== Exemple: Collecte depuis page web ===")
    
    pipeline = PipelineOSINT()
    url = "https://www.lemonde.fr/cybersecurite/article/2024/01/15/cyberattaque-majeure-en-france.html"
    
    document = pipeline.collecter_et_traiter_web(url)
    if document:
        logger.info(f"Document collecté: {document.doc_id}")
        
        try:
            stockage = GestionnaireMongoDB()
            if stockage.client:
                stockage.sauvegarder_document(document)
                logger.info("Document sauvegardé dans MongoDB")
            else:
                logger.warning("MongoDB non disponible, document non sauvegardé")
        except Exception as e:
            logger.warning(f"Impossible de sauvegarder dans MongoDB: {e}")
        
        return document
    return None


def exemple_generation_rapport():
    logger.info("=== Exemple: Génération de rapport RAG ===")
    
    pipeline = PipelineOSINT()
    synthetiseur = SynthetiseurRAG(pipeline.indexeur, pipeline.generateur_embeddings)
    
    try:
        stockage = GestionnaireMongoDB()
        if stockage.client:
            documents = stockage.rechercher_documents({"categorie": "cybersecurite"}, limite=10)
        else:
            logger.warning("MongoDB non disponible, utilisation des documents de l'index FAISS")
            documents = []
    except Exception as e:
        logger.warning(f"MongoDB non disponible: {e}, utilisation des documents de l'index FAISS")
        documents = []
    
    if not documents:
        logger.info("Aucun document trouvé dans MongoDB, utilisation de documents de test depuis l'index")
        from src.pipeline.indexation.indexeur_faiss import IndexeurFAISS
        from src.pipeline.embeddings.generateur_embeddings import GenerateurEmbeddings
        
        requete_test = "cybersecurite"
        embedding_requete = pipeline.generateur_embeddings.modele.encode(
            requete_test,
            convert_to_numpy=True,
            normalize_embeddings=True
        )
        resultats = pipeline.indexeur.rechercher(embedding_requete, k=5)
        
        if resultats:
            logger.info(f"Trouvé {len(resultats)} documents pertinents dans l'index FAISS")
            documents = [pipeline.indexeur.ids_documents[i] for i, _ in enumerate(resultats) if i < len(pipeline.indexeur.ids_documents)]
            logger.warning("Note: Les documents ne peuvent pas être récupérés sans MongoDB. Le rapport ne sera pas généré.")
            return None
    
    if documents:
        requete = "Quelles sont les dernières cyberattaques majeures en France?"
        rapport = synthetiseur.generer_rapport(requete, documents)
        
        if rapport:
            logger.info(f"Rapport généré: {rapport.rapport_id}")
            logger.info(f"Score de confiance: {rapport.score_confiance_global:.2f}")
            logger.info(f"Contenu (extrait): {rapport.contenu[:200]}...")
            
            try:
                stockage = GestionnaireMongoDB()
                if stockage.client:
                    stockage.sauvegarder_rapport(rapport)
                    logger.info("Rapport sauvegardé dans MongoDB")
            except Exception as e:
                logger.warning(f"Impossible de sauvegarder le rapport: {e}")
            
            return rapport
    else:
        logger.warning("Aucun document disponible pour générer un rapport")
    
    return None


def exemple_verification_conformite():
    logger.info("=== Exemple: Vérification de conformité ===")
    
    try:
        stockage = GestionnaireMongoDB()
        if stockage.client:
            documents = stockage.rechercher_documents({}, limite=10)
        else:
            logger.warning("MongoDB non disponible, utilisation de documents de test")
            documents = []
    except Exception as e:
        logger.warning(f"MongoDB non disponible: {e}")
        documents = []
    
    rapports = []
    
    if not documents:
        logger.info("Aucun document dans MongoDB, création d'un document de test")
        from src.models.schema import DocumentOSINT
        from datetime import datetime, timezone
        
        doc_test = DocumentOSINT(
            doc_id="test_001",
            source="test",
            url="https://example.com/test",
            timestamp_utc=datetime.now(timezone.utc),
            texte="Document de test pour vérification de conformité. Ce document contient suffisamment de texte pour être validé.",
            titre="Document de test",
            hash_contenu="test_hash",
            score_credibilite=0.7
        )
        documents = [doc_test]
    
    checklist = ChecklistConformite()
    rapport_conformite = checklist.generer_rapport_conformite(documents, rapports)
    
    logger.info(f"Score de conformité documents: {rapport_conformite['score_conformite_documents']:.2%}")
    logger.info(f"Violations détectées: {rapport_conformite['total_violations']}")
    logger.info(f"Avertissements: {rapport_conformite['total_avertissements']}")
    
    return rapport_conformite


def exemple_metriques():
    logger.info("=== Exemple: Calcul des métriques ===")
    
    try:
        stockage = GestionnaireMongoDB()
        if stockage.client:
            documents = stockage.rechercher_documents({}, limite=100)
        else:
            logger.warning("MongoDB non disponible, utilisation de documents de test")
            documents = []
    except Exception as e:
        logger.warning(f"MongoDB non disponible: {e}")
        documents = []
    
    rapports = []
    
    if not documents:
        logger.info("Aucun document dans MongoDB, création de documents de test")
        from src.models.schema import DocumentOSINT
        from datetime import datetime, timezone
        
        documents = [
            DocumentOSINT(
                doc_id=f"test_{i}",
                source="test",
                url=f"https://example.com/test{i}",
                timestamp_utc=datetime.now(timezone.utc),
                texte=f"Document de test {i} avec du contenu pour les métriques.",
                titre=f"Test {i}",
                score_credibilite=0.7 + (i * 0.05),
                categorie="test"
            )
            for i in range(5)
        ]
    
    calculateur = CalculateurMetriques()
    rapport_metriques = calculateur.generer_rapport_metriques_complet(documents, rapports)
    
    logger.info(f"Métriques NER: {rapport_metriques['metriques_ner']}")
    logger.info(f"Métriques classification: {rapport_metriques['metriques_classification']}")
    logger.info(f"Métriques qualité: {rapport_metriques['metriques_qualite']}")
    
    return rapport_metriques


if __name__ == "__main__":
    try:
        documents_rss = exemple_collecte_rss()
        document_web = exemple_collecte_web()
        rapport = exemple_generation_rapport()
        conformite = exemple_verification_conformite()
        metriques = exemple_metriques()
        
        logger.info("=== Tous les exemples exécutés avec succès ===")
    except Exception as e:
        logger.error(f"Erreur lors de l'exécution des exemples: {e}", exc_info=True)

