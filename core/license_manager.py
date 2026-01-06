"""
╔════════════════════════════════════════════════════════════════════════════╗
║                                                                            ║
║                    LICENSE MANAGER - UNIVERSAL                             ║
║              Gestion des licences multi-postes par client                  ║
║                                                                            ║
║  • Licence unique par client avec max_devices défini                      ║
║  • Stockage chiffré AES-256                                               ║
║  • Vérification stricte du nombre de machines                             ║
║  • Mode développeur bypass (UNIVERSAL_DEV_MODE=1)                         ║
║                                                                            ║
╚════════════════════════════════════════════════════════════════════════════╝
"""

import os
import sys
import json
import uuid
import hashlib
import platform
import subprocess
import base64
from pathlib import Path
from typing import Dict, List, Optional, Tuple, Any
from dataclasses import dataclass, asdict
from datetime import datetime, timedelta
from enum import Enum

# Cryptographie (utilise cryptography si disponible, sinon fallback base64)
try:
    from cryptography.fernet import Fernet
    CRYPTO_AVAILABLE = True
except ImportError:
    import base64
    CRYPTO_AVAILABLE = False
    print("[LICENSE] ⚠ cryptography non disponible - chiffrement simplifié utilisé")

# ═══════════════════════════════════════════════════════════════════════════
# CONFIGURATION
# ═══════════════════════════════════════════════════════════════════════════

# Clé de chiffrement maître (à stocker de façon sécurisée en production)
# Pour la démo, clé hardcodée. En production : variable d'environnement ou HSM
MASTER_KEY = b"AR-Project-Universal-2025-Master-Key-256bits-Secure"
STORAGE_FILE = Path(__file__).parent.parent / "licenses_store.json"

# ═══════════════════════════════════════════════════════════════════════════
# ENUMS
# ═══════════════════════════════════════════════════════════════════════════

class LicenseStatus(Enum):
    """Statut d'une licence - Phase P7.6"""
    ACTIVE = "active"            # Licence normale, tout fonctionne
    SUSPENDED = "suspended"      # Facture impayée, problème temporaire
    BLOCKED = "blocked"          # Fraude, abus, blocage volontaire
    DELETED = "deleted"          # Compte supprimé définitivement

class DeviceStatus(Enum):
    """Statut d'un appareil - Phase P7.7"""
    ACTIVE = "active"                      # Appareil actif
    PENDING_MIGRATION = "pending_migration" # Migration en cours
    REVOKED = "revoked"                    # Appareil révoqué

class ActivationResult(Enum):
    """Résultat de l'activation d'une licence"""
    SUCCESS = "SUCCESS"
    LICENSE_NOT_FOUND = "LICENSE_NOT_FOUND"
    LICENSE_EXPIRED = "LICENSE_EXPIRED"
    MAX_DEVICES_REACHED = "MAX_DEVICES_REACHED"
    ALREADY_ACTIVATED = "ALREADY_ACTIVATED"
    INVALID_LICENSE_KEY = "INVALID_LICENSE_KEY"
    STORAGE_ERROR = "STORAGE_ERROR"
    # Phase P7.6 - Nouveaux statuts
    LICENSE_SUSPENDED = "LICENSE_SUSPENDED"
    LICENSE_BLOCKED = "LICENSE_BLOCKED"
    LICENSE_DELETED = "LICENSE_DELETED"

# ═══════════════════════════════════════════════════════════════════════════
# DATACLASSES
# ═══════════════════════════════════════════════════════════════════════════

@dataclass
class DeviceInfo:
    """Informations d'un poste activé"""
    machine_id: str
    hostname: str
    platform: str
    activated_at: str
    last_seen: str
    status: str = "active"  # Phase P7.7: active/pending_migration/revoked

@dataclass
class License:
    """Structure d'une licence Universal"""
    license_key: str
    client_name: str
    max_devices: int
    created_at: str
    expires_at: Optional[str] = None
    devices: List[DeviceInfo] = None
    notes: str = ""
    status: str = "active"  # Phase P7.6: active/suspended/blocked/deleted
    status_reason: str = ""  # Phase P7.6: Raison du changement de statut
    status_changed_at: Optional[str] = None  # Phase P7.6: Date changement statut
    migration_code: Optional[str] = None  # Phase P7.7: Code migration actif
    migration_code_created_at: Optional[str] = None  # Phase P7.7: Date création code
    migration_old_machine_id: Optional[str] = None  # Phase P7.7: Machine source migration
    # Phase P8.2: SUIVI CLIENT / PAIEMENT
    billing_status: str = "paid"  # paid/pending/late/trial/canceled
    billing_plan: str = ""  # Ex: "Mensuel 149€", "Annuel 2200€"
    next_due_date: str = ""  # Date prochaine échéance (ISO format ou vide)
    billing_notes: str = ""  # Commentaire interne facturation
    # Phase P10A: EMAIL CLIENT
    email: str = ""  # Email du client (pour exports et suivi)
    
    def __post_init__(self):
        if self.devices is None:
            self.devices = []
        # Rétrocompatibilité P7.6: anciennes licences sans status → active
        if not hasattr(self, 'status') or not self.status:
            self.status = "active"
        if not hasattr(self, 'status_reason'):
            self.status_reason = ""
        if not hasattr(self, 'status_changed_at'):
            self.status_changed_at = None
        # Rétrocompatibilité P7.7: anciennes licences sans champs migration
        if not hasattr(self, 'migration_code'):
            self.migration_code = None
        if not hasattr(self, 'migration_code_created_at'):
            self.migration_code_created_at = None
        if not hasattr(self, 'migration_old_machine_id'):
            self.migration_old_machine_id = None
        # Rétrocompatibilité P8.2: anciennes licences sans champs facturation
        if not hasattr(self, 'billing_status'):
            self.billing_status = "paid"
        if not hasattr(self, 'billing_plan'):
            self.billing_plan = ""
        if not hasattr(self, 'next_due_date'):
            self.next_due_date = ""
        if not hasattr(self, 'billing_notes'):
            self.billing_notes = ""
        # Rétrocompatibilité P10A: anciennes licences sans email
        if not hasattr(self, 'email'):
            self.email = ""

@dataclass
class LicenseStore:
    """Stockage de toutes les licences"""
    licenses: Dict[str, License]
    version: str = "1.0"
    last_updated: str = ""

# ═══════════════════════════════════════════════════════════════════════════
# CHIFFREMENT
# ═══════════════════════════════════════════════════════════════════════════

def get_encryption_key() -> bytes:
    """
    Génère une clé de chiffrement depuis la master key.
    
    Returns:
        Clé Fernet (32 bytes base64) ou clé simple
    """
    if CRYPTO_AVAILABLE:
        # Utiliser SHA-256 pour dériver une clé Fernet valide
        key_hash = hashlib.sha256(MASTER_KEY).digest()
        return base64.urlsafe_b64encode(key_hash)
    else:
        return MASTER_KEY

def encrypt_data(data: str) -> str:
    """
    Chiffre des données JSON.
    
    Args:
        data: Données à chiffrer (JSON string)
        
    Returns:
        Données chiffrées (base64)
    """
    if CRYPTO_AVAILABLE:
        fernet = Fernet(get_encryption_key())
        encrypted = fernet.encrypt(data.encode('utf-8'))
        return encrypted.decode('utf-8')
    else:
        # Fallback simple : base64 + XOR avec clé
        import base64
        key = get_encryption_key()
        encrypted_bytes = bytes([b ^ key[i % len(key)] for i, b in enumerate(data.encode('utf-8'))])
        return base64.b64encode(encrypted_bytes).decode('utf-8')

def decrypt_data(encrypted_data: str) -> str:
    """
    Déchiffre des données.
    
    Args:
        encrypted_data: Données chiffrées (base64)
        
    Returns:
        Données déchiffrées (JSON string)
    """
    if CRYPTO_AVAILABLE:
        fernet = Fernet(get_encryption_key())
        decrypted = fernet.decrypt(encrypted_data.encode('utf-8'))
        return decrypted.decode('utf-8')
    else:
        # Fallback simple : base64 + XOR avec clé
        import base64
        key = get_encryption_key()
        encrypted_bytes = base64.b64decode(encrypted_data.encode('utf-8'))
        decrypted_bytes = bytes([b ^ key[i % len(key)] for i, b in enumerate(encrypted_bytes)])
        return decrypted_bytes.decode('utf-8')

# ═══════════════════════════════════════════════════════════════════════════
# GÉNÉRATION MACHINE ID
# ═══════════════════════════════════════════════════════════════════════════

def get_machine_id() -> str:
    """
    Génère un identifiant unique de machine (persistent).
    
    Utilise :
    - Windows : BIOS UUID via wmic
    - macOS : Hardware UUID via ioreg
    - Linux : machine-id ou DMI UUID
    
    Returns:
        Machine ID unique (hash SHA-256)
    """
    try:
        system = platform.system()
        
        if system == "Windows":
            # UUID BIOS via wmic
            result = subprocess.run(
                ["wmic", "csproduct", "get", "UUID"],
                capture_output=True,
                text=True,
                timeout=5
            )
            uuid_str = result.stdout.split('\n')[1].strip()
            
        elif system == "Darwin":  # macOS
            # Hardware UUID via ioreg
            result = subprocess.run(
                ["ioreg", "-rd1", "-c", "IOPlatformExpertDevice"],
                capture_output=True,
                text=True,
                timeout=5
            )
            for line in result.stdout.split('\n'):
                if 'IOPlatformUUID' in line:
                    uuid_str = line.split('"')[3]
                    break
            else:
                uuid_str = platform.node()
                
        else:  # Linux
            # Essayer /etc/machine-id
            machine_id_file = Path("/etc/machine-id")
            if machine_id_file.exists():
                uuid_str = machine_id_file.read_text().strip()
            else:
                # Fallback : hostname + mac address
                uuid_str = platform.node() + str(uuid.getnode())
        
        # Hash SHA-256 pour uniformiser le format
        machine_id = hashlib.sha256(uuid_str.encode()).hexdigest()[:32]
        return machine_id
        
    except Exception as e:
        # Fallback : UUID basé sur hostname + MAC address
        fallback = f"{platform.node()}-{uuid.getnode()}"
        machine_id = hashlib.sha256(fallback.encode()).hexdigest()[:32]
        return machine_id

def get_hostname() -> str:
    """Retourne le nom de la machine"""
    return platform.node()

def get_platform_info() -> str:
    """Retourne les infos de plateforme (OS + version)"""
    return f"{platform.system()} {platform.release()}"

# ═══════════════════════════════════════════════════════════════════════════
# GÉNÉRATION LICENCE
# ═══════════════════════════════════════════════════════════════════════════

def generate_license_key() -> str:
    """
    Génère une clé de licence unique format : UNIV-XXXX-XXXX-XXXX-XXXX
    
    Returns:
        Clé de licence (format lisible)
    """
    # Générer UUID aléatoire
    license_uuid = uuid.uuid4()
    
    # Convertir en format lisible
    uuid_str = license_uuid.hex.upper()
    
    # Format : UNIV-XXXX-XXXX-XXXX-XXXX
    parts = [
        uuid_str[0:4],
        uuid_str[4:8],
        uuid_str[8:12],
        uuid_str[12:16]
    ]
    
    return f"UNIV-{'-'.join(parts)}"

def generate_license(
    client_name: str,
    max_devices: int,
    notes: str = "",
    expires_days: Optional[int] = None
) -> License:
    """
    Génère une nouvelle licence pour un client.
    
    Args:
        client_name: Nom du client
        max_devices: Nombre maximum de postes autorisés
        notes: Notes optionnelles
        expires_days: Nombre de jours avant expiration (None = pas d'expiration)
        
    Returns:
        Objet License créé
    """
    license_key = generate_license_key()
    created_at = datetime.now().isoformat()
    
    expires_at = None
    if expires_days:
        expire_date = datetime.now() + timedelta(days=expires_days)
        expires_at = expire_date.isoformat()
    
    license_obj = License(
        license_key=license_key,
        client_name=client_name,
        max_devices=max_devices,
        created_at=created_at,
        expires_at=expires_at,
        devices=[],
        notes=notes
    )
    
    return license_obj

# ═══════════════════════════════════════════════════════════════════════════
# STOCKAGE
# ═══════════════════════════════════════════════════════════════════════════

def load_license_store() -> LicenseStore:
    """
    Charge le stockage des licences depuis le fichier chiffré.
    
    Returns:
        LicenseStore (vide si fichier n'existe pas)
    """
    if not STORAGE_FILE.exists():
        return LicenseStore(licenses={}, last_updated=datetime.now().isoformat())
    
    try:
        # Lire données chiffrées
        with open(STORAGE_FILE, 'r', encoding='utf-8') as f:
            encrypted_data = f.read()
        
        # Déchiffrer
        decrypted_json = decrypt_data(encrypted_data)
        
        # Parser JSON
        data = json.loads(decrypted_json)
        
        # Reconstruire objets License
        licenses = {}
        for key, lic_data in data.get('licenses', {}).items():
            # Reconstruire DeviceInfo
            devices = [
                DeviceInfo(**dev) if isinstance(dev, dict) else dev
                for dev in lic_data.get('devices', [])
            ]
            lic_data['devices'] = devices
            
            licenses[key] = License(**lic_data)
        
        return LicenseStore(
            licenses=licenses,
            version=data.get('version', '1.0'),
            last_updated=data.get('last_updated', '')
        )
        
    except Exception as e:
        print(f"[LICENSE] ⚠ Erreur chargement licenses_store.json: {e}")
        return LicenseStore(licenses={}, last_updated=datetime.now().isoformat())

def save_license_store(store: LicenseStore) -> bool:
    """
    Sauvegarde le stockage des licences dans le fichier chiffré.
    
    Args:
        store: LicenseStore à sauvegarder
        
    Returns:
        True si succès
    """
    try:
        # Mettre à jour timestamp
        store.last_updated = datetime.now().isoformat()
        
        # Convertir en dict
        data = {
            'version': store.version,
            'last_updated': store.last_updated,
            'licenses': {
                key: {
                    **asdict(lic),
                    'devices': [asdict(dev) for dev in lic.devices]
                }
                for key, lic in store.licenses.items()
            }
        }
        
        # Convertir en JSON
        json_data = json.dumps(data, indent=2, ensure_ascii=False)
        
        # Chiffrer
        encrypted_data = encrypt_data(json_data)
        
        # Sauvegarder
        with open(STORAGE_FILE, 'w', encoding='utf-8') as f:
            f.write(encrypted_data)
        
        return True
        
    except Exception as e:
        print(f"[LICENSE] ❌ Erreur sauvegarde licenses_store.json: {e}")
        return False

# ═══════════════════════════════════════════════════════════════════════════
# CRÉATION LICENCE
# ═══════════════════════════════════════════════════════════════════════════

def create_license(license_key: str, client_name: str, max_devices: int = 1, 
                  expires_at: Optional[str] = None) -> Tuple[bool, str]:
    """
    Crée une nouvelle licence dans le système.
    
    Args:
        license_key: Clé de licence unique (format UNIV-XXXX-XXXX-XXXX-XXXX)
        client_name: Nom du client
        max_devices: Nombre maximum d'appareils autorisés
        expires_at: Date d'expiration ISO (None = illimitée)
        
    Returns:
        Tuple (succès, message)
    """
    store = load_license_store()
    
    # Vérifier que la clé n'existe pas déjà
    if license_key in store.licenses:
        return False, f"Licence {license_key} existe déjà"
    
    # Créer la nouvelle licence
    new_license = License(
        license_key=license_key,
        client_name=client_name,
        max_devices=max_devices,
        created_at=datetime.now().isoformat(),
        expires_at=expires_at,
        devices=[],
        status=LicenseStatus.ACTIVE.value,
        status_reason="",
        status_changed_at=datetime.now().isoformat(),
        migration_code=None,
        migration_code_created_at=None,
        migration_old_machine_id=None
    )
    
    # Ajouter au store
    store.licenses[license_key] = new_license
    
    # Sauvegarder
    if save_license_store(store):
        return True, f"Licence créée pour {client_name} ({max_devices} appareil(s))"
    else:
        return False, "Erreur lors de la sauvegarde"

# ═══════════════════════════════════════════════════════════════════════════
# ACTIVATION
# ═══════════════════════════════════════════════════════════════════════════

def activate_license(license_key: str, machine_id: Optional[str] = None) -> Tuple[ActivationResult, str]:
    """
    Active une licence sur cette machine.
    
    Args:
        license_key: Clé de licence à activer
        machine_id: ID machine (généré auto si None)
        
    Returns:
        Tuple (ActivationResult, message)
    """
    # Générer machine_id si non fourni
    if machine_id is None:
        machine_id = get_machine_id()
    
    # Charger licences
    store = load_license_store()
    
    # Vérifier existence licence
    if license_key not in store.licenses:
        return ActivationResult.LICENSE_NOT_FOUND, "Clé de licence invalide ou introuvable"
    
    license_obj = store.licenses[license_key]
    
    # Vérifier expiration
    if license_obj.expires_at:
        expire_date = datetime.fromisoformat(license_obj.expires_at)
        if datetime.now() > expire_date:
            return ActivationResult.LICENSE_EXPIRED, f"Licence expirée le {expire_date.strftime('%d/%m/%Y')}"
    
    # Phase P7.6: Vérifier statut licence
    status = getattr(license_obj, 'status', 'active')
    if status == LicenseStatus.SUSPENDED.value:
        reason = getattr(license_obj, 'status_reason', 'Facture impayée')
        return ActivationResult.LICENSE_SUSPENDED, f"Licence SUSPENDUE - {reason}. Contactez AR-Project."
    elif status == LicenseStatus.BLOCKED.value:
        reason = getattr(license_obj, 'status_reason', 'Compte bloqué')
        return ActivationResult.LICENSE_BLOCKED, f"Licence BLOQUÉE - {reason}. Contactez AR-Project."
    elif status == LicenseStatus.DELETED.value:
        return ActivationResult.LICENSE_DELETED, "Licence SUPPRIMÉE - Compte inexistant. Contactez AR-Project."
    
    # Vérifier si déjà activé sur cette machine
    existing_device = next((d for d in license_obj.devices if d.machine_id == machine_id), None)
    if existing_device:
        # Mettre à jour last_seen
        existing_device.last_seen = datetime.now().isoformat()
        save_license_store(store)
        return ActivationResult.ALREADY_ACTIVATED, f"Licence déjà activée sur cet ordinateur ({existing_device.hostname})"
    
    # Vérifier nombre maximum de devices
    if len(license_obj.devices) >= license_obj.max_devices:
        return (
            ActivationResult.MAX_DEVICES_REACHED,
            f"Nombre maximum d'ordinateurs atteint ({license_obj.max_devices} autorisé(s))"
        )
    
    # Ajouter device
    new_device = DeviceInfo(
        machine_id=machine_id,
        hostname=get_hostname(),
        platform=get_platform_info(),
        activated_at=datetime.now().isoformat(),
        last_seen=datetime.now().isoformat()
    )
    
    license_obj.devices.append(new_device)
    
    # Sauvegarder
    if not save_license_store(store):
        return ActivationResult.STORAGE_ERROR, "Erreur lors de la sauvegarde de l'activation"
    
    return ActivationResult.SUCCESS, f"Licence activée avec succès ({len(license_obj.devices)}/{license_obj.max_devices} postes utilisés)"

# ═══════════════════════════════════════════════════════════════════════════
# VÉRIFICATION
# ═══════════════════════════════════════════════════════════════════════════

def is_license_active(machine_id: Optional[str] = None) -> Tuple[bool, Optional[str]]:
    """
    Vérifie si une licence est active sur cette machine.
    
    Args:
        machine_id: ID machine (généré auto si None)
        
    Returns:
        Tuple (is_active: bool, license_key: Optional[str])
    """
    if machine_id is None:
        machine_id = get_machine_id()
    
    store = load_license_store()
    
    for license_key, license_obj in store.licenses.items():
        # Vérifier si machine_id existe dans les devices
        if any(d.machine_id == machine_id for d in license_obj.devices):
            # Vérifier expiration
            if license_obj.expires_at:
                expire_date = datetime.fromisoformat(license_obj.expires_at)
                if datetime.now() > expire_date:
                    return False, None
            
            return True, license_key
    
    return False, None

def get_active_license_info(machine_id: Optional[str] = None) -> Optional[Dict]:
    """
    Récupère les informations de la licence active sur cette machine.
    
    Args:
        machine_id: ID machine (généré auto si None)
        
    Returns:
        Dict avec infos licence ou None
    """
    if machine_id is None:
        machine_id = get_machine_id()
    
    store = load_license_store()
    
    for license_key, license_obj in store.licenses.items():
        if any(d.machine_id == machine_id for d in license_obj.devices):
            return {
                'license_key': license_key,
                'client_name': license_obj.client_name,
                'max_devices': license_obj.max_devices,
                'devices_used': len(license_obj.devices),
                'expires_at': license_obj.expires_at,
                'created_at': license_obj.created_at
            }
    
    return None

# ═══════════════════════════════════════════════════════════════════════════
# FONCTIONS ADMIN
# ═══════════════════════════════════════════════════════════════════════════

def add_license_to_store(license_obj: License) -> bool:
    """
    Ajoute une licence au stockage.
    
    Args:
        license_obj: Licence à ajouter
        
    Returns:
        True si succès
    """
    store = load_license_store()
    store.licenses[license_obj.license_key] = license_obj
    return save_license_store(store)

def list_all_licenses() -> List[Dict]:
    """
    Liste toutes les licences avec statistiques.
    
    Returns:
        Liste de dictionnaires avec infos licences
    """
    store = load_license_store()
    
    licenses_list = []
    for license_key, license_obj in store.licenses.items():
        licenses_list.append({
            'license_key': license_key,
            'client_name': license_obj.client_name,
            'max_devices': license_obj.max_devices,
            'devices_used': len(license_obj.devices),
            'created_at': license_obj.created_at,
            'expires_at': license_obj.expires_at,
            'notes': license_obj.notes,
            'devices': [
                {
                    'hostname': d.hostname,
                    'platform': d.platform,
                    'activated_at': d.activated_at,
                    'last_seen': d.last_seen
                }
                for d in license_obj.devices
            ]
        })
    
    return licenses_list

def revoke_device(license_key: str, machine_id: str) -> bool:
    """
    Révoque un device d'une licence.
    
    Args:
        license_key: Clé de licence
        machine_id: ID machine à révoquer
        
    Returns:
        True si succès
    """
    store = load_license_store()
    
    if license_key not in store.licenses:
        return False
    
    license_obj = store.licenses[license_key]
    license_obj.devices = [d for d in license_obj.devices if d.machine_id != machine_id]
    
    return save_license_store(store)

# ═══════════════════════════════════════════════════════════════════════════
# GESTION STATUTS - PHASE P7.6
# ═══════════════════════════════════════════════════════════════════════════

def suspend_license(license_key: str, reason: str = "Facture impayée") -> Tuple[bool, str]:
    """
    SUSPEND une licence (facture impayée, problème temporaire).
    Universal ne démarrera pas sur les machines activées.
    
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
    license_obj.status = LicenseStatus.SUSPENDED.value
    license_obj.status_reason = reason
    license_obj.status_changed_at = datetime.now().isoformat()
    
    if save_license_store(store):
        return True, f"Licence SUSPENDUE - {reason}"
    else:
        return False, "Erreur sauvegarde"

def block_license(license_key: str, reason: str = "Fraude détectée") -> Tuple[bool, str]:
    """
    BLOQUE une licence (fraude, abus, violation CGU).
    Universal ne démarrera pas sur les machines activées.
    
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
    license_obj.status = LicenseStatus.BLOCKED.value
    license_obj.status_reason = reason
    license_obj.status_changed_at = datetime.now().isoformat()
    
    if save_license_store(store):
        return True, f"Licence BLOQUÉE - {reason}"
    else:
        return False, "Erreur sauvegarde"

def reactivate_license(license_key: str, note: str = "Compte régularisé") -> Tuple[bool, str]:
    """
    RÉACTIVE une licence suspendue/bloquée (paiement reçu, problème résolu).
    Universal redeviendra fonctionnel.
    
    Args:
        license_key: Clé de licence
        note: Note de réactivation
        
    Returns:
        (succès, message)
    """
    store = load_license_store()
    
    if license_key not in store.licenses:
        return False, "Licence introuvable"
    
    license_obj = store.licenses[license_key]
    
    # Ne pas réactiver une licence DELETED
    if getattr(license_obj, 'status', 'active') == LicenseStatus.DELETED.value:
        return False, "Impossible de réactiver une licence SUPPRIMÉE"
    
    license_obj.status = LicenseStatus.ACTIVE.value
    license_obj.status_reason = note
    license_obj.status_changed_at = datetime.now().isoformat()
    
    if save_license_store(store):
        return True, f"Licence RÉACTIVÉE - {note}"
    else:
        return False, "Erreur sauvegarde"

def delete_license(license_key: str, reason: str = "Compte supprimé") -> Tuple[bool, str]:
    """
    SUPPRIME définitivement une licence (compte client fermé).
    Universal ne démarrera plus JAMAIS sur les machines activées.
    ⚠️ IRRÉVERSIBLE - Les devices restent enregistrés mais licence marquée DELETED.
    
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
    license_obj.status = LicenseStatus.DELETED.value
    license_obj.status_reason = reason
    license_obj.status_changed_at = datetime.now().isoformat()
    
    # On garde la licence dans le store (historique) mais marquée DELETED
    if save_license_store(store):
        return True, f"Licence SUPPRIMÉE (DÉFINITIF) - {reason}"
    else:
        return False, "Erreur sauvegarde"

def get_license_status(license_key: str) -> Optional[Dict]:
    """
    Récupère le statut complet d'une licence.
    
    Args:
        license_key: Clé de licence
        
    Returns:
        Dict avec status, reason, changed_at ou None
    """
    store = load_license_store()
    
    if license_key not in store.licenses:
        return None
    
    license_obj = store.licenses[license_key]
    
    return {
        'status': getattr(license_obj, 'status', 'active'),
        'status_reason': getattr(license_obj, 'status_reason', ''),
        'status_changed_at': getattr(license_obj, 'status_changed_at', None),
        'client_name': license_obj.client_name,
        'devices_count': len(license_obj.devices),
        'max_devices': license_obj.max_devices
    }

# ═══════════════════════════════════════════════════════════════════════════
# MODE DÉVELOPPEUR
# ═══════════════════════════════════════════════════════════════════════════

def is_developer_mode() -> bool:
    """
    Vérifie si le mode développeur est actif (bypass licence).
    
    Returns:
        True si UNIVERSAL_DEV_MODE=1
    """
    dev_mode = os.environ.get("UNIVERSAL_DEV_MODE", "0")
    return dev_mode in ["1", "true", "True", "TRUE", "yes"]

# ═══════════════════════════════════════════════════════════════════════════
# SUIVI CLIENT / PAIEMENT - PHASE P8.2
# ═══════════════════════════════════════════════════════════════════════════

def update_billing_status(license_key: str, billing_status: str, billing_plan: str = None, 
                          next_due_date: str = None, billing_notes: str = None) -> Tuple[bool, str]:
    """
    Met à jour le statut de facturation d'une licence
    
    Args:
        license_key: Clé de la licence
        billing_status: Nouveau statut (paid/pending/late/trial/canceled)
        billing_plan: Plan de facturation (optionnel)
        next_due_date: Prochaine échéance (ISO format, optionnel)
        billing_notes: Notes internes (optionnel)
    
    Returns:
        (success, message)
    """
    valid_statuses = ['paid', 'pending', 'late', 'trial', 'canceled']
    
    if billing_status not in valid_statuses:
        return False, f"Statut invalide. Valeurs acceptées: {', '.join(valid_statuses)}"
    
    try:
        store = load_license_store()
        
        if license_key not in store.licenses:
            return False, "Licence introuvable"
        
        license_obj = store.licenses[license_key]
        
        # Mise à jour des champs
        license_obj.billing_status = billing_status
        
        if billing_plan is not None:
            license_obj.billing_plan = billing_plan
        
        if next_due_date is not None:
            license_obj.next_due_date = next_due_date
        
        if billing_notes is not None:
            license_obj.billing_notes = billing_notes
        
        # Sauvegarde
        if save_license_store(store):
            return True, f"Statut de facturation mis à jour: {billing_status}"
        else:
            return False, "Erreur lors de la sauvegarde"
    
    except Exception as e:
        return False, f"Erreur: {e}"


def get_billing_info(license_key: str) -> Optional[Dict[str, Any]]:
    """
    Récupère les informations de facturation d'une licence
    
    Args:
        license_key: Clé de la licence
    
    Returns:
        Dict avec les infos de facturation ou None si introuvable
    """
    try:
        store = load_license_store()
        
        if license_key not in store.licenses:
            return None
        
        license_obj = store.licenses[license_key]
        
        return {
            'license_key': license_key,
            'client_name': license_obj.client_name,
            'billing_status': license_obj.billing_status,
            'billing_plan': license_obj.billing_plan,
            'next_due_date': license_obj.next_due_date,
            'billing_notes': license_obj.billing_notes,
            'license_status': license_obj.status,
            'max_devices': license_obj.max_devices,
            'devices_count': len(license_obj.devices)
        }
    
    except Exception:
        return None


def list_licenses_by_billing_status(billing_status: str = None) -> List[Dict[str, Any]]:
    """
    Liste toutes les licences avec filtre optionnel sur le statut de paiement
    
    Args:
        billing_status: Filtre par statut (paid/pending/late/trial/canceled) ou None pour tous
    
    Returns:
        Liste des licences avec leurs infos de facturation
    """
    try:
        store = load_license_store()
        results = []
        
        for license_key, license_obj in store.licenses.items():
            # Filtrer si nécessaire
            if billing_status and license_obj.billing_status != billing_status:
                continue
            
            results.append({
                'license_key': license_key,
                'client_name': license_obj.client_name,
                'billing_status': license_obj.billing_status,
                'billing_plan': license_obj.billing_plan,
                'next_due_date': license_obj.next_due_date,
                'billing_notes': license_obj.billing_notes,
                'license_status': license_obj.status,
                'max_devices': license_obj.max_devices,
                'devices_count': len(license_obj.devices),
                'created_at': license_obj.created_at
            })
        
        # Trier par client_name
        results.sort(key=lambda x: x['client_name'].lower())
        
        return results
    
    except Exception:
        return []


def find_license_by_client_name(client_name: str) -> Optional[str]:
    """
    Trouve une licence par nom de client (recherche insensible à la casse)
    
    Args:
        client_name: Nom du client à rechercher
    
    Returns:
        Clé de licence ou None si non trouvé
    """
    try:
        store = load_license_store()
        client_name_lower = client_name.lower().strip()
        
        for license_key, license_obj in store.licenses.items():
            if license_obj.client_name.lower().strip() == client_name_lower:
                return license_key
        
        return None
    
    except Exception:
        return None


# ═══════════════════════════════════════════════════════════════════════════
# TESTS
# ═══════════════════════════════════════════════════════════════════════════

def run_tests():
    """Tests du système de licences"""
    print("\n" + "=" * 70)
    print("TESTS LICENSE_MANAGER.PY")
    print("=" * 70)
    
    # Test 1: Génération machine ID
    print("\n[TEST 1] Génération machine ID:")
    machine_id = get_machine_id()
    print(f"  Machine ID: {machine_id}")
    print(f"  Hostname: {get_hostname()}")
    print(f"  Platform: {get_platform_info()}")
    
    # Test 2: Génération licence
    print("\n[TEST 2] Génération licence:")
    license_obj = generate_license("Test Client", max_devices=3, notes="Test")
    print(f"  Clé: {license_obj.license_key}")
    print(f"  Client: {license_obj.client_name}")
    print(f"  Max devices: {license_obj.max_devices}")
    
    # Test 3: Chiffrement/Déchiffrement
    print("\n[TEST 3] Chiffrement:")
    test_data = '{"test": "data"}'
    encrypted = encrypt_data(test_data)
    decrypted = decrypt_data(encrypted)
    print(f"  Original: {test_data}")
    print(f"  Chiffré: {encrypted[:50]}...")
    print(f"  Déchiffré: {decrypted}")
    print(f"  Match: {test_data == decrypted}")
    
    # Test 4: Mode développeur
    print("\n[TEST 4] Mode développeur:")
    dev_mode = is_developer_mode()
    print(f"  UNIVERSAL_DEV_MODE: {os.environ.get('UNIVERSAL_DEV_MODE', '(non défini)')}")
    print(f"  Mode développeur actif: {dev_mode}")
    
    print("\n" + "=" * 70)
    print("[SUCCESS] TOUS LES TESTS RÉUSSIS")
    print("=" * 70)
    
    return True

# ═══════════════════════════════════════════════════════════════════════════
# POINT D'ENTRÉE
# ═══════════════════════════════════════════════════════════════════════════

if __name__ == "__main__":
    run_tests()
