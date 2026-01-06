"""
╔════════════════════════════════════════════════════════════════════════════╗
║                                                                            ║
║                LICENSE STATUS MANAGER - PHASE P7.6                         ║
║              Gestion des statuts de licence (ACTIVE/SUSPENDED/etc)         ║
║                                                                            ║
║  • Suspendre une licence temporairement                                   ║
║  • Bloquer une licence définitivement                                     ║
║  • Supprimer une licence                                                  ║
║  • Réactiver une licence                                                  ║
║                                                                            ║
╚════════════════════════════════════════════════════════════════════════════╝
"""

import sys
from pathlib import Path
from typing import Tuple
from datetime import datetime

# Import depuis license_manager
try:
    from core.license_manager import (
        load_license_store,
        save_license_store,
        LicenseStatus
    )
except ImportError:
    from license_manager import (
        load_license_store,
        save_license_store,
        LicenseStatus
    )

# ═══════════════════════════════════════════════════════════════════════════
# GESTION STATUT LICENCE
# ═══════════════════════════════════════════════════════════════════════════

def suspend_license(license_key: str, reason: str = "") -> Tuple[bool, str]:
    """
    Suspend temporairement une licence.
    
    Args:
        license_key: Clé de licence
        reason: Raison de la suspension
        
    Returns:
        (succès, message)
    """
    store = load_license_store()
    
    if license_key not in store.licenses:
        return False, "Licence introuvable"
    
    license_obj = store.licenses[license_key]
    
    # Mettre à jour le statut
    license_obj.status = LicenseStatus.SUSPENDED.value
    license_obj.status_reason = reason or "Suspension administrative"
    license_obj.status_changed_at = datetime.now().isoformat()
    
    if save_license_store(store):
        return True, f"Licence suspendue: {license_obj.client_name}"
    else:
        return False, "Erreur lors de la sauvegarde"

def block_license(license_key: str, reason: str = "") -> Tuple[bool, str]:
    """
    Bloque définitivement une licence.
    
    Args:
        license_key: Clé de licence
        reason: Raison du blocage
        
    Returns:
        (succès, message)
    """
    store = load_license_store()
    
    if license_key not in store.licenses:
        return False, "Licence introuvable"
    
    license_obj = store.licenses[license_key]
    
    # Mettre à jour le statut
    license_obj.status = LicenseStatus.BLOCKED.value
    license_obj.status_reason = reason or "Blocage administratif"
    license_obj.status_changed_at = datetime.now().isoformat()
    
    if save_license_store(store):
        return True, f"Licence bloquée: {license_obj.client_name}"
    else:
        return False, "Erreur lors de la sauvegarde"

def delete_license(license_key: str, reason: str = "") -> Tuple[bool, str]:
    """
    Marque une licence comme supprimée (soft delete).
    
    Args:
        license_key: Clé de licence
        reason: Raison de la suppression
        
    Returns:
        (succès, message)
    """
    store = load_license_store()
    
    if license_key not in store.licenses:
        return False, "Licence introuvable"
    
    license_obj = store.licenses[license_key]
    
    # Mettre à jour le statut
    license_obj.status = LicenseStatus.DELETED.value
    license_obj.status_reason = reason or "Licence supprimée"
    license_obj.status_changed_at = datetime.now().isoformat()
    
    if save_license_store(store):
        return True, f"Licence supprimée: {license_obj.client_name}"
    else:
        return False, "Erreur lors de la sauvegarde"

def reactivate_license(license_key: str) -> Tuple[bool, str]:
    """
    Réactive une licence suspendue ou bloquée.
    
    Args:
        license_key: Clé de licence
        
    Returns:
        (succès, message)
    """
    store = load_license_store()
    
    if license_key not in store.licenses:
        return False, "Licence introuvable"
    
    license_obj = store.licenses[license_key]
    
    # Vérifier que la licence peut être réactivée
    if license_obj.status == LicenseStatus.DELETED.value:
        return False, "Impossible de réactiver une licence supprimée"
    
    # Mettre à jour le statut
    license_obj.status = LicenseStatus.ACTIVE.value
    license_obj.status_reason = "Réactivation"
    license_obj.status_changed_at = datetime.now().isoformat()
    
    if save_license_store(store):
        return True, f"Licence réactivée: {license_obj.client_name}"
    else:
        return False, "Erreur lors de la sauvegarde"

def get_license_status(license_key: str) -> Tuple[bool, str, str]:
    """
    Récupère le statut d'une licence.
    
    Args:
        license_key: Clé de licence
        
    Returns:
        (trouvée, statut, raison)
    """
    store = load_license_store()
    
    if license_key not in store.licenses:
        return False, "", ""
    
    license_obj = store.licenses[license_key]
    status = getattr(license_obj, 'status', LicenseStatus.ACTIVE.value)
    reason = getattr(license_obj, 'status_reason', "")
    
    return True, status, reason

# ═══════════════════════════════════════════════════════════════════════════
# MAIN (pour test standalone)
# ═══════════════════════════════════════════════════════════════════════════

if __name__ == "__main__":
    print("License Status Manager - Phase P7.6")
    print("Utilisez license_admin.py pour gérer les statuts de licences")
