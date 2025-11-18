import feedparser
import httpx
from datetime import datetime, timezone
from typing import List, Dict, Any, Optional
from urllib.parse import urlparse
import hashlib
import time

from src.utils.logger import configurer_logger
from src.utils.config import config_globale
from src.models.schema import DocumentOSINT, SourceCollecte

logger = configurer_logger()


class CollecteurRSS:
    def __init__(self):
        self.delai_requetes = config_globale.obtenir("pipeline.delai_entre_requetes", 1.0)
        self.timeout = config_globale.obtenir("pipeline.timeout_requete", 30)
        self.user_agent = config_globale.obtenir("sources.rss.user_agent", "OSINT-IA-Bot/1.0")
        self.derniere_requete = 0.0
    
    def _respecter_delai(self):
        temps_actuel = time.time()
        temps_ecoule = temps_actuel - self.derniere_requete
        if temps_ecoule < self.delai_requetes:
            time.sleep(self.delai_requetes - temps_ecoule)
        self.derniere_requete = time.time()
    
    def collecter_flux(self, url_flux: str) -> List[Dict[str, Any]]:
        self._respecter_delai()
        
        try:
            headers = {"User-Agent": self.user_agent}
            response = httpx.get(url_flux, headers=headers, timeout=self.timeout, follow_redirects=True)
            response.raise_for_status()
            
            flux = feedparser.parse(response.text)
            articles = []
            
            for entry in flux.entries:
                article = {
                    "titre": entry.get("title", ""),
                    "url": entry.get("link", ""),
                    "texte": entry.get("summary", ""),
                    "date_publication": self._parser_date(entry.get("published", "")),
                    "auteur": entry.get("author", ""),
                    "tags": [tag.term for tag in entry.get("tags", [])]
                }
                articles.append(article)
            
            logger.info(f"Collecté {len(articles)} articles depuis {url_flux}")
            return articles
            
        except Exception as e:
            logger.error(f"Erreur lors de la collecte RSS {url_flux}: {e}")
            return []
    
    def _parser_date(self, date_str: str) -> Optional[datetime]:
        try:
            if hasattr(feedparser, "_parse_date"):
                parsed = feedparser._parse_date(date_str)
                if parsed:
                    return datetime.fromtimestamp(time.mktime(parsed), tz=timezone.utc)
        except:
            pass
        return datetime.now(timezone.utc)
    
    def convertir_en_document(self, article: Dict[str, Any], source: str) -> DocumentOSINT:
        contenu_complet = f"{article.get('titre', '')}\n{article.get('texte', '')}"
        hash_contenu = hashlib.sha256(contenu_complet.encode('utf-8')).hexdigest()
        
        doc_id = hashlib.md5(f"{source}_{article['url']}".encode()).hexdigest()
        
        return DocumentOSINT(
            doc_id=doc_id,
            source=source,
            url=article['url'],
            timestamp_utc=article.get('date_publication', datetime.now(timezone.utc)),
            titre=article.get('titre'),
            texte=article.get('texte', ''),
            tags=article.get('tags', []),
            hash_contenu=hash_contenu,
            metadonnees={
                "auteur": article.get('auteur'),
                "type_source": "rss"
            }
        )

