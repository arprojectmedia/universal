"""
╔═══════════════════════════════════════════════════════════════════════════╗
║                                                                           ║
║                FACEBOOK PUBLISHER - Publication Facebook                   ║
║                          Facebook Graph API                                ║
║                                                                           ║
╚═══════════════════════════════════════════════════════════════════════════╝
"""

import os
from pathlib import Path
from .base_publisher import BasePublisher, PublicationResult

class FacebookPublisher(BasePublisher):
    """Publisher pour Facebook (Graph API)"""
    
    MAX_IMAGE_SIZE_MB = 10
    MAX_VIDEO_SIZE_MB = 200
    SUPPORTED_IMAGE_FORMATS = ['.jpg', '.jpeg', '.png', '.gif']
    SUPPORTED_VIDEO_FORMATS = ['.mp4', '.mov', '.avi']
    
    def __init__(self):
        super().__init__("facebook")
        self._simulation_mode = os.getenv("UNIVERSAL_SOCIAL_SIMULATION", "true").lower() == "true"
    
    def validate_media(self, media_path: Path) -> bool:
        """Valide le média pour Facebook"""
        if not media_path.exists():
            return False
        
        ext = media_path.suffix.lower()
        size_mb = media_path.stat().st_size / (1024 * 1024)
        
        if ext in self.SUPPORTED_IMAGE_FORMATS:
            return size_mb <= self.MAX_IMAGE_SIZE_MB
        
        if ext in self.SUPPORTED_VIDEO_FORMATS:
            return size_mb <= self.MAX_VIDEO_SIZE_MB
        
        return False
    
    def publish(self, access_token: str, media_path: Path, caption: str,
                **kwargs) -> PublicationResult:
        """Publie sur Facebook"""
        if not self.validate_media(media_path):
            return PublicationResult(
                success=False,
                platform="facebook",
                error="Media validation failed"
            )
        
        # Mode simulation
        if self._simulation_mode:
            self._safe_log("Mode SIMULATION activé", "INFO")
            return PublicationResult(
                success=True,
                platform="facebook",
                post_id=f"sim_fb_{hash(str(media_path))}",
                url=f"https://facebook.com/posts/sim_{hash(caption)}",
                metadata={"simulation": True}
            )
        
        # Mode production (API réelle)
        try:
            import requests
            
            api_url = "https://graph.facebook.com/v18.0/me/photos"
            
            with open(media_path, 'rb') as f:
                files = {'source': f}
                data = {
                    'message': caption,
                    'access_token': access_token
                }
                
                response = requests.post(api_url, files=files, data=data, timeout=30)
            
            if response.status_code == 200:
                result = response.json()
                return PublicationResult(
                    success=True,
                    platform="facebook",
                    post_id=result.get('id') or result.get('post_id'),
                    metadata=result
                )
            else:
                return PublicationResult(
                    success=False,
                    platform="facebook",
                    error=f"API error: {response.status_code}"
                )
        
        except Exception as e:
            return PublicationResult(
                success=False,
                platform="facebook",
                error=str(e)
            )
