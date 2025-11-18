from typing import List, Optional
from datetime import datetime, timezone

from src.utils.logger import configurer_logger
from src.models.schema import DocumentOSINT
from src.pipeline.ingestion.collecteur_rss import CollecteurRSS
from src.pipeline.ingestion.collecteur_web import CollecteurWeb
from src.pipeline.nettoyage.normalisateur import Normalisateur
from src.pipeline.extraction.extracteur_entites import ExtracteurEntites
from src.pipeline.extraction.classificateur import Classificateur
from src.pipeline.extraction.calculateur_credibilite import CalculateurCredibilite
from src.pipeline.embeddings.generateur_embeddings import GenerateurEmbeddings
from src.pipeline.indexation.indexeur_faiss import IndexeurFAISS

logger = configurer_logger()


class PipelineOSINT:
    def __init__(self):
        self.collecteur_rss = CollecteurRSS()
        self.collecteur_web = CollecteurWeb()
        self.normalisateur = Normalisateur()
        self.extracteur_entites = ExtracteurEntites()
        self.classificateur = Classificateur()
        self.calculateur_credibilite = CalculateurCredibilite()
        self.generateur_embeddings = GenerateurEmbeddings()
        self.indexeur = IndexeurFAISS(dimension=self.generateur_embeddings.dimension)
    
    def traiter_document(self, document: DocumentOSINT) -> Optional[DocumentOSINT]:
        try:
            document = self.normalisateur.normaliser_document(document)
            
            if not self.normalisateur.valider_document(document):
                return None
            
            document = self.extracteur_entites.extraire_entites(document)
            document = self.classificateur.classifier_document(document)
            document.score_credibilite = self.calculateur_credibilite.calculer_score(document)
            
            embedding = self.generateur_embeddings.generer_embedding(document)
            if embedding is not None:
                self.indexeur.ajouter_documents([document], [embedding])
            
            logger.info(f"Document {document.doc_id} traité avec succès")
            return document
            
        except Exception as e:
            logger.error(f"Erreur lors du traitement du document {document.doc_id}: {e}")
            return None
    
    def traiter_documents_batch(self, documents: List[DocumentOSINT]) -> List[DocumentOSINT]:
        documents_valides = []
        
        for doc in documents:
            doc_traite = self.traiter_document(doc)
            if doc_traite:
                documents_valides.append(doc_traite)
        
        if documents_valides:
            embeddings = self.generateur_embeddings.generer_embeddings_batch(documents_valides)
            self.indexeur.ajouter_documents(documents_valides, embeddings)
        
        return documents_valides
    
    def collecter_et_traiter_rss(self, url_flux: str, nom_source: str) -> List[DocumentOSINT]:
        articles = self.collecteur_rss.collecter_flux(url_flux)
        documents = [
            self.collecteur_rss.convertir_en_document(article, nom_source)
            for article in articles
        ]
        return self.traiter_documents_batch(documents)
    
    def collecter_et_traiter_web(self, url: str) -> Optional[DocumentOSINT]:
        document = self.collecteur_web.collecter_page(url)
        if document:
            return self.traiter_document(document)
        return None

