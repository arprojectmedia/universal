"""
╔═══════════════════════════════════════════════════════════════════════════╗
║                                                                           ║
║                    RATE LIMITER - Gestion des limites API                 ║
║                                                                           ║
╚═══════════════════════════════════════════════════════════════════════════╝
"""

import time
from typing import Dict
from datetime import datetime, timedelta

class RateLimiter:
    """Gestionnaire de rate limiting par plateforme"""
    
    # Limites par plateforme (calls par heure)
    LIMITS = {
        "instagram": 200,
        "facebook": 200,
        "tiktok": 100,
        "youtube": 100
    }
    
    def __init__(self):
        self._calls: Dict[str, list] = {}
    
    def can_call(self, platform: str) -> bool:
        """Vérifie si on peut faire un appel API"""
        if platform not in self._calls:
            self._calls[platform] = []
        
        # Nettoyer les appels > 1h
        now = datetime.now()
        hour_ago = now - timedelta(hours=1)
        self._calls[platform] = [
            t for t in self._calls[platform] if t > hour_ago
        ]
        
        # Vérifier limite
        limit = self.LIMITS.get(platform, 100)
        return len(self._calls[platform]) < limit
    
    def record_call(self, platform: str):
        """Enregistre un appel API"""
        if platform not in self._calls:
            self._calls[platform] = []
        self._calls[platform].append(datetime.now())
    
    def wait_if_needed(self, platform: str, timeout: int = 60):
        """Attend si nécessaire (max timeout secondes)"""
        start = time.time()
        while not self.can_call(platform):
            if time.time() - start > timeout:
                raise TimeoutError(f"Rate limit timeout for {platform}")
            time.sleep(1)
