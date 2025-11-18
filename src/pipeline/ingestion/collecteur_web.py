import httpx
from bs4 import BeautifulSoup
from datetime import datetime, timezone
from typing import Optional, Dict, Any
from urllib.robotparser import RobotFileParser
from urllib.parse import urljoin, urlparse
import hashlib
import time
import tldextract

from src.utils.logger import configurer_logger
from src.utils.config import config_globale
from src.models.schema import DocumentOSINT

logger = configurer_logger()


class CollecteurWeb:
    def __init__(self):
        self.delai_requetes = config_globale.obtenir("pipeline.delai_entre_requetes", 1.0)
        self.timeout = config_globale.obtenir("pipeline.timeout_requete", 30)
        self.user_agent = config_globale.obtenir("sources.rss.user_agent", "OSINT-IA-Bot/1.0")
        self.respect_robots = config_globale.obtenir("sources.web.respect_robots_txt", True)
        self.derniere_requete = 0.0
        self.robots_cache: Dict[str, RobotFileParser] = {}
    
    def _respecter_delai(self):
        temps_actuel = time.time()
        temps_ecoule = temps_actuel - self.derniere_requete
        if temps_ecoule < self.delai_requetes:
            time.sleep(self.delai_requetes - temps_ecoule)
        self.derniere_requete = time.time()
    
    def _verifier_robots_txt(self, url: str) -> bool:
        if not self.respect_robots:
            return True
        
        parsed = urlparse(url)
        domaine = f"{parsed.scheme}://{parsed.netloc}"
        
        if domaine not in self.robots_cache:
            robots_url = urljoin(domaine, "/robots.txt")
            rp = RobotFileParser()
            try:
                rp.set_url(robots_url)
                rp.read()
                self.robots_cache[domaine] = rp
            except:
                self.robots_cache[domaine] = None
        
        rp = self.robots_cache.get(domaine)
        if rp is None:
            return True
        
        return rp.can_fetch(self.user_agent, url)
    
    def collecter_page(self, url: str, extraire_html: bool = False) -> Optional[DocumentOSINT]:
        if not self._verifier_robots_txt(url):
            logger.warning(f"Accès refusé par robots.txt pour {url}")
            return None
        
        self._respecter_delai()
        
        try:
            headers = {
                "User-Agent": self.user_agent,
                "Accept": "text/html,application/xhtml+xml,application/xml;q=0.9,*/*;q=0.8",
                "Accept-Language": "fr-FR,fr;q=0.9,en;q=0.8"
            }
            
            response = httpx.get(url, headers=headers, timeout=self.timeout, follow_redirects=True)
            response.raise_for_status()
            
            soup = BeautifulSoup(response.text, 'html.parser')
            
            for script in soup(["script", "style", "nav", "footer", "header", "aside"]):
                script.decompose()
            
            titre = soup.find('title')
            titre_texte = titre.get_text(strip=True) if titre else ""
            
            texte_elements = soup.find_all(['p', 'h1', 'h2', 'h3', 'h4', 'h5', 'h6', 'article', 'main'])
            texte_complet = "\n".join([elem.get_text(strip=True) for elem in texte_elements if elem.get_text(strip=True)])
            
            if not texte_complet:
                texte_complet = soup.get_text(separator='\n', strip=True)
            
            hash_contenu = hashlib.sha256(texte_complet.encode('utf-8')).hexdigest()
            doc_id = hashlib.md5(url.encode()).hexdigest()
            
            domaine_info = tldextract.extract(url)
            source = f"{domaine_info.domain}.{domaine_info.suffix}"
            
            doc = DocumentOSINT(
                doc_id=doc_id,
                source=source,
                url=url,
                timestamp_utc=datetime.now(timezone.utc),
                titre=titre_texte,
                texte=texte_complet,
                hash_contenu=hash_contenu,
                metadonnees={
                    "type_source": "web",
                    "status_code": response.status_code,
                    "content_type": response.headers.get("content-type", "")
                }
            )
            
            if extraire_html:
                doc.html_brut = response.text
            
            logger.info(f"Page collectée: {url} ({len(texte_complet)} caractères)")
            return doc
            
        except Exception as e:
            logger.error(f"Erreur lors de la collecte web {url}: {e}")
            return None

