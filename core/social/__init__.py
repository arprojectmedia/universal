"""
╔═══════════════════════════════════════════════════════════════════════════╗
║                                                                           ║
║                    UNIVERSAL - SOCIAL PUBLICATION MODULE                  ║
║                       Phase P5 - Publication Sécurisée                    ║
║                                                                           ║
║  • Publication automatique ou manuelle (choix utilisateur)               ║
║  • Multi-clients et multi-réseaux (Instagram/Facebook/TikTok/YouTube)    ║
║  • Stockage sécurisé des tokens OAuth (SocialVault + AI Fortress)        ║
║  • File de publication avec retry logic et rate limiting                 ║
║  • Logs sécurisés (aucun secret en clair)                                ║
║  • Support multilingue (FR/EN/ZH/RU via i18n)                            ║
║                                                                           ║
╚═══════════════════════════════════════════════════════════════════════════╝
"""

__version__ = "1.0.0"
__author__ = "Universal Team"
__date__ = "2025-11-19"

# Imports principaux
from .social_vault import SocialVault, get_social_vault
from .social_bridge import SocialBridge, get_social_bridge
from .publication_queue import PublicationQueue, PublicationRequest, PublicationStatus, get_publication_queue
from .manual_scheduler import ManualScheduler, get_manual_scheduler

__all__ = [
    'SocialVault',
    'get_social_vault',
    'SocialBridge',
    'get_social_bridge',
    'PublicationQueue',
    'PublicationRequest',
    'PublicationStatus',
    'get_publication_queue',
    'ManualScheduler',
    'get_manual_scheduler',
]
