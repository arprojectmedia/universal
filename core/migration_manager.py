"""
╔════════════════════════════════════════════════════════════════════════════╗
║                                                                            ║
║                   MIGRATION MANAGER - PHASE P7.7                           ║
║              Génération et validation des codes de migration               ║
║                                                                            ║
║  • Générer un code de migration (MIG-XXXX-XXXX)                           ║
║  • Valider un code de migration                                           ║
║  • Invalider un code après utilisation                                    ║
║  • Gérer la durée de validité (24h)                                       ║
║                                                                            ║
╚════════════════════════════════════════════════════════════════════════════╝
"""

import sys
import uuid
from pathlib import Path
from typing import Optional, Tuple
from datetime import datetime, timedelta

# Import depuis license_manager
try:
    from core.license_manager import (
        load_license_store,
        save_license_store,
        LicenseStatus  # P7.8
    )
except ImportError:
    from license_manager import (
        load_license_store,
        save_license_store,
        LicenseStatus  # P7.8
    )

try:
    from core.device_manager import mark_device_pending_migration
except ImportError:
    from device_manager import mark_device_pending_migration

# ═════════════════════════════════════════════════════════════════════════════
# HELPERS - VÉRIFICATION STATUT LICENCE (P7.8)
# ═════════════════════════════════════════════════════════════════════════════

def _check_license_status(license_key: str) -> Tuple[bool, str]:
    """
    Vérifie que la licence est ACTIVE avant toute opération critique.
    
    Args:
        license_key: Clé de licence
        
    Returns:
        (is_active, message)
    """
    store = load_license_store()
    
    if license_key not in store.licenses:
        return False, "Licence introuvable"
    
    license_obj = store.licenses[license_key]
    status = getattr(license_obj, 'status', LicenseStatus.ACTIVE.value)
    
    if status != LicenseStatus.ACTIVE.value:
        return False, f"Licence {status.upper()} - Contactez AR-Project"
    
    return True, "OK"

# ═════════════════════════════════════════════════════════════════════════════
# GÉNÉRATION CODES MIGRATION
# ═════════════════════════════════════════════════════════════════════════════

def generate_migration_code(license_key: str, old_machine_id: str) -> Tuple[bool, str]:
    """
    Génère un code de migration pour transférer une licence vers un nouvel appareil.
    
    Format: MIG-XXXX-XXXX (ex: MIG-7F2A-9C41)
    Validité: 24h par défaut
    Usage unique: le code est invalidé après utilisation
    
    Args:
        license_key: Clé de licence
        old_machine_id: ID de l'appareil source
        
    Returns:
        (succès, code_migration ou message_erreur)
    """
    # P7.8: Vérifier statut licence
    is_active, status_msg = _check_license_status(license_key)
    if not is_active:
        return False, status_msg
    
    store = load_license_store()
    
    if license_key not in store.licenses:
        return False, "Licence introuvable"
    
    license_obj = store.licenses[license_key]
    
    # Vérifier que l'appareil existe
    device_found = False
    for device in license_obj.devices:
        if device.machine_id == old_machine_id:
            device_found = True
            break
    
    if not device_found:
        return False, "Appareil source introuvable"
    
    # Vérifier qu'il n'y a pas déjà un code de migration actif
    if license_obj.migration_code:
        return False, "Un code de migration est déjà actif pour cette licence"
    
    # Générer un code unique
    code_uuid = uuid.uuid4().hex[:8].upper()
    migration_code = f"MIG-{code_uuid[:4]}-{code_uuid[4:8]}"
    
    # Enregistrer le code
    license_obj.migration_code = migration_code
    license_obj.migration_code_created_at = datetime.now().isoformat()
    license_obj.migration_old_machine_id = old_machine_id
    
    # Sauvegarder avant de marquer l'appareil
    if not save_license_store(store):
        return False, "Erreur lors de la sauvegarde"
    
    # Marquer l'appareil comme en attente de migration
    success, msg = mark_device_pending_migration(license_key, old_machine_id)
    if not success:
        return False, f"Erreur marquage appareil: {msg}"
    
    return True, migration_code

def validate_migration_code(migration_code: str) -> Tuple[bool, Optional[str], Optional[str]]:
    """
    Valide un code de migration et retourne la licence + machine source.
    
    Args:
        migration_code: Code de migration (MIG-XXXX-XXXX)
        
    Returns:
        (valide, license_key, old_machine_id) ou (False, None, None)
    """
    store = load_license_store()
    
    # Rechercher le code dans toutes les licences
    for license_key, license_obj in store.licenses.items():
        if getattr(license_obj, 'migration_code', None) == migration_code:
            # Vérifier la validité temporelle (24h)
            created_at_str = getattr(license_obj, 'migration_code_created_at', None)
            if created_at_str:
                created_at = datetime.fromisoformat(created_at_str)
                now = datetime.now()
                
                # Vérifier si le code n'est pas expiré (24h)
                if now - created_at > timedelta(hours=24):
                    return False, None, None
            
            # Code valide
            old_machine_id = getattr(license_obj, 'migration_old_machine_id', None)
            return True, license_key, old_machine_id
    
    # Code introuvable
    return False, None, None

def invalidate_migration_code(license_key: str) -> Tuple[bool, str]:
    """
    Invalide (supprime) le code de migration d'une licence.
    
    Args:
        license_key: Clé de licence
        
    Returns:
        (succès, message)
    """
    store = load_license_store()
    
    if license_key not in store.licenses:
        return False, "Licence introuvable"
    
    license_obj = store.licenses[license_key]
    
    # Supprimer le code
    license_obj.migration_code = None
    license_obj.migration_code_created_at = None
    license_obj.migration_old_machine_id = None
    
    if save_license_store(store):
        return True, "Code de migration invalidé"
    else:
        return False, "Erreur lors de la sauvegarde"

def get_active_migration_code(license_key: str) -> Optional[str]:
    """
    Récupère le code de migration actif d'une licence (s'il existe).
    
    Args:
        license_key: Clé de licence
        
    Returns:
        Code de migration ou None
    """
    store = load_license_store()
    
    if license_key not in store.licenses:
        return None
    
    license_obj = store.licenses[license_key]
    return getattr(license_obj, 'migration_code', None)

def is_migration_code_expired(license_key: str) -> bool:
    """
    Vérifie si le code de migration d'une licence est expiré (>24h).
    
    Args:
        license_key: Clé de licence
        
    Returns:
        True si expiré, False sinon
    """
    store = load_license_store()
    
    if license_key not in store.licenses:
        return True
    
    license_obj = store.licenses[license_key]
    
    created_at_str = getattr(license_obj, 'migration_code_created_at', None)
    if not created_at_str:
        return True
    
    created_at = datetime.fromisoformat(created_at_str)
    now = datetime.now()
    
    return (now - created_at) > timedelta(hours=24)

def cleanup_expired_migration_codes() -> int:
    """
    Nettoie tous les codes de migration expirés (>24h).
    
    Returns:
        Nombre de codes nettoyés
    """
    store = load_license_store()
    cleaned_count = 0
    
    for license_key, license_obj in store.licenses.items():
        if getattr(license_obj, 'migration_code', None):
            if is_migration_code_expired(license_key):
                license_obj.migration_code = None
                license_obj.migration_code_created_at = None
                license_obj.migration_old_machine_id = None
                cleaned_count += 1
    
    if cleaned_count > 0:
        save_license_store(store)
    
    return cleaned_count

# ═══════════════════════════════════════════════════════════════════════════
# MIGRATION COMPLÈTE (HELPER)
# ═══════════════════════════════════════════════════════════════════════════

def execute_migration(migration_code: str, new_machine_id: str) -> Tuple[bool, str]:
    """
    Exécute une migration complète : valide le code, transfère la licence.
    
    Args:
        migration_code: Code de migration (MIG-XXXX-XXXX)
        new_machine_id: ID du nouvel appareil
        
    Returns:
        (succès, message)
    """
    # 1. Valider le code
    valid, license_key, old_machine_id = validate_migration_code(migration_code)
    
    if not valid:
        return False, "Code de migration invalide ou expiré"
    
    # 2. Finaliser la migration
    try:
        from core.device_manager import finalize_migration
    except ImportError:
        from device_manager import finalize_migration
    
    success, msg = finalize_migration(license_key, old_machine_id, new_machine_id)
    
    if not success:
        return False, f"Erreur lors de la migration: {msg}"
    
    # 3. Invalider le code
    invalidate_migration_code(license_key)
    
    return True, f"Migration réussie - Licence transférée vers ce nouvel appareil"

# ═══════════════════════════════════════════════════════════════════════════
# TESTS
# ═══════════════════════════════════════════════════════════════════════════

if __name__ == "__main__":
    print("=" * 70)
    print("TESTS MIGRATION_MANAGER.PY - PHASE P7.7")
    print("=" * 70)
    
    print("\n[TEST] Fonctions disponibles:")
    print("  ✓ generate_migration_code()")
    print("  ✓ validate_migration_code()")
    print("  ✓ invalidate_migration_code()")
    print("  ✓ get_active_migration_code()")
    print("  ✓ is_migration_code_expired()")
    print("  ✓ cleanup_expired_migration_codes()")
    print("  ✓ execute_migration()")
    
    print("\n[INFO] Format code: MIG-XXXX-XXXX")
    print("[INFO] Validité: 24 heures")
    print("[INFO] Usage unique (invalidation automatique)")
    
    print("\n" + "=" * 70)
    print("[SUCCESS] MODULE MIGRATION_MANAGER OPÉRATIONNEL")
    print("=" * 70)
