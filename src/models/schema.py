from pydantic import BaseModel, Field, HttpUrl
from typing import List, Optional, Dict, Any
from datetime import datetime
from enum import Enum


class TypeEntite(str, Enum):
    PERSONNE = "PERSON"
    ORGANISATION = "ORG"
    LIEU = "LOC"
    PAYS = "GPE"
    EVENEMENT = "EVENT"
    DATE = "DATE"
    PRODUIT = "PRODUCT"
    AUTRE = "MISC"


class EntiteNommee(BaseModel):
    type: TypeEntite
    texte: str
    qid: Optional[str] = None
    confiance: float = Field(ge=0.0, le=1.0)
    position_debut: int
    position_fin: int


class Geolocalisation(BaseModel):
    pays: Optional[str] = None
    region: Optional[str] = None
    ville: Optional[str] = None
    latitude: Optional[float] = None
    longitude: Optional[float] = None
    source: Optional[str] = None


class DocumentOSINT(BaseModel):
    doc_id: str = Field(..., description="Identifiant unique du document")
    source: str = Field(..., description="Nom de la source")
    url: HttpUrl = Field(..., description="URL source")
    timestamp_utc: datetime = Field(..., description="Horodatage UTC de collecte")
    titre: Optional[str] = None
    texte: str = Field(..., description="Texte extrait et nettoyé")
    langue: str = Field(default="fr", description="Code langue ISO 639-1")
    entites: List[EntiteNommee] = Field(default_factory=list)
    geo: Optional[Geolocalisation] = None
    embedding_id: Optional[str] = None
    score_credibilite: float = Field(default=0.5, ge=0.0, le=1.0)
    tags: List[str] = Field(default_factory=list)
    categorie: Optional[str] = None
    html_brut: Optional[str] = None
    metadonnees: Dict[str, Any] = Field(default_factory=dict)
    hash_contenu: Optional[str] = None


class SourceCollecte(BaseModel):
    nom: str
    type: str
    url: HttpUrl
    actif: bool = True
    derniere_collecte: Optional[datetime] = None
    frequence_minutes: int = 60
    parametres: Dict[str, Any] = Field(default_factory=dict)


class RapportOSINT(BaseModel):
    rapport_id: str
    titre: str
    contenu: str
    sources: List[HttpUrl]
    citations: List[Dict[str, Any]]
    score_confiance_global: float = Field(ge=0.0, le=1.0)
    date_generation: datetime
    requete_origine: str
    metriques: Dict[str, Any] = Field(default_factory=dict)

