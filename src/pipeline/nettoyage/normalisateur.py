import re
import unicodedata
from typing import Optional
from langdetect import detect, LangDetectException

from src.utils.logger import configurer_logger
from src.models.schema import DocumentOSINT

logger = configurer_logger()


class Normalisateur:
    def __init__(self):
        self.detection_langue_activee = True
    
    def normaliser_document(self, document: DocumentOSINT) -> DocumentOSINT:
        document.texte = self._nettoyer_texte(document.texte)
        document.titre = self._nettoyer_texte(document.titre) if document.titre else None
        
        if self.detection_langue_activee and not document.langue:
            document.langue = self._detecter_langue(document.texte)
        
        document.texte = self._normaliser_encodage(document.texte)
        document.texte = self._supprimer_espaces_excessifs(document.texte)
        
        return document
    
    def _nettoyer_texte(self, texte: str) -> str:
        if not texte:
            return ""
        
        texte = unicodedata.normalize('NFKD', texte)
        texte = re.sub(r'\r\n', '\n', texte)
        texte = re.sub(r'\r', '\n', texte)
        texte = re.sub(r'\t', ' ', texte)
        texte = re.sub(r'[^\S\n]+', ' ', texte)
        texte = re.sub(r'\n{3,}', '\n\n', texte)
        
        return texte.strip()
    
    def _normaliser_encodage(self, texte: str) -> str:
        try:
            texte.encode('utf-8')
            return texte
        except UnicodeEncodeError:
            return texte.encode('utf-8', errors='ignore').decode('utf-8')
    
    def _supprimer_espaces_excessifs(self, texte: str) -> str:
        lignes = texte.split('\n')
        lignes_nettoyees = [ligne.strip() for ligne in lignes if ligne.strip()]
        return '\n'.join(lignes_nettoyees)
    
    def _detecter_langue(self, texte: str) -> str:
        if not texte or len(texte) < 10:
            return "fr"
        
        try:
            langue = detect(texte)
            return langue if langue else "fr"
        except LangDetectException:
            return "fr"
    
    def valider_document(self, document: DocumentOSINT) -> bool:
        if not document.texte or len(document.texte.strip()) < 50:
            logger.warning(f"Document {document.doc_id} rejeté: texte trop court")
            return False
        
        if not document.url:
            logger.warning(f"Document {document.doc_id} rejeté: URL manquante")
            return False
        
        return True

