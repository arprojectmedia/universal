"""
╔════════════════════════════════════════════════════════════════════════════╗
║                                                                            ║
║                    LICENSE UTILS - UNIVERSAL PRO                           ║
║              Fonctions utilitaires partagées pour les licences             ║
║                                                                            ║
║  • Validation de clés de licence                                          ║
║  • Vérification de statut                                                 ║
║  • Logique métier réutilisable                                            ║
║                                                                            ║
╚════════════════════════════════════════════════════════════════════════════╝
"""

from typing import Dict, Optional, Tuple
from datetime import datetime
from core.license_manager import (
    load_license_store,
    License,
    LicenseStatus,
    ActivationResult
)

# ═══════════════════════════════════════════════════════════════════════════
# VALIDATION DE LICENCE
# ═══════════════════════════════════════════════════════════════════════════

def validate_license_key(license_key: str) -> Tuple[bool, str, Optional[License]]:
    """
    Valide une clé de licence et retourne son statut.
    
    Args:
        license_key: Clé de licence à valider
        
    Returns:
        Tuple (ok: bool, message: str, license_obj: Optional[License])
    """
    # Charger le store
    try:
        store = load_license_store()
    except Exception as e:
        return False, f"Erreur de chargement des licences: {str(e)}", None
    
    # Vérifier existence de la clé
    if license_key not in store.licenses:
        return False, "Clé de licence invalide ou introuvable", None
    
    license_obj = store.licenses[license_key]
    
    # Vérifier statut de la licence
    status = getattr(license_obj, 'status', 'active')
    
    if status == LicenseStatus.SUSPENDED.value:
        reason = getattr(license_obj, 'status_reason', 'Facture impayée')
        return False, f"Licence suspendue : {reason}", license_obj
    
    elif status == LicenseStatus.BLOCKED.value:
        reason = getattr(license_obj, 'status_reason', 'Compte bloqué')
        return False, f"Licence bloquée : {reason}", license_obj
    
    elif status == LicenseStatus.DELETED.value:
        return False, "Licence supprimée", license_obj
    
    # Vérifier expiration
    if license_obj.expires_at:
        try:
            expire_date = datetime.fromisoformat(license_obj.expires_at)
            if datetime.now() > expire_date:
                return False, f"Licence expirée le {expire_date.strftime('%d/%m/%Y')}", license_obj
        except Exception:
            pass  # Si format invalide, on ignore l'expiration
    
    # Licence valide
    return True, "Licence active", license_obj


def get_license_summary(license_obj: License) -> Dict:
    """
    Génère un résumé des informations de licence pour l'API client.
    
    Args:
        license_obj: Objet License
        
    Returns:
        Dict avec informations pertinentes
    """
    # Déterminer le mode (Supérieur/Prestige) selon le plan de facturation
    billing_plan = getattr(license_obj, 'billing_plan', '').lower()
    if 'prestige' in billing_plan:
        mode = "Prestige"
    elif 'superieur' in billing_plan or 'supérieur' in billing_plan:
        mode = "Supérieur"
    else:
        # Fallback: déterminer selon max_devices
        mode = "Prestige" if license_obj.max_devices >= 5 else "Supérieur"
    
    # Statut lisible
    status_map = {
        'active': 'active',
        'suspended': 'suspended',
        'blocked': 'blocked',
        'deleted': 'deleted',
        'expired': 'expired'
    }
    
    status = getattr(license_obj, 'status', 'active')
    
    # Vérifier expiration
    is_expired = False
    if license_obj.expires_at:
        try:
            expire_date = datetime.fromisoformat(license_obj.expires_at)
            if datetime.now() > expire_date:
                is_expired = True
                status = 'expired'
        except Exception:
            pass
    
    return {
        "client_name": license_obj.client_name,
        "mode": mode,
        "status": status_map.get(status, status),
        "max_devices": license_obj.max_devices,
        "devices_used": len(license_obj.devices),
        "expires_at": license_obj.expires_at,
        "billing_plan": getattr(license_obj, 'billing_plan', ''),
        "billing_status": getattr(license_obj, 'billing_status', 'paid')
    }


# ═══════════════════════════════════════════════════════════════════════════
# VÉRIFICATION D'ACTIVATION CLIENT
# ═══════════════════════════════════════════════════════════════════════════

def check_license_for_client_activation(license_key: str) -> Dict:
    """
    Vérifie une licence pour l'activation côté client.
    Retourne un dictionnaire structuré pour l'API client.
    
    Args:
        license_key: Clé de licence à vérifier
        
    Returns:
        Dict avec structure {ok, status, message, mode, client_name, ...}
    """
    # Valider la clé
    ok, message, license_obj = validate_license_key(license_key)
    
    if not ok:
        # Licence invalide ou problème
        return {
            "ok": False,
            "status": "error",
            "message": message,
            "mode": None,
            "client_name": None
        }
    
    # Licence valide - générer le résumé
    summary = get_license_summary(license_obj)
    
    # Vérifier la limite d'appareils
    if summary["devices_used"] >= summary["max_devices"]:
        return {
            "ok": False,
            "status": "max_devices_reached",
            "message": f"Limite d'appareils atteinte ({summary['max_devices']} maximum). Gérez vos appareils depuis votre compte.",
            "mode": summary["mode"],
            "client_name": summary["client_name"]
        }
    
    # Tout est bon
    return {
        "ok": True,
        "status": "active",
        "message": f"✓ Licence active pour {summary['client_name']} - Mode {summary['mode']}",
        "mode": summary["mode"],
        "client_name": summary["client_name"],
        "max_devices": summary["max_devices"],
        "devices_used": summary["devices_used"],
        "billing_plan": summary["billing_plan"]
    }


# ═══════════════════════════════════════════════════════════════════════════
# RECHERCHE DE LICENCE
# ═══════════════════════════════════════════════════════════════════════════

def find_license_by_key(license_key: str) -> Optional[License]:
    """
    Recherche une licence par sa clé.
    
    Args:
        license_key: Clé de licence
        
    Returns:
        License object ou None si non trouvée
    """
    try:
        store = load_license_store()
        return store.licenses.get(license_key)
    except Exception:
        return None
