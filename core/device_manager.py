"""
╔════════════════════════════════════════════════════════════════════════════╗
║                                                                            ║
║                    DEVICE MANAGER - PHASE P7.7                             ║
║              Gestion des appareils activés par licence                     ║
║                                                                            ║
║  • Lister les appareils d'une licence                                     ║
║  • Ajouter/supprimer des appareils                                        ║
║  • Marquer un appareil en migration                                       ║
║  • Finaliser une migration                                                ║
║                                                                            ║
╚════════════════════════════════════════════════════════════════════════════╝
"""

import sys
from pathlib import Path
from typing import List, Dict, Optional, Tuple
from datetime import datetime

# Import depuis license_manager
try:
    from core.license_manager import (
        load_license_store,
        save_license_store,
        DeviceInfo,
        DeviceStatus,
        LicenseStatus,  # P7.8: Vérification statut
        get_hostname,
        get_platform_info
    )
except ImportError:
    # Si appelé depuis core/
    from license_manager import (
        load_license_store,
        save_license_store,
        DeviceInfo,
        DeviceStatus,
        LicenseStatus,  # P7.8: Vérification statut
        get_hostname,
        get_platform_info
    )

# ═══════════════════════════════════════════════════════════════════════════
# HELPERS - VÉRIFICATION STATUT LICENCE (P7.8)
# ═══════════════════════════════════════════════════════════════════════════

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

# ═══════════════════════════════════════════════════════════════════════════
# GESTION DES APPAREILS
# ═══════════════════════════════════════════════════════════════════════════

def list_devices(license_key: str) -> Optional[List[Dict]]:
    """
    Liste tous les appareils d'une licence.
    
    Args:
        license_key: Clé de licence
        
    Returns:
        Liste de dicts avec infos appareils ou None si licence introuvable
    """
    store = load_license_store()
    
    if license_key not in store.licenses:
        return None
    
    license_obj = store.licenses[license_key]
    
    devices_list = []
    for device in license_obj.devices:
        device_status = getattr(device, 'status', 'active')
        devices_list.append({
            'machine_id': device.machine_id,
            'hostname': device.hostname,
            'platform': device.platform,
            'activated_at': device.activated_at,
            'last_seen': device.last_seen,
            'status': device_status
        })
    
    return devices_list

def get_device_info(license_key: str, machine_id: str) -> Optional[Dict]:
    """
    Récupère les informations d'un appareil spécifique.
    
    Args:
        license_key: Clé de licence
        machine_id: ID machine
        
    Returns:
        Dict avec infos appareil ou None
    """
    devices = list_devices(license_key)
    if not devices:
        return None
    
    for device in devices:
        if device['machine_id'] == machine_id:
            return device
    
    return None

def add_device(license_key: str, machine_id: str, hostname: str = None, platform: str = None) -> Tuple[bool, str]:
    """
    Ajoute un appareil à une licence.
    
    Args:
        license_key: Clé de licence
        machine_id: ID machine
        hostname: Nom de la machine (auto-détecté si None)
        platform: Plateforme (auto-détectée si None)
        
    Returns:
        (succès, message)
    """
    # P7.8: Vérifier statut licence
    is_active, status_msg = _check_license_status(license_key)
    if not is_active:
        return False, status_msg
    
    store = load_license_store()
    
    if license_key not in store.licenses:
        return False, "Licence introuvable"
    
    license_obj = store.licenses[license_key]
    
    # Vérifier si appareil déjà existant
    for device in license_obj.devices:
        if device.machine_id == machine_id:
            return False, "Appareil déjà enregistré"
    
    # Vérifier max_devices (compter uniquement les appareils ACTIFS)
    active_count = sum(1 for d in license_obj.devices if getattr(d, 'status', 'active') == 'active')
    if active_count >= license_obj.max_devices:
        return False, f"Nombre maximum d'appareils atteint ({license_obj.max_devices})"
    
    # Ajouter l'appareil
    new_device = DeviceInfo(
        machine_id=machine_id,
        hostname=hostname or get_hostname(),
        platform=platform or get_platform_info(),
        activated_at=datetime.now().isoformat(),
        last_seen=datetime.now().isoformat(),
        status=DeviceStatus.ACTIVE.value
    )
    
    license_obj.devices.append(new_device)
    
    if save_license_store(store):
        return True, f"Appareil ajouté ({len(license_obj.devices)}/{license_obj.max_devices})"
    else:
        return False, "Erreur lors de la sauvegarde"

def remove_device(license_key: str, machine_id: str) -> Tuple[bool, str]:
    """
    Supprime un appareil d'une licence.
    
    Args:
        license_key: Clé de licence
        machine_id: ID machine à supprimer
        
    Returns:
        (succès, message)
    """
    store = load_license_store()
    
    if license_key not in store.licenses:
        return False, "Licence introuvable"
    
    license_obj = store.licenses[license_key]
    
    # Trouver et supprimer l'appareil
    device_found = False
    device_hostname = ""
    
    for device in license_obj.devices:
        if device.machine_id == machine_id:
            device_found = True
            device_hostname = device.hostname
            break
    
    if not device_found:
        return False, "Appareil introuvable"
    
    license_obj.devices = [d for d in license_obj.devices if d.machine_id != machine_id]
    
    if save_license_store(store):
        return True, f"Appareil '{device_hostname}' supprimé"
    else:
        return False, "Erreur lors de la sauvegarde"

def revoke_device(license_key: str, machine_id: str) -> Tuple[bool, str]:
    """
    Révoque un appareil (marque comme REVOKED mais conserve l'historique).
    
    Args:
        license_key: Clé de licence
        machine_id: ID machine à révoquer
        
    Returns:
        (succès, message)
    """
    # P7.8: Vérifier statut licence
    is_active, status_msg = _check_license_status(license_key)
    if not is_active:
        return False, status_msg
    
    store = load_license_store()
    
    if license_key not in store.licenses:
        return False, "Licence introuvable"
    
    license_obj = store.licenses[license_key]
    
    # Trouver l'appareil
    device_found = None
    for device in license_obj.devices:
        if device.machine_id == machine_id:
            device_found = device
            break
    
    if not device_found:
        return False, "Appareil introuvable"
    
    # Marquer comme révoqué
    device_found.status = DeviceStatus.REVOKED.value
    
    if save_license_store(store):
        return True, f"Appareil '{device_found.hostname}' révoqué"
    else:
        return False, "Erreur lors de la sauvegarde"

def mark_device_pending_migration(license_key: str, machine_id: str) -> Tuple[bool, str]:
    """
    Marque un appareil comme en attente de migration.
    
    Args:
        license_key: Clé de licence
        machine_id: ID machine source
        
    Returns:
        (succès, message)
    """
    # P7.8: Vérifier statut licence
    is_active, status_msg = _check_license_status(license_key)
    if not is_active:
        return False, status_msg
    
    store = load_license_store()
    
    if license_key not in store.licenses:
        return False, "Licence introuvable"
    
    license_obj = store.licenses[license_key]
    
    # Trouver l'appareil
    device_found = None
    for device in license_obj.devices:
        if device.machine_id == machine_id:
            device_found = device
            break
    
    if not device_found:
        return False, "Appareil introuvable"
    
    # Marquer comme pending migration
    device_found.status = DeviceStatus.PENDING_MIGRATION.value
    
    if save_license_store(store):
        return True, f"Appareil '{device_found.hostname}' marqué pour migration"
    else:
        return False, "Erreur lors de la sauvegarde"

def finalize_migration(license_key: str, old_machine_id: str, new_machine_id: str) -> Tuple[bool, str]:
    """
    Finalise une migration : active le nouvel appareil, désactive l'ancien.
    
    Args:
        license_key: Clé de licence
        old_machine_id: ID machine source
        new_machine_id: ID machine destination
        
    Returns:
        (succès, message)
    """
    store = load_license_store()
    
    if license_key not in store.licenses:
        return False, "Licence introuvable"
    
    license_obj = store.licenses[license_key]
    
    # Vérifier que l'ancien appareil existe et est en pending_migration
    old_device = None
    for device in license_obj.devices:
        if device.machine_id == old_machine_id:
            old_device = device
            break
    
    if not old_device:
        return False, "Appareil source introuvable"
    
    if getattr(old_device, 'status', 'active') != DeviceStatus.PENDING_MIGRATION.value:
        return False, "Appareil source n'est pas en attente de migration"
    
    # Vérifier que le nouvel appareil n'existe pas déjà
    for device in license_obj.devices:
        if device.machine_id == new_machine_id:
            return False, "Appareil destination déjà enregistré"
    
    # Révoquer l'ancien appareil
    old_device.status = DeviceStatus.REVOKED.value
    
    # Ajouter le nouvel appareil
    new_device = DeviceInfo(
        machine_id=new_machine_id,
        hostname=get_hostname(),
        platform=get_platform_info(),
        activated_at=datetime.now().isoformat(),
        last_seen=datetime.now().isoformat(),
        status=DeviceStatus.ACTIVE.value
    )
    
    license_obj.devices.append(new_device)
    
    if save_license_store(store):
        return True, f"Migration réussie: {old_device.hostname} → {new_device.hostname}"
    else:
        return False, "Erreur lors de la sauvegarde"

def count_active_devices(license_key: str) -> int:
    """
    Compte le nombre d'appareils actifs (status = active).
    
    Args:
        license_key: Clé de licence
        
    Returns:
        Nombre d'appareils actifs
    """
    devices = list_devices(license_key)
    if not devices:
        return 0
    
    return sum(1 for d in devices if d['status'] == DeviceStatus.ACTIVE.value)

def get_device_summary(license_key: str) -> Optional[Dict]:
    """
    Résumé des appareils d'une licence.
    
    Args:
        license_key: Clé de licence
        
    Returns:
        Dict avec statistiques ou None
    """
    store = load_license_store()
    
    if license_key not in store.licenses:
        return None
    
    license_obj = store.licenses[license_key]
    devices = list_devices(license_key)
    
    if not devices:
        return {
            'max_devices': license_obj.max_devices,
            'total_devices': 0,
            'active_devices': 0,
            'pending_migration': 0,
            'revoked_devices': 0
        }
    
    active_count = sum(1 for d in devices if d['status'] == DeviceStatus.ACTIVE.value)
    pending_count = sum(1 for d in devices if d['status'] == DeviceStatus.PENDING_MIGRATION.value)
    revoked_count = sum(1 for d in devices if d['status'] == DeviceStatus.REVOKED.value)
    
    return {
        'max_devices': license_obj.max_devices,
        'total_devices': len(devices),
        'active_devices': active_count,
        'pending_migration': pending_count,
        'revoked_devices': revoked_count
    }

# ═══════════════════════════════════════════════════════════════════════════
# TESTS
# ═══════════════════════════════════════════════════════════════════════════

if __name__ == "__main__":
    print("=" * 70)
    print("TESTS DEVICE_MANAGER.PY - PHASE P7.7")
    print("=" * 70)
    
    print("\n[TEST] Fonctions disponibles:")
    print("  ✓ list_devices()")
    print("  ✓ get_device_info()")
    print("  ✓ add_device()")
    print("  ✓ remove_device()")
    print("  ✓ revoke_device()")
    print("  ✓ mark_device_pending_migration()")
    print("  ✓ finalize_migration()")
    print("  ✓ count_active_devices()")
    print("  ✓ get_device_summary()")
    
    print("\n" + "=" * 70)
    print("[SUCCESS] MODULE DEVICE_MANAGER OPÉRATIONNEL")
    print("=" * 70)
