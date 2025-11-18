import yaml
from pathlib import Path
from typing import Dict, Any
from dotenv import load_dotenv
import os


load_dotenv()


class ChargeurConfig:
    def __init__(self, chemin_config: str = "config/config.yaml"):
        self.chemin_config = Path(chemin_config)
        self.config: Dict[str, Any] = {}
        self._charger_config()
        self._charger_variables_environnement()
    
    def _charger_config(self):
        if self.chemin_config.exists():
            with open(self.chemin_config, 'r', encoding='utf-8') as f:
                self.config = yaml.safe_load(f) or {}
        else:
            self.config = {}
    
    def _charger_variables_environnement(self):
        if "stockage" in self.config:
            stockage = self.config["stockage"]
            stockage["host"] = os.getenv("MONGODB_HOST", stockage.get("host", "localhost"))
            stockage["port"] = int(os.getenv("MONGODB_PORT", stockage.get("port", 27017)))
            stockage["database"] = os.getenv("MONGODB_DB", stockage.get("database", "osint_db"))
        
        if "rag" in self.config:
            rag = self.config["rag"]
            rag["api_key"] = os.getenv("OPENAI_API_KEY", rag.get("api_key", ""))
            rag["huggingface_api_key"] = os.getenv("HUGGINGFACE_API_KEY", rag.get("huggingface_api_key", ""))
            rag["claude_api_key"] = os.getenv("CLAUDE_API_KEY", rag.get("claude_api_key", ""))
            rag["backend"] = os.getenv("RAG_BACKEND", rag.get("backend", "claude"))
    
    def obtenir(self, chemin: str, valeur_par_defaut: Any = None) -> Any:
        cles = chemin.split(".")
        valeur = self.config
        for cle in cles:
            if isinstance(valeur, dict) and cle in valeur:
                valeur = valeur[cle]
            else:
                return valeur_par_defaut
        return valeur
    
    def obtenir_tout(self) -> Dict[str, Any]:
        return self.config.copy()


config_globale = ChargeurConfig()

