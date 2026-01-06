"""
╔═══════════════════════════════════════════════════════════════════════════╗
║                                                                           ║
║                    BASE PUBLISHER - Classe abstraite                      ║
║                    pour tous les publishers de plateformes                ║
║                                                                           ║
╚═══════════════════════════════════════════════════════════════════════════╝
"""

from abc import ABC, abstractmethod
from dataclasses import dataclass
from typing import Optional, Dict, Any
from pathlib import Path

@dataclass
class PublicationResult:
    """Résultat d'une publication"""
    success: bool
    platform: str
    post_id: Optional[str] = None
    url: Optional[str] = None
    error: Optional[str] = None
    metadata: Dict[str, Any] = None
    
    def __post_init__(self):
        if self.metadata is None:
            self.metadata = {}


class BasePublisher(ABC):
    """Classe de base pour tous les publishers"""
    
    def __init__(self, platform_name: str):
        self.platform_name = platform_name
    
    @abstractmethod
    def validate_media(self, media_path: Path) -> bool:
        """Valide le format/taille du média"""
        pass
    
    @abstractmethod
    def publish(self, access_token: str, media_path: Path, caption: str,
                **kwargs) -> PublicationResult:
        """Publie sur la plateforme"""
        pass
    
    def _safe_log(self, message: str, level: str = "INFO"):
        """Log sécurisé (ne jamais afficher de tokens)"""
        print(f"[{self.platform_name.upper()} {level}] {message}")
