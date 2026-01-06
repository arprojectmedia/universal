"""
╔═══════════════════════════════════════════════════════════════════════════╗
║                                                                           ║
║                    PUBLICATION QUEUE - File de publication                ║
║                  Gestion séquentielle des publications sociales           ║
║                                                                           ║
║  • File d'attente persistante (JSON)                                     ║
║  • Statuts: pending/in_progress/completed/failed                         ║
║  • Ordonnancement intelligent                                            ║
║  • Retry automatique                                                     ║
║  • Historique complet                                                    ║
║                                                                           ║
╚═══════════════════════════════════════════════════════════════════════════╝
"""

import json
from pathlib import Path
from typing import Dict, List, Optional, Any
from datetime import datetime
from dataclasses import dataclass, field, asdict
from enum import Enum

# ═══════════════════════════════════════════════════════════════════════════
# IMPORTS I18N
# ═══════════════════════════════════════════════════════════════════════════

try:
    from i18n_manager import t
    I18N_AVAILABLE = True
except ImportError:
    I18N_AVAILABLE = False
    def t(key, **kwargs):
        return f"[{key}]"

# ═══════════════════════════════════════════════════════════════════════════
# ENUMS
# ═══════════════════════════════════════════════════════════════════════════

class PublicationStatus(str, Enum):
    """Statuts possibles d'une publication"""
    PENDING = "pending"
    IN_PROGRESS = "in_progress"
    COMPLETED = "completed"
    FAILED = "failed"
    CANCELLED = "cancelled"

class PublicationMode(str, Enum):
    """Modes de publication"""
    MANUAL = "manual"
    AUTO_NOW = "auto_now"
    AUTO_SCHEDULED = "auto_scheduled"

# ═══════════════════════════════════════════════════════════════════════════
# DATACLASSES
# ═══════════════════════════════════════════════════════════════════════════

@dataclass
class PublicationRequest:
    """Requête de publication"""
    id: str
    client_id: str
    platform: str
    media_path: str
    caption: str
    mode: PublicationMode = PublicationMode.MANUAL
    scheduled_at: Optional[str] = None  # ISO 8601
    status: PublicationStatus = PublicationStatus.PENDING
    created_at: str = field(default_factory=lambda: datetime.now().isoformat())
    updated_at: str = field(default_factory=lambda: datetime.now().isoformat())
    attempts: int = 0
    max_attempts: int = 3
    last_error: Optional[str] = None
    platform_post_id: Optional[str] = None
    metadata: Dict[str, Any] = field(default_factory=dict)

# ═══════════════════════════════════════════════════════════════════════════
# CLASSE PRINCIPALE
# ═══════════════════════════════════════════════════════════════════════════

class PublicationQueue:
    """File d'attente pour publications sociales"""
    
    def __init__(self, workspace_root: Optional[Path] = None):
        self.workspace_root = Path(workspace_root) if workspace_root else Path.cwd()
        self.queue_file = self.workspace_root / ".publication_queue" / "queue.json"
        self.queue_file.parent.mkdir(parents=True, exist_ok=True)
        self._queue: List[PublicationRequest] = []
        self._load_queue()
    
    def _load_queue(self):
        """Charge la file depuis le disque"""
        if not self.queue_file.exists():
            self._queue = []
            return
        
        try:
            with open(self.queue_file, 'r', encoding='utf-8') as f:
                data = json.load(f)
            self._queue = [PublicationRequest(**req) for req in data]
        except Exception as e:
            print(f"[QUEUE] Erreur chargement: {e}")
            self._queue = []
    
    def _save_queue(self):
        """Sauvegarde la file sur le disque"""
        try:
            data = [asdict(req) for req in self._queue]
            with open(self.queue_file, 'w', encoding='utf-8') as f:
                json.dump(data, f, indent=2, ensure_ascii=False)
        except Exception as e:
            print(f"[QUEUE] Erreur sauvegarde: {e}")
    
    def add(self, client_id: str, platform: str, media_path: str, caption: str,
            mode: PublicationMode = PublicationMode.MANUAL,
            scheduled_at: Optional[str] = None, metadata: Optional[Dict] = None) -> PublicationRequest:
        """Ajoute une publication à la file"""
        import uuid
        request = PublicationRequest(
            id=f"pub_{uuid.uuid4().hex[:12]}",
            client_id=client_id,
            platform=platform,
            media_path=media_path,
            caption=caption,
            mode=mode,
            scheduled_at=scheduled_at,
            metadata=metadata or {}
        )
        self._queue.append(request)
        self._save_queue()
        return request
    
    def get_pending(self, platform: Optional[str] = None) -> List[PublicationRequest]:
        """Récupère les publications en attente"""
        pending = [req for req in self._queue if req.status == PublicationStatus.PENDING]
        if platform:
            pending = [req for req in pending if req.platform == platform]
        return pending
    
    def mark_in_progress(self, request_id: str):
        """Marque une publication comme en cours"""
        for req in self._queue:
            if req.id == request_id:
                req.status = PublicationStatus.IN_PROGRESS
                req.updated_at = datetime.now().isoformat()
                req.attempts += 1
                self._save_queue()
                break
    
    def mark_completed(self, request_id: str, platform_post_id: Optional[str] = None):
        """Marque une publication comme terminée"""
        for req in self._queue:
            if req.id == request_id:
                req.status = PublicationStatus.COMPLETED
                req.platform_post_id = platform_post_id
                req.updated_at = datetime.now().isoformat()
                self._save_queue()
                break
    
    def mark_failed(self, request_id: str, error: str):
        """Marque une publication comme échouée"""
        for req in self._queue:
            if req.id == request_id:
                req.status = PublicationStatus.FAILED
                req.last_error = error
                req.updated_at = datetime.now().isoformat()
                self._save_queue()
                break
    
    def get_status_summary(self) -> Dict[str, int]:
        """Retourne un résumé des statuts"""
        from collections import Counter
        return dict(Counter(req.status for req in self._queue))


# ═══════════════════════════════════════════════════════════════════════════
# SINGLETON
# ═══════════════════════════════════════════════════════════════════════════

_queue_instance: Optional[PublicationQueue] = None

def get_publication_queue(workspace_root: Optional[Path] = None) -> PublicationQueue:
    global _queue_instance
    if _queue_instance is None:
        _queue_instance = PublicationQueue(workspace_root)
    return _queue_instance
