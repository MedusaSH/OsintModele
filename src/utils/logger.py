import logging
import sys
from pathlib import Path
from datetime import datetime
from typing import Optional


def configurer_logger(
    nom_logger: str = "osint_ia",
    niveau: str = "INFO",
    fichier_log: Optional[str] = None
) -> logging.Logger:
    logger = logging.getLogger(nom_logger)
    logger.setLevel(getattr(logging, niveau.upper()))
    
    if logger.handlers:
        return logger
    
    format_log = logging.Formatter(
        '%(asctime)s - %(name)s - %(levelname)s - %(message)s',
        datefmt='%Y-%m-%d %H:%M:%S'
    )
    
    handler_console = logging.StreamHandler(sys.stdout)
    handler_console.setFormatter(format_log)
    logger.addHandler(handler_console)
    
    if fichier_log:
        Path(fichier_log).parent.mkdir(parents=True, exist_ok=True)
        handler_fichier = logging.FileHandler(fichier_log, encoding='utf-8')
        handler_fichier.setFormatter(format_log)
        logger.addHandler(handler_fichier)
    
    return logger

