import spacy
from typing import List, Optional
from spacy import displacy

from src.utils.logger import configurer_logger
from src.utils.config import config_globale
from src.models.schema import DocumentOSINT, EntiteNommee, TypeEntite

logger = configurer_logger()


class ExtracteurEntites:
    def __init__(self):
        modele_ner = config_globale.obtenir("extraction.ner.modele", "fr_core_news_md")
        try:
            self.nlp = spacy.load(modele_ner)
        except OSError:
            logger.warning(f"Modèle {modele_ner} non trouvé, utilisation du modèle par défaut")
            try:
                self.nlp = spacy.load("fr_core_news_sm")
            except:
                logger.error("Impossible de charger un modèle spaCy. Exécutez: python -m spacy download fr_core_news_sm")
                self.nlp = None
        
        self.types_entites_autorises = config_globale.obtenir(
            "extraction.ner.types_entites",
            ["PERSON", "ORG", "LOC", "GPE", "EVENT", "DATE"]
        )
        self.mapping_types = {
            "PERSON": TypeEntite.PERSONNE,
            "ORG": TypeEntite.ORGANISATION,
            "LOC": TypeEntite.LIEU,
            "GPE": TypeEntite.PAYS,
            "EVENT": TypeEntite.EVENEMENT,
            "DATE": TypeEntite.DATE,
            "MISC": TypeEntite.AUTRE
        }
    
    def extraire_entites(self, document: DocumentOSINT) -> DocumentOSINT:
        if not self.nlp:
            logger.error("Modèle NER non disponible")
            return document
        
        texte_complet = f"{document.titre or ''}\n{document.texte}"
        doc_spacy = self.nlp(texte_complet)
        
        entites = []
        for ent in doc_spacy.ents:
            if ent.label_ in self.types_entites_autorises:
                type_entite = self.mapping_types.get(ent.label_, TypeEntite.AUTRE)
                
                entite = EntiteNommee(
                    type=type_entite,
                    texte=ent.text,
                    confiance=ent._.score if hasattr(ent._, 'score') else 0.8,
                    position_debut=ent.start_char,
                    position_fin=ent.end_char
                )
                entites.append(entite)
        
        document.entites = entites
        logger.info(f"Extrait {len(entites)} entités du document {document.doc_id}")
        
        return document
    
    def enrichir_entites_wikidata(self, entites: List[EntiteNommee]) -> List[EntiteNommee]:
        pass

