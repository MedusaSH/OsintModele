from pymongo import MongoClient
from typing import List, Optional, Dict, Any
from datetime import datetime

from src.utils.logger import configurer_logger
from src.utils.config import config_globale
from src.models.schema import DocumentOSINT, RapportOSINT

logger = configurer_logger()


class GestionnaireMongoDB:
    def __init__(self):
        host = config_globale.obtenir("stockage.host", "localhost")
        port = config_globale.obtenir("stockage.port", 27017)
        database = config_globale.obtenir("stockage.database", "osint_db")
        
        try:
            self.client = MongoClient(host, port, serverSelectionTimeoutMS=2000)
            self.client.admin.command('ping')
            self.db = self.client[database]
            self.collection_documents = self.db[config_globale.obtenir("stockage.collection_documents", "documents")]
            self.collection_rapports = self.db["rapports"]
            self.collection_entites = self.db[config_globale.obtenir("stockage.collection_entites", "entites")]
            
            self._creer_index()
            logger.info(f"Connexion MongoDB établie: {host}:{port}/{database}")
        except Exception as e:
            logger.warning(f"MongoDB non disponible: {e}")
            logger.info("Le système fonctionnera en mode sans MongoDB (données non persistées)")
            self.client = None
    
    def _creer_index(self):
        if not self.client:
            return
        
        try:
            self.collection_documents.create_index("doc_id", unique=True)
            self.collection_documents.create_index("url")
            self.collection_documents.create_index("timestamp_utc")
            self.collection_documents.create_index("score_credibilite")
            self.collection_documents.create_index("hash_contenu")
            logger.info("Index MongoDB créés")
        except Exception as e:
            logger.warning(f"Erreur lors de la création des index: {e}")
    
    def sauvegarder_document(self, document: DocumentOSINT) -> bool:
        if not self.client:
            return False
        
        try:
            doc_dict = document.model_dump(mode='json')
            doc_dict['timestamp_utc'] = doc_dict['timestamp_utc']
            
            self.collection_documents.update_one(
                {"doc_id": document.doc_id},
                {"$set": doc_dict},
                upsert=True
            )
            return True
        except Exception as e:
            logger.error(f"Erreur lors de la sauvegarde du document: {e}")
            return False
    
    def sauvegarder_documents_batch(self, documents: List[DocumentOSINT]) -> int:
        if not self.client:
            return 0
        
        sauvegardes = 0
        for doc in documents:
            if self.sauvegarder_document(doc):
                sauvegardes += 1
        return sauvegardes
    
    def recuperer_document(self, doc_id: str) -> Optional[DocumentOSINT]:
        if not self.client:
            return None
        
        try:
            doc_dict = self.collection_documents.find_one({"doc_id": doc_id})
            if doc_dict:
                doc_dict.pop('_id', None)
                return DocumentOSINT(**doc_dict)
        except Exception as e:
            logger.error(f"Erreur lors de la récupération du document: {e}")
        return None
    
    def rechercher_documents(self, filtre: Dict[str, Any], limite: int = 100) -> List[DocumentOSINT]:
        if not self.client:
            return []
        
        try:
            resultats = self.collection_documents.find(filtre).limit(limite)
            documents = []
            for doc_dict in resultats:
                doc_dict.pop('_id', None)
                documents.append(DocumentOSINT(**doc_dict))
            return documents
        except Exception as e:
            logger.error(f"Erreur lors de la recherche: {e}")
            return []
    
    def sauvegarder_rapport(self, rapport: RapportOSINT) -> bool:
        if not self.client:
            return False
        
        try:
            rapport_dict = rapport.model_dump(mode='json')
            self.collection_rapports.insert_one(rapport_dict)
            return True
        except Exception as e:
            logger.error(f"Erreur lors de la sauvegarde du rapport: {e}")
            return False
    
    def fermer(self):
        if self.client:
            self.client.close()

