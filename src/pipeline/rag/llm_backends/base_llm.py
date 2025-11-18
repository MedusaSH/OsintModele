from abc import ABC, abstractmethod
from typing import List, Dict, Any, Optional


class BaseLLM(ABC):
    @abstractmethod
    def generer(self, prompt_systeme: str, prompt_utilisateur: str, temperature: float = 0.3, max_tokens: int = 2000) -> Optional[str]:
        pass
    
    @abstractmethod
    def est_disponible(self) -> bool:
        pass

