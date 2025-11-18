import faiss
import numpy as np
from pathlib import Path
from typing import List, Optional, Tuple
import pickle

from src.utils.logger import configurer_logger
from src.utils.config import config_globale
from src.models.schema import DocumentOSINT

logger = configurer_logger()


class IndexeurFAISS:
    def __init__(self, dimension: int = 384):
        self.dimension = dimension
        self.index: Optional[faiss.Index] = None
        self.ids_documents: List[str] = []
        self.chemin_index = Path(config_globale.obtenir("indexation.index_path", "data/indexes/faiss_index.idx"))
        self.chemin_metadata = self.chemin_index.parent / f"{self.chemin_index.stem}_metadata.pkl"
        self._initialiser_index()
    
    def _initialiser_index(self):
        metrique = config_globale.obtenir("indexation.metrique", "cosine")
        
        if metrique == "cosine":
            self.index = faiss.IndexFlatIP(self.dimension)
        else:
            self.index = faiss.IndexFlatL2(self.dimension)
        
        if self.chemin_index.exists() and self.chemin_metadata.exists():
            self._charger_index()
    
    def _charger_index(self):
        try:
            self.index = faiss.read_index(str(self.chemin_index))
            with open(self.chemin_metadata, 'rb') as f:
                self.ids_documents = pickle.load(f)
            logger.info(f"Index FAISS chargé: {self.index.ntotal} vecteurs")
        except Exception as e:
            logger.error(f"Erreur lors du chargement de l'index: {e}")
            self.index = faiss.IndexFlatIP(self.dimension)
            self.ids_documents = []
    
    def _sauvegarder_index(self):
        self.chemin_index.parent.mkdir(parents=True, exist_ok=True)
        try:
            faiss.write_index(self.index, str(self.chemin_index))
            with open(self.chemin_metadata, 'wb') as f:
                pickle.dump(self.ids_documents, f)
            logger.info(f"Index FAISS sauvegardé: {self.index.ntotal} vecteurs")
        except Exception as e:
            logger.error(f"Erreur lors de la sauvegarde de l'index: {e}")
    
    def ajouter_documents(self, documents: List[DocumentOSINT], embeddings: List[np.ndarray]):
        if not self.index:
            logger.error("Index non initialisé")
            return
        
        embeddings_valides = []
        ids_valides = []
        
        for doc, emb in zip(documents, embeddings):
            if emb is not None and emb.shape[0] == self.dimension:
                embeddings_valides.append(emb)
                ids_valides.append(doc.doc_id)
                doc.embedding_id = doc.doc_id
        
        if not embeddings_valides:
            logger.warning("Aucun embedding valide à indexer")
            return
        
        embeddings_array = np.vstack(embeddings_valides).astype('float32')
        
        if self.index.metric_type == faiss.METRIC_INNER_PRODUCT:
            faiss.normalize_L2(embeddings_array)
        
        self.index.add(embeddings_array)
        self.ids_documents.extend(ids_valides)
        
        logger.info(f"{len(embeddings_valides)} documents ajoutés à l'index")
        self._sauvegarder_index()
    
    def rechercher(self, embedding: np.ndarray, k: int = 5) -> List[Tuple[str, float]]:
        if not self.index or self.index.ntotal == 0:
            logger.warning("Index vide ou non initialisé")
            return []
        
        if embedding is None or embedding.shape[0] != self.dimension:
            logger.error("Embedding invalide pour la recherche")
            return []
        
        embedding = embedding.reshape(1, -1).astype('float32')
        
        if self.index.metric_type == faiss.METRIC_INNER_PRODUCT:
            faiss.normalize_L2(embedding)
        
        distances, indices = self.index.search(embedding, min(k, self.index.ntotal))
        
        resultats = []
        for dist, idx in zip(distances[0], indices[0]):
            if idx < len(self.ids_documents):
                resultats.append((self.ids_documents[idx], float(dist)))
        
        return resultats
    
    def obtenir_statistiques(self) -> dict:
        return {
            "nombre_vecteurs": self.index.ntotal if self.index else 0,
            "dimension": self.dimension,
            "type_metrique": "cosine" if self.index and self.index.metric_type == faiss.METRIC_INNER_PRODUCT else "l2"
        }

