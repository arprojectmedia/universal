"""
╔═══════════════════════════════════════════════════════════════════════════╗
║                                                                           ║
║                 TIKTOK PUBLISHER - Publication TikTok                      ║
║                          TikTok Creator API                                ║
║                                                                           ║
╚═══════════════════════════════════════════════════════════════════════════╝
"""

import os
from pathlib import Path
from .base_publisher import BasePublisher, PublicationResult

class TikTokPublisher(BasePublisher):
    """Publisher pour TikTok (Creator API)"""
    
    MAX_VIDEO_SIZE_MB = 287
    MIN_VIDEO_DURATION_SEC = 3
    MAX_VIDEO_DURATION_SEC = 600  # 10 minutes
    SUPPORTED_VIDEO_FORMATS = ['.mp4', '.mov', '.webm']
    
    def __init__(self):
        super().__init__("tiktok")
        self._simulation_mode = os.getenv("UNIVERSAL_SOCIAL_SIMULATION", "true").lower() == "true"
    
    def validate_media(self, media_path: Path) -> bool:
        """Valide le média pour TikTok (vidéo uniquement)"""
        if not media_path.exists():
            return False
        
        ext = media_path.suffix.lower()
        if ext not in self.SUPPORTED_VIDEO_FORMATS:
            self._safe_log(f"Format non supporté pour TikTok: {ext}", "ERROR")
            return False
        
        size_mb = media_path.stat().st_size / (1024 * 1024)
        if size_mb > self.MAX_VIDEO_SIZE_MB:
            self._safe_log(f"Vidéo trop volumineuse: {size_mb:.1f}MB (max {self.MAX_VIDEO_SIZE_MB}MB)", "ERROR")
            return False
        
        return True
    
    def publish(self, access_token: str, media_path: Path, caption: str,
                **kwargs) -> PublicationResult:
        """Publie sur TikTok"""
        if not self.validate_media(media_path):
            return PublicationResult(
                success=False,
                platform="tiktok",
                error="Media validation failed"
            )
        
        # Mode simulation
        if self._simulation_mode:
            self._safe_log("Mode SIMULATION activé", "INFO")
            return PublicationResult(
                success=True,
                platform="tiktok",
                post_id=f"sim_tt_{hash(str(media_path))}",
                url=f"https://tiktok.com/@user/video/sim_{hash(caption)}",
                metadata={"simulation": True}
            )
        
        # Mode production (API réelle)
        try:
            import requests
            
            # TikTok Creator API: POST /share/video/upload/
            api_url = "https://open-api.tiktok.com/share/video/upload/"
            
            headers = {
                'Authorization': f'Bearer {access_token}',
                'Content-Type': 'video/mp4'
            }
            
            with open(media_path, 'rb') as f:
                video_data = f.read()
            
            data = {
                'video': video_data,
                'post_info': {
                    'title': caption[:150],  # TikTok max 150 chars
                    'privacy_level': 'SELF_ONLY',  # ou PUBLIC_TO_EVERYONE
                    'disable_duet': False,
                    'disable_comment': False,
                    'disable_stitch': False
                }
            }
            
            response = requests.post(api_url, headers=headers, json=data, timeout=60)
            
            if response.status_code == 200:
                result = response.json()
                return PublicationResult(
                    success=True,
                    platform="tiktok",
                    post_id=result.get('share_id'),
                    metadata=result
                )
            else:
                return PublicationResult(
                    success=False,
                    platform="tiktok",
                    error=f"API error: {response.status_code}"
                )
        
        except Exception as e:
            return PublicationResult(
                success=False,
                platform="tiktok",
                error=str(e)
            )
