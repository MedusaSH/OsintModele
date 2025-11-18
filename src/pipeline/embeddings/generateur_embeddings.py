from sentence_transformers import SentenceTransformer
from typing import List, Optional
import numpy as np

from src.utils.logger import configurer_logger
from src.utils.config import config_globale
from src.models.schema import DocumentOSINT

logger = configurer_logger()


class GenerateurEmbeddings:
    def __init__(self):
        modele_nom = config_globale.obtenir(
            "embeddings.modele",
            "sentence-transformers/paraphrase-multilingual-MiniLM-L12-v2"
        )
        self.device = config_globale.obtenir("embeddings.device", "cpu")
        
        try:
            self.modele = SentenceTransformer(modele_nom, device=self.device)
            self.dimension = self.modele.get_sentence_embedding_dimension()
            logger.info(f"Modèle d'embeddings {modele_nom} chargé (dimension: {self.dimension})")
        except Exception as e:
            logger.error(f"Erreur lors du chargement du modèle d'embeddings: {e}")
            self.modele = None
            self.dimension = config_globale.obtenir("embeddings.dimension", 384)
    
    def generer_embedding(self, document: DocumentOSINT) -> Optional[np.ndarray]:
        if not self.modele:
            logger.error("Modèle d'embeddings non disponible")
            return None
        
        texte = f"{document.titre or ''}\n{document.texte}"
        texte = texte[:512]
        
        try:
            embedding = self.modele.encode(texte, convert_to_numpy=True, normalize_embeddings=True)
            return embedding
        except Exception as e:
            logger.error(f"Erreur lors de la génération d'embedding: {e}")
            return None
    
    def generer_embeddings_batch(self, documents: List[DocumentOSINT]) -> List[Optional[np.ndarray]]:
        if not self.modele:
            return [None] * len(documents)
        
        textes = []
        for doc in documents:
            texte = f"{doc.titre or ''}\n{doc.texte}"
            textes.append(texte[:512])
        
        try:
            embeddings = self.modele.encode(
                textes,
                convert_to_numpy=True,
                normalize_embeddings=True,
                batch_size=config_globale.obtenir("pipeline.taille_batch_embeddings", 32),
                show_progress_bar=False
            )
            return [embeddings[i] for i in range(len(documents))]
        except Exception as e:
            logger.error(f"Erreur lors de la génération d'embeddings batch: {e}")
            return [None] * len(documents)

