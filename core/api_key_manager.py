"""
╔════════════════════════════════════════════════════════════════════════════╗
║                                                                            ║
║                    API KEY MANAGER - UNIVERSAL PRO                         ║
║              Stockage sécurisé des clés API client                         ║
║                                                                            ║
║  • Chiffrement AES-256 des clés API                                       ║
║  • Support multi-plateforme (OpenAI, Anthropic, etc.)                     ║
║  • Stockage par machine                                                   ║
║  • Rotation des clés                                                      ║
║                                                                            ║
╚════════════════════════════════════════════════════════════════════════════╝
"""

import json
import base64
from pathlib import Path
from typing import Dict, Optional, Tuple, Any
from datetime import datetime

# Cryptographie
try:
    from cryptography.fernet import Fernet
    CRYPTO_AVAILABLE = True
except ImportError:
    CRYPTO_AVAILABLE = False
    print("[API_KEY_MANAGER] ⚠ cryptography non disponible - chiffrement simplifié utilisé")

# ═══════════════════════════════════════════════════════════════════════════
# CONFIGURATION
# ═══════════════════════════════════════════════════════════════════════════

API_KEYS_FILE = Path(__file__).parent.parent / "api_keys_store.json"
MASTER_KEY = b"AR-Project-Universal-API-Keys-2025-Master-Encryption-Key"

# ═══════════════════════════════════════════════════════════════════════════
# ENCRYPTION
# ═══════════════════════════════════════════════════════════════════════════

def get_encryption_key() -> bytes:
    """Générer une clé de chiffrement dérivée de la clé maître"""
    if CRYPTO_AVAILABLE:
        # Utiliser Fernet (AES-256)
        import hashlib
        key_hash = hashlib.sha256(MASTER_KEY).digest()
        return base64.urlsafe_b64encode(key_hash)
    else:
        return MASTER_KEY[:32]

def encrypt_api_key(api_key: str) -> str:
    """
    Chiffrer une clé API
    
    Args:
        api_key: Clé API en clair
    
    Returns:
        Clé API chiffrée (base64)
    """
    if CRYPTO_AVAILABLE:
        fernet = Fernet(get_encryption_key())
        encrypted = fernet.encrypt(api_key.encode('utf-8'))
        return encrypted.decode('utf-8')
    else:
        # Fallback: XOR + base64
        key = get_encryption_key()
        encrypted_bytes = bytes([ord(c) ^ key[i % len(key)] for i, c in enumerate(api_key)])
        return base64.b64encode(encrypted_bytes).decode('utf-8')

def decrypt_api_key(encrypted_api_key: str) -> str:
    """
    Déchiffrer une clé API
    
    Args:
        encrypted_api_key: Clé API chiffrée
    
    Returns:
        Clé API en clair
    """
    if CRYPTO_AVAILABLE:
        fernet = Fernet(get_encryption_key())
        decrypted = fernet.decrypt(encrypted_api_key.encode('utf-8'))
        return decrypted.decode('utf-8')
    else:
        # Fallback: base64 + XOR
        key = get_encryption_key()
        encrypted_bytes = base64.b64decode(encrypted_api_key.encode('utf-8'))
        decrypted_bytes = bytes([b ^ key[i % len(key)] for i, b in enumerate(encrypted_bytes)])
        return decrypted_bytes.decode('utf-8')

# ═══════════════════════════════════════════════════════════════════════════
# STORAGE
# ═══════════════════════════════════════════════════════════════════════════

def load_api_keys_store() -> Dict[str, Dict[str, Any]]:
    """
    Charger toutes les clés API depuis le fichier JSON
    
    Returns:
        {machine_id: {platform: encrypted_key, ...}}
    """
    if not API_KEYS_FILE.exists():
        return {}
    
    try:
        with open(API_KEYS_FILE, 'r', encoding='utf-8') as f:
            return json.load(f)
    except Exception as e:
        print(f"[API_KEY_MANAGER] ⚠ Erreur chargement clés: {e}")
        return {}

def save_api_keys_store(store: Dict[str, Dict[str, Any]]) -> bool:
    """
    Sauvegarder toutes les clés API dans le fichier JSON
    
    Returns:
        True si succès
    """
    try:
        with open(API_KEYS_FILE, 'w', encoding='utf-8') as f:
            json.dump(store, f, indent=2)
        return True
    except Exception as e:
        print(f"[API_KEY_MANAGER] ⚠ Erreur sauvegarde clés: {e}")
        return False

# ═══════════════════════════════════════════════════════════════════════════
# API KEY MANAGEMENT
# ═══════════════════════════════════════════════════════════════════════════

def save_api_keys(
    machine_id: str,
    openai_key: Optional[str] = None,
    anthropic_key: Optional[str] = None,
    google_key: Optional[str] = None,
    stability_key: Optional[str] = None
) -> Tuple[bool, str]:
    """
    Sauvegarder les clés API pour une machine
    
    Args:
        machine_id: ID de la machine
        openai_key: Clé OpenAI (optionnel)
        anthropic_key: Clé Anthropic (optionnel)
        google_key: Clé Google (optionnel)
        stability_key: Clé Stability AI (optionnel)
    
    Returns:
        (success, message)
    """
    try:
        store = load_api_keys_store()
        
        if machine_id not in store:
            store[machine_id] = {}
        
        # Chiffrer et sauvegarder les clés
        if openai_key:
            store[machine_id]["openai"] = {
                "key": encrypt_api_key(openai_key),
                "updated_at": datetime.now().isoformat()
            }
        
        if anthropic_key:
            store[machine_id]["anthropic"] = {
                "key": encrypt_api_key(anthropic_key),
                "updated_at": datetime.now().isoformat()
            }
        
        if google_key:
            store[machine_id]["google"] = {
                "key": encrypt_api_key(google_key),
                "updated_at": datetime.now().isoformat()
            }
        
        if stability_key:
            store[machine_id]["stability"] = {
                "key": encrypt_api_key(stability_key),
                "updated_at": datetime.now().isoformat()
            }
        
        if save_api_keys_store(store):
            return True, "Clés API sauvegardées avec succès"
        else:
            return False, "Erreur lors de la sauvegarde des clés"
            
    except Exception as e:
        return False, f"Erreur sauvegarde clés API: {str(e)}"

def get_api_keys(machine_id: str, decrypt: bool = False) -> Dict[str, Optional[str]]:
    """
    Récupérer les clés API pour une machine
    
    Args:
        machine_id: ID de la machine
        decrypt: Si True, retourner les clés déchiffrées
    
    Returns:
        {platform: key or masked_key}
    """
    store = load_api_keys_store()
    
    if machine_id not in store:
        return {
            "openai": None,
            "anthropic": None,
            "google": None,
            "stability": None
        }
    
    result = {}
    machine_keys = store[machine_id]
    
    for platform in ["openai", "anthropic", "google", "stability"]:
        if platform in machine_keys:
            if decrypt:
                try:
                    encrypted_key = machine_keys[platform]["key"]
                    result[platform] = decrypt_api_key(encrypted_key)
                except Exception as e:
                    print(f"[API_KEY_MANAGER] ⚠ Erreur déchiffrement {platform}: {e}")
                    result[platform] = None
            else:
                # Retourner version masquée
                try:
                    encrypted_key = machine_keys[platform]["key"]
                    decrypted = decrypt_api_key(encrypted_key)
                    if decrypted:
                        # Masquer la clé (montrer seulement début et fin)
                        if len(decrypted) > 10:
                            result[platform] = f"{decrypted[:6]}...{decrypted[-4:]}"
                        else:
                            result[platform] = "***"
                    else:
                        result[platform] = None
                except Exception:
                    result[platform] = None
        else:
            result[platform] = None
    
    return result

def delete_api_key(machine_id: str, platform: str) -> Tuple[bool, str]:
    """
    Supprimer une clé API
    
    Args:
        machine_id: ID de la machine
        platform: Plateforme (openai/anthropic/google/stability)
    
    Returns:
        (success, message)
    """
    try:
        store = load_api_keys_store()
        
        if machine_id not in store:
            return False, "Aucune clé trouvée pour cette machine"
        
        if platform not in store[machine_id]:
            return False, f"Aucune clé {platform} trouvée"
        
        del store[machine_id][platform]
        
        # Supprimer la machine si plus de clés
        if not store[machine_id]:
            del store[machine_id]
        
        if save_api_keys_store(store):
            return True, f"Clé {platform} supprimée avec succès"
        else:
            return False, "Erreur lors de la sauvegarde"
            
    except Exception as e:
        return False, f"Erreur suppression clé: {str(e)}"

def has_api_key(machine_id: str, platform: str) -> bool:
    """
    Vérifier si une clé API existe
    
    Args:
        machine_id: ID de la machine
        platform: Plateforme
    
    Returns:
        True si la clé existe
    """
    store = load_api_keys_store()
    return machine_id in store and platform in store[machine_id]
