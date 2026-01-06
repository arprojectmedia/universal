"""
Platforms - Publishers pour chaque réseau social

Ce module contient les implémentations spécifiques pour chaque plateforme:
- Instagram (Graph API)
- Facebook (Graph API)
- TikTok (Creator API)
- YouTube (Data API v3)
"""

from .base_publisher import BasePublisher, PublicationResult
from .instagram_publisher import InstagramPublisher
from .facebook_publisher import FacebookPublisher
from .tiktok_publisher import TikTokPublisher
from .youtube_publisher import YouTubePublisher

__all__ = [
    'BasePublisher',
    'PublicationResult',
    'InstagramPublisher',
    'FacebookPublisher',
    'TikTokPublisher',
    'YouTubePublisher',
]
