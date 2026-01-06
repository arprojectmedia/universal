"""
╔═══════════════════════════════════════════════════════════════════════════╗
║                                                                           ║
║                INSTAGRAM PUBLISHER - Publication Instagram                 ║
║                         Instagram Graph API                                ║
║                                                                           ║
╚═══════════════════════════════════════════════════════════════════════════╝
"""

import os
from pathlib import Path
from .base_publisher import BasePublisher, PublicationResult

class InstagramPublisher(BasePublisher):
    """Publisher pour Instagram (Graph API)"""
    
    # Limites Instagram
    MAX_IMAGE_SIZE_MB = 8
    MAX_VIDEO_SIZE_MB = 100
    SUPPORTED_IMAGE_FORMATS = ['.jpg', '.jpeg', '.png']
    SUPPORTED_VIDEO_FORMATS = ['.mp4', '.mov']
    
    def __init__(self):
        super().__init__("instagram")
        self._simulation_mode = os.getenv("UNIVERSAL_SOCIAL_SIMULATION", "true").lower() == "true"
    
    def validate_media(self, media_path: Path) -> bool:
        """Valide le média pour Instagram"""
        if not media_path.exists():
            self._safe_log(f"Fichier introuvable: {media_path}", "ERROR")
            return False
        
        ext = media_path.suffix.lower()
        size_mb = media_path.stat().st_size / (1024 * 1024)
        
        # Validation images
        if ext in self.SUPPORTED_IMAGE_FORMATS:
            if size_mb > self.MAX_IMAGE_SIZE_MB:
                self._safe_log(f"Image trop volumineuse: {size_mb:.1f}MB (max {self.MAX_IMAGE_SIZE_MB}MB)", "ERROR")
                return False
            return True
        
        # Validation vidéos
        if ext in self.SUPPORTED_VIDEO_FORMATS:
            if size_mb > self.MAX_VIDEO_SIZE_MB:
                self._safe_log(f"Vidéo trop volumineuse: {size_mb:.1f}MB (max {self.MAX_VIDEO_SIZE_MB}MB)", "ERROR")
                return False
            return True
        
        self._safe_log(f"Format non supporté: {ext}", "ERROR")
        return False
    
    def publish(self, access_token: str, media_path: Path, caption: str,
                **kwargs) -> PublicationResult:
        """
        Publie sur Instagram
        
        Mode simulation: retourne succès sans appel API réel
        Mode production: utilise Instagram Graph API
        """
        # Validation
        if not self.validate_media(media_path):
            return PublicationResult(
                success=False,
                platform="instagram",
                error="Media validation failed"
            )
        
        # Mode simulation
        if self._simulation_mode:
            self._safe_log("Mode SIMULATION activé - Pas d'appel API réel", "INFO")
            return PublicationResult(
                success=True,
                platform="instagram",
                post_id=f"sim_ig_{hash(str(media_path))}",
                url=f"https://instagram.com/p/sim_{hash(caption)}",
                metadata={"simulation": True, "media": str(media_path)}
            )
        
        # Mode production (API réelle)
        try:
            import requests
            
            # Étape 1: Upload média
            is_video = media_path.suffix.lower() in self.SUPPORTED_VIDEO_FORMATS
            
            if is_video:
                # Upload vidéo
                self._safe_log("Upload vidéo Instagram (API réelle)", "INFO")
                # TODO: Implémenter upload vidéo Instagram
                return PublicationResult(
                    success=False,
                    platform="instagram",
                    error="Video upload not yet implemented"
                )
            else:
                # Upload image
                self._safe_log("Upload image Instagram (API réelle)", "INFO")
                
                # Instagram Graph API: POST /{ig-user-id}/media
                api_url = "https://graph.facebook.com/v18.0/me/media"
                
                with open(media_path, 'rb') as f:
                    files = {'file': f}
                    data = {
                        'caption': caption,
                        'access_token': access_token
                    }
                    
                    response = requests.post(api_url, files=files, data=data, timeout=30)
                
                if response.status_code == 200:
                    result = response.json()
                    post_id = result.get('id')
                    
                    return PublicationResult(
                        success=True,
                        platform="instagram",
                        post_id=post_id,
                        url=f"https://instagram.com/p/{post_id}",
                        metadata=result
                    )
                else:
                    return PublicationResult(
                        success=False,
                        platform="instagram",
                        error=f"API error: {response.status_code} - {response.text}"
                    )
        
        except Exception as e:
            self._safe_log(f"Erreur publication: {e}", "ERROR")
            return PublicationResult(
                success=False,
                platform="instagram",
                error=str(e)
            )
