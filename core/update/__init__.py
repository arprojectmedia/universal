"""
╔═══════════════════════════════════════════════════════════════════════════╗
║                                                                           ║
║                    UNIVERSAL AUTO-UPDATE SYSTEM (P8.1)                    ║
║             Système de mise à jour automatique sécurisé                   ║
║                                                                           ║
║  • Vérification version au démarrage                                     ║
║  • Téléchargement sécurisé (checksum + signature)                        ║
║  • Installation sans perte de données                                    ║
║  • Protection mode développeur                                           ║
║  • Compatible Windows/macOS (EXE/PKG)                                    ║
║                                                                           ║
╚═══════════════════════════════════════════════════════════════════════════╝
"""

from .auto_update import (
    check_for_update,
    download_update,
    verify_signature,
    apply_update,
    run_auto_update_workflow,
    get_current_version,
    get_server_version,
    compare_versions,
    is_developer_mode,
    UpdateStatus
)

__all__ = [
    'check_for_update',
    'download_update',
    'verify_signature',
    'apply_update',
    'run_auto_update_workflow',
    'get_current_version',
    'get_server_version',
    'compare_versions',
    'is_developer_mode',
    'UpdateStatus'
]

__version__ = "8.1.0"
__phase__ = "P8.1"
