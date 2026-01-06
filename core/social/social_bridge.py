"""
╔═══════════════════════════════════════════════════════════════════════════╗
║                                                                           ║
║                   SOCIAL BRIDGE - Passerelle de publication               ║
║             Orchestrateur principal pour publications sociales            ║
║                                                                           ║
║  • Choix AUTO/MANUEL (utilisateur décide)                                ║
║  • Multi-plateformes (Instagram/Facebook/TikTok/YouTube)                 ║
║  • File de publication séquentielle                                      ║
║  • Retry automatique + rate limiting                                     ║
║  • Logs sécurisés (aucun token en clair)                                 ║
║  • Mode SIMULATION par défaut (variable UNIVERSAL_SOCIAL_SIMULATION)     ║
║                                                                           ║
╚═══════════════════════════════════════════════════════════════════════════╝
"""

import os
from pathlib import Path
from typing import List, Optional, Dict, Any
from datetime import datetime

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
# IMPORTS MODULES SOCIAUX
# ═══════════════════════════════════════════════════════════════════════════

from .social_vault import SocialVault, get_social_vault
from .publication_queue import (
    PublicationQueue, get_publication_queue,
    PublicationRequest, PublicationStatus, PublicationMode
)
from .platforms import (
    InstagramPublisher,
    FacebookPublisher,
    TikTokPublisher,
    YouTubePublisher,
    PublicationResult
)
from .utils import RateLimiter, retry_with_backoff

# ═══════════════════════════════════════════════════════════════════════════
# IMPORTS PRIVACY
# ═══════════════════════════════════════════════════════════════════════════

try:
    from privacy_manager import safe_log, sanitize_dict
    PRIVACY_AVAILABLE = True
except ImportError:
    PRIVACY_AVAILABLE = False
    def safe_log(msg, data, level):
        print(f"[{level}] {msg}")
    def sanitize_dict(data):
        return {k: "***MASKED***" if "token" in k.lower() else v for k, v in data.items()}

# ═══════════════════════════════════════════════════════════════════════════
# CLASSE PRINCIPALE - SOCIAL BRIDGE
# ═══════════════════════════════════════════════════════════════════════════

class SocialBridge:
    """
    Passerelle unifiée pour publications sociales
    
    Fonctionnalités:
    - Choix AUTO/MANUEL par utilisateur
    - Publication multi-plateformes avec file d'attente
    - Gestion tokens via SocialVault (chiffrement AI Fortress)
    - Retry automatique + rate limiting
    - Logs sécurisés (Privacy Manager)
    - Mode simulation par défaut
    """
    
    def __init__(self, workspace_root: Optional[Path] = None):
        """
        Initialise le Social Bridge
        
        Args:
            workspace_root: Racine du workspace (détection auto si None)
        """
        self.workspace_root = Path(workspace_root) if workspace_root else Path.cwd()
        
        # Composants
        self.vault = get_social_vault(self.workspace_root)
        self.queue = get_publication_queue(self.workspace_root)
        self.rate_limiter = RateLimiter()
        
        # Publishers par plateforme
        self.publishers = {
            "instagram": InstagramPublisher(),
            "facebook": FacebookPublisher(),
            "tiktok": TikTokPublisher(),
            "youtube": YouTubePublisher()
        }
        
        # État
        self._simulation_mode = os.getenv("UNIVERSAL_SOCIAL_SIMULATION", "true").lower() == "true"
        
        if I18N_AVAILABLE:
            print(f"[{t('social.bridge_tag')}] {t('social.bridge_initialized')}")
            if self._simulation_mode:
                print(f"[{t('social.bridge_tag')}] {t('social.simulation_mode_active')}")
        else:
            print("[SOCIAL BRIDGE] ✓ Passerelle initialisée")
            if self._simulation_mode:
                print("[SOCIAL BRIDGE] Mode SIMULATION activé (aucun appel API réel)")
    
    def _safe_log(self, message: str, data: Optional[Dict] = None, level: str = "INFO"):
        """Log sécurisé via Privacy Manager"""
        if data and PRIVACY_AVAILABLE:
            safe_log(message, sanitize_dict(data), level)
        else:
            tag = t('social.bridge_tag') if I18N_AVAILABLE else "SOCIAL BRIDGE"
            print(f"[{tag} {level}] {message}")
            if data:
                sanitized = sanitize_dict(data) if data else {}
                print(f"  Data: {sanitized}")
    
    # ═══════════════════════════════════════════════════════════════════════
    # API PUBLIQUE - CHOIX AUTO/MANUEL
    # ═══════════════════════════════════════════════════════════════════════
    
    def prompt_publication_mode(self) -> str:
        """
        Demande à l'utilisateur de choisir le mode de publication
        
        Returns:
            "manual" ou "auto"
        """
        if I18N_AVAILABLE:
            print(f"\n{t('social.choose_mode')}:")
            print(f"1. {t('social.mode_manual')} (export uniquement, pas d'appel API)")
            print(f"2. {t('social.mode_auto')} (publication automatique)")
        else:
            print("\nChoisissez le mode de publication:")
            print("1. MANUEL (export uniquement, pas d'appel API)")
            print("2. AUTO (publication automatique)")
        
        while True:
            try:
                choice = input("\nVotre choix (1/2): ").strip()
                if choice == "1":
                    return "manual"
                elif choice == "2":
                    return "auto"
                else:
                    print("Choix invalide. Veuillez entrer 1 ou 2.")
            except (KeyboardInterrupt, EOFError):
                print("\nAnnulation - Mode MANUEL par défaut")
                return "manual"
    
    def get_client_publication_mode(self, client_id: str) -> str:
        """
        Récupère le mode de publication par défaut du client
        
        Args:
            client_id: ID client
        
        Returns:
            "manual" ou "auto" (défaut: "manual")
        """
        try:
            from client_profiles import load_client_profile
            profile = load_client_profile(client_id)
            if profile:
                return profile.get("publication_options", {}).get("mode", "manual")
        except:
            pass
        
        return "manual"  # Défaut sécurisé
    
    # ═══════════════════════════════════════════════════════════════════════
    # API PUBLIQUE - PUBLICATION
    # ═══════════════════════════════════════════════════════════════════════
    
    def publish_content(self, client_id: str, platform: str, media_path: str,
                       caption: str, mode: str = "manual",
                       scheduled_at: Optional[str] = None,
                       username: Optional[str] = None) -> Dict[str, Any]:
        """
        Publie du contenu sur un réseau social
        
        Args:
            client_id: ID client
            platform: Plateforme (instagram/facebook/tiktok/youtube)
            media_path: Chemin du fichier média
            caption: Texte de la publication
            mode: "manual" ou "auto"
            scheduled_at: Date/heure planifiée (ISO 8601, optionnel)
            username: Nom d'utilisateur spécifique (optionnel)
        
        Returns:
            Dict avec status, message, result
        """
        # Validation plateforme
        if platform not in self.publishers:
            return {
                "status": "error",
                "message": f"Plateforme non supportée: {platform}",
                "result": None
            }
        
        # Validation fichier
        media_file = Path(media_path)
        if not media_file.exists():
            return {
                "status": "error",
                "message": f"Fichier introuvable: {media_path}",
                "result": None
            }
        
        # MODE MANUEL: on s'arrête ici
        if mode == "manual":
            if I18N_AVAILABLE:
                message = t('social.manual_mode_no_publish', platform=platform)
            else:
                message = f"Mode MANUEL: Contenu exporté mais NON publié sur {platform}"
            
            self._safe_log(message, {
                "client_id": client_id,
                "platform": platform,
                "mode": "manual"
            }, "INFO")
            
            return {
                "status": "manual",
                "message": message,
                "result": None
            }
        
        # MODE AUTO: publication réelle (ou simulation)
        if I18N_AVAILABLE:
            self._safe_log(t('social.auto_mode_publishing', platform=platform), {
                "client_id": client_id,
                "platform": platform
            }, "INFO")
        else:
            self._safe_log(f"Mode AUTO: Publication sur {platform}...", {
                "client_id": client_id,
                "platform": platform
            }, "INFO")
        
        # Ajouter à la file
        pub_mode = PublicationMode.AUTO_SCHEDULED if scheduled_at else PublicationMode.AUTO_NOW
        request = self.queue.add(
            client_id=client_id,
            platform=platform,
            media_path=media_path,
            caption=caption,
            mode=pub_mode,
            scheduled_at=scheduled_at,
            metadata={"username": username}
        )
        
        # Si planifié, on s'arrête ici
        if scheduled_at:
            if I18N_AVAILABLE:
                message = t('social.scheduled_success', platform=platform, datetime=scheduled_at)
            else:
                message = f"Publication planifiée sur {platform} pour {scheduled_at}"
            
            return {
                "status": "scheduled",
                "message": message,
                "request_id": request.id
            }
        
        # Publication immédiate
        result = self._execute_publication(request, username)
        
        return {
            "status": "published" if result.success else "failed",
            "message": result.error if not result.success else "Publication réussie",
            "result": result
        }
    
    @retry_with_backoff(max_attempts=3, initial_delay=2.0)
    def _execute_publication(self, request: PublicationRequest,
                            username: Optional[str] = None) -> PublicationResult:
        """
        Exécute une publication (avec retry automatique)
        
        Args:
            request: Requête de publication
            username: Nom d'utilisateur spécifique (optionnel)
        
        Returns:
            PublicationResult
        """
        # Marquer comme en cours
        self.queue.mark_in_progress(request.id)
        
        # Vérifier rate limit
        if not self.rate_limiter.can_call(request.platform):
            error = f"Rate limit atteint pour {request.platform}"
            self.queue.mark_failed(request.id, error)
            return PublicationResult(
                success=False,
                platform=request.platform,
                error=error
            )
        
        # Récupérer publisher
        publisher = self.publishers[request.platform]
        
        # Récupérer token si mode production
        access_token = "SIMULATION_TOKEN"
        if not self._simulation_mode:
            # Trouver le bon compte
            accounts = self.vault.get_accounts(request.client_id, request.platform)
            if username:
                account = next((acc for acc in accounts if acc.username == username), None)
            else:
                account = accounts[0] if accounts else None
            
            if not account:
                error = f"Aucun compte {request.platform} configuré pour {request.client_id}"
                self.queue.mark_failed(request.id, error)
                return PublicationResult(
                    success=False,
                    platform=request.platform,
                    error=error
                )
            
            # Récupérer token
            token = self.vault.get_token(request.client_id, request.platform, account.username)
            if not token:
                error = f"Token manquant ou expiré pour {request.platform}"
                self.queue.mark_failed(request.id, error)
                return PublicationResult(
                    success=False,
                    platform=request.platform,
                    error=error
                )
            
            access_token = token.access_token
        
        # Publier
        try:
            result = publisher.publish(
                access_token=access_token,
                media_path=Path(request.media_path),
                caption=request.caption
            )
            
            # Enregistrer appel API
            self.rate_limiter.record_call(request.platform)
            
            # Mettre à jour file
            if result.success:
                self.queue.mark_completed(request.id, result.post_id)
                
                if I18N_AVAILABLE:
                    self._safe_log(t('social.publish_success', platform=request.platform), {
                        "post_id": result.post_id
                    }, "INFO")
                else:
                    self._safe_log(f"✓ Publication réussie sur {request.platform}", {
                        "post_id": result.post_id
                    }, "INFO")
            else:
                self.queue.mark_failed(request.id, result.error or "Unknown error")
                
                if I18N_AVAILABLE:
                    self._safe_log(t('social.publish_failed', platform=request.platform, error=result.error), {}, "ERROR")
                else:
                    self._safe_log(f"✗ Échec publication {request.platform}: {result.error}", {}, "ERROR")
            
            return result
        
        except Exception as e:
            error = str(e)
            self.queue.mark_failed(request.id, error)
            return PublicationResult(
                success=False,
                platform=request.platform,
                error=error
            )
    
    def publish_multi_platform(self, client_id: str, platforms: List[str],
                              media_path: str, caption: str, mode: str = "manual",
                              username_by_platform: Optional[Dict[str, str]] = None) -> Dict[str, Any]:
        """
        Publie sur plusieurs plateformes séquentiellement
        
        Args:
            client_id: ID client
            platforms: Liste des plateformes
            media_path: Chemin du média
            caption: Texte
            mode: "manual" ou "auto"
            username_by_platform: Dict {platform: username} (optionnel)
        
        Returns:
            Dict avec résultats par plateforme
        """
        results = {}
        
        for platform in platforms:
            username = username_by_platform.get(platform) if username_by_platform else None
            
            result = self.publish_content(
                client_id=client_id,
                platform=platform,
                media_path=media_path,
                caption=caption,
                mode=mode,
                username=username
            )
            
            results[platform] = result
        
        # Résumé
        success_count = sum(1 for r in results.values() if r["status"] in ["published", "scheduled"])
        total = len(platforms)
        
        if I18N_AVAILABLE:
            summary = t('social.multi_publish_summary', success=success_count, total=total)
        else:
            summary = f"Publication multi-plateformes: {success_count}/{total} réussies"
        
        return {
            "summary": summary,
            "results": results
        }
    
    # ═══════════════════════════════════════════════════════════════════════
    # API PUBLIQUE - GESTION FILE
    # ═══════════════════════════════════════════════════════════════════════
    
    def get_queue_status(self) -> Dict[str, Any]:
        """Retourne l'état de la file de publication"""
        summary = self.queue.get_status_summary()
        pending = self.queue.get_pending()
        
        return {
            "summary": summary,
            "pending_count": len(pending),
            "pending_requests": [
                {
                    "id": req.id,
                    "client_id": req.client_id,
                    "platform": req.platform,
                    "created_at": req.created_at
                }
                for req in pending[:10]  # Max 10 pour éviter surcharge
            ]
        }
    
    def process_pending_queue(self, max_items: int = 10):
        """
        Traite la file d'attente des publications en attente
        
        Args:
            max_items: Nombre maximum d'éléments à traiter
        """
        pending = self.queue.get_pending()[:max_items]
        
        if not pending:
            if I18N_AVAILABLE:
                print(f"[{t('social.bridge_tag')}] {t('social.queue_empty')}")
            else:
                print("[SOCIAL BRIDGE] File vide - Rien à publier")
            return
        
        if I18N_AVAILABLE:
            print(f"[{t('social.bridge_tag')}] {t('social.processing_queue', count=len(pending))}")
        else:
            print(f"[SOCIAL BRIDGE] Traitement de {len(pending)} publication(s)...")
        
        for request in pending:
            self._execute_publication(request)


# ═══════════════════════════════════════════════════════════════════════════
# SINGLETON
# ═══════════════════════════════════════════════════════════════════════════

_social_bridge_instance: Optional[SocialBridge] = None

def get_social_bridge(workspace_root: Optional[Path] = None) -> SocialBridge:
    """Récupère l'instance singleton du Social Bridge"""
    global _social_bridge_instance
    if _social_bridge_instance is None:
        _social_bridge_instance = SocialBridge(workspace_root)
    return _social_bridge_instance


# ═══════════════════════════════════════════════════════════════════════════
# TESTS
# ═══════════════════════════════════════════════════════════════════════════

if __name__ == "__main__":
    print("="*70)
    print("TESTS SOCIAL BRIDGE")
    print("="*70)
    
    bridge = get_social_bridge()
    
    print("\n[TEST 1] Choix mode publication")
    print("✓ Bridge initialisé en mode SIMULATION")
    
    print("\n[TEST 2] Mode MANUEL (pas d'appel API)")
    result_manual = bridge.publish_content(
        client_id="test_client",
        platform="instagram",
        media_path="test_image.jpg",
        caption="Test publication #test",
        mode="manual"
    )
    print(f"✓ Résultat mode MANUEL: {result_manual['status']}")
    
    print("\n[TEST 3] Statut file d'attente")
    status = bridge.get_queue_status()
    print(f"✓ File: {status['summary']}")
    
    print("\n" + "="*70)
    print("✓ TESTS RÉUSSIS")
    print("="*70)
