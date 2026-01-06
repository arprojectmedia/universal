"""
╔═══════════════════════════════════════════════════════════════════════════╗
║                                                                           ║
║                 YOUTUBE PUBLISHER - Publication YouTube                    ║
║                          YouTube Data API v3                               ║
║                                                                           ║
╚═══════════════════════════════════════════════════════════════════════════╝
"""

import os
from pathlib import Path
from .base_publisher import BasePublisher, PublicationResult

class YouTubePublisher(BasePublisher):
    """Publisher pour YouTube (Data API v3)"""
    
    MAX_VIDEO_SIZE_MB = 256000  # 256 GB (limite très élevée)
    SUPPORTED_VIDEO_FORMATS = ['.mp4', '.mov', '.avi', '.wmv', '.flv', '.webm']
    
    def __init__(self):
        super().__init__("youtube")
        self._simulation_mode = os.getenv("UNIVERSAL_SOCIAL_SIMULATION", "true").lower() == "true"
    
    def validate_media(self, media_path: Path) -> bool:
        """Valide le média pour YouTube (vidéo uniquement)"""
        if not media_path.exists():
            return False
        
        ext = media_path.suffix.lower()
        if ext not in self.SUPPORTED_VIDEO_FORMATS:
            self._safe_log(f"Format non supporté pour YouTube: {ext}", "ERROR")
            return False
        
        size_mb = media_path.stat().st_size / (1024 * 1024)
        if size_mb > self.MAX_VIDEO_SIZE_MB:
            self._safe_log(f"Vidéo trop volumineuse: {size_mb:.1f}MB", "ERROR")
            return False
        
        return True
    
    def publish(self, access_token: str, media_path: Path, caption: str,
                title: str = None, **kwargs) -> PublicationResult:
        """
        Publie sur YouTube
        
        Args:
            access_token: OAuth token
            media_path: Chemin de la vidéo
            caption: Description de la vidéo
            title: Titre (requis pour YouTube)
        """
        if not self.validate_media(media_path):
            return PublicationResult(
                success=False,
                platform="youtube",
                error="Media validation failed"
            )
        
        if not title:
            title = caption[:100]  # Titre par défaut depuis caption
        
        # Mode simulation
        if self._simulation_mode:
            self._safe_log("Mode SIMULATION activé", "INFO")
            return PublicationResult(
                success=True,
                platform="youtube",
                post_id=f"sim_yt_{hash(str(media_path))}",
                url=f"https://youtube.com/watch?v=sim_{hash(caption)}",
                metadata={"simulation": True, "title": title}
            )
        
        # Mode production (API réelle)
        try:
            # YouTube Data API v3 nécessite google-api-python-client
            from googleapiclient.discovery import build
            from googleapiclient.http import MediaFileUpload
            
            # Créer service YouTube
            youtube = build('youtube', 'v3', credentials=access_token)
            
            # Préparer metadata vidéo
            body = {
                'snippet': {
                    'title': title,
                    'description': caption,
                    'categoryId': '22'  # People & Blogs par défaut
                },
                'status': {
                    'privacyStatus': 'private'  # private/public/unlisted
                }
            }
            
            # Upload vidéo
            media = MediaFileUpload(
                str(media_path),
                chunksize=-1,
                resumable=True
            )
            
            request = youtube.videos().insert(
                part='snippet,status',
                body=body,
                media_body=media
            )
            
            response = request.execute()
            
            video_id = response.get('id')
            
            return PublicationResult(
                success=True,
                platform="youtube",
                post_id=video_id,
                url=f"https://youtube.com/watch?v={video_id}",
                metadata=response
            )
        
        except Exception as e:
            self._safe_log(f"Erreur publication YouTube: {e}", "ERROR")
            return PublicationResult(
                success=False,
                platform="youtube",
                error=str(e)
            )
