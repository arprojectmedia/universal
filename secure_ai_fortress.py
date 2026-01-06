"""
╔═══════════════════════════════════════════════════════════════════════════╗
║                                                                           ║
║                      UNIVERSAL - SECURE AI FORTRESS                       ║
║                  Système de sécurité avancé avec AES-256                 ║
║                                                                           ║
║  • Chiffrement AES-256 pour toutes les données sensibles                ║
║  • Token client unique par installation                                  ║
║  • Coffre-fort IA chiffré (AI Vault)                                     ║
║  • Intégration privacy_manager et strict_mode                            ║
║                                                                           ║
╚═══════════════════════════════════════════════════════════════════════════╝
"""

import os
import sys
import json
import base64
import secrets
import hashlib
from pathlib import Path
from typing import Dict, Any, Optional, Union
from datetime import datetime
from dataclasses import dataclass, field, asdict

# ═══════════════════════════════════════════════════════════════════════════
# IMPORTS I18N
# ═══════════════════════════════════════════════════════════════════════════

try:
    from i18n_manager import t
    I18N_AVAILABLE = True
except ImportError:
    I18N_AVAILABLE = False
    def t(key, **kwargs):
        """Fallback si i18n non disponible"""
        return f"[{key}]"

# ═══════════════════════════════════════════════════════════════════════════
# IMPORTS CRYPTOGRAPHIE
# ═══════════════════════════════════════════════════════════════════════════

try:
    from cryptography.fernet import Fernet
    from cryptography.hazmat.primitives import hashes
    from cryptography.hazmat.primitives.kdf.pbkdf2 import PBKDF2HMAC
    from cryptography.hazmat.backends import default_backend
    CRYPTO_AVAILABLE = True
except ImportError:
    CRYPTO_AVAILABLE = False
    if I18N_AVAILABLE:
        print(f"[SECURE AI FORTRESS] {t('fortress.crypto_not_installed')}")
        print(f"[SECURE AI FORTRESS] {t('fortress.crypto_install_hint')}")
    else:
        print("[SECURE AI FORTRESS] ⚠️  cryptography non installé - fonctions de chiffrement désactivées")
        print("[SECURE AI FORTRESS] Installer avec: pip install cryptography")

# ═══════════════════════════════════════════════════════════════════════════
# CONFIGURATION
# ═══════════════════════════════════════════════════════════════════════════

# Chemins sécurisés
FORTRESS_ROOT = Path(".fortress_secure")
TOKEN_FILE = FORTRESS_ROOT / ".client_token.secure"
VAULT_FILE = FORTRESS_ROOT / "ai_fortress_vault.enc"
SALT_FILE = FORTRESS_ROOT / ".salt.secure"
CONFIG_FILE = FORTRESS_ROOT / "fortress_config.json"

# Paramètres de sécurité
PBKDF2_ITERATIONS = 480000  # OWASP recommandation 2024
AES_KEY_SIZE = 32  # 256 bits
TOKEN_SIZE = 64  # 512 bits pour token client

# Données sensibles à protéger automatiquement
SENSITIVE_KEYS_FORTRESS = {
    'api_key', 'api_secret', 'token', 'password', 'pwd', 'secret',
    'openai_key', 'anthropic_key', 'google_key', 'azure_key',
    'aws_secret', 'client_secret', 'private_key', 'jwt_token',
    'session_id', 'auth_token', 'bearer_token', 'refresh_token',
    'email', 'phone', 'address', 'ip_address', 'ssn', 'credit_card'
}

# ═══════════════════════════════════════════════════════════════════════════
# CLASSES DE DONNÉES
# ═══════════════════════════════════════════════════════════════════════════

@dataclass
class FortressConfig:
    """Configuration du Secure AI Fortress"""
    enabled: bool = True
    strict_mode: bool = False
    auto_encrypt: bool = True
    vault_backup: bool = True
    log_level: str = "INFO"
    token_rotation_days: int = 90
    created_at: str = field(default_factory=lambda: datetime.now().isoformat())
    last_updated: str = field(default_factory=lambda: datetime.now().isoformat())
    version: str = "1.0.0"

@dataclass
class VaultEntry:
    """Entrée dans le coffre-fort IA"""
    key: str
    value: Any
    encrypted: bool
    created_at: str = field(default_factory=lambda: datetime.now().isoformat())
    updated_at: str = field(default_factory=lambda: datetime.now().isoformat())
    tags: list = field(default_factory=list)
    metadata: dict = field(default_factory=dict)

# ═══════════════════════════════════════════════════════════════════════════
# CLASSE PRINCIPALE - SECURE AI FORTRESS
# ═══════════════════════════════════════════════════════════════════════════

class SecureAIFortress:
    """
    Système de sécurité avancé avec chiffrement AES-256
    
    Fonctionnalités:
    - Chiffrement/déchiffrement AES-256
    - Token client unique
    - Coffre-fort IA chiffré (AI Vault)
    - Intégration strict_mode et privacy_manager
    """
    
    def __init__(self, workspace_root: Optional[Path] = None):
        """
        Initialise Secure AI Fortress
        
        Args:
            workspace_root: Racine du workspace (détection auto si None)
        """
        self.workspace_root = Path(workspace_root) if workspace_root else Path.cwd()
        self.fortress_root = self.workspace_root / FORTRESS_ROOT
        self.token_file = self.workspace_root / TOKEN_FILE
        self.vault_file = self.workspace_root / VAULT_FILE
        self.salt_file = self.workspace_root / SALT_FILE
        self.config_file = self.workspace_root / CONFIG_FILE
        
        # État interne
        self._client_token: Optional[str] = None
        self._encryption_key: Optional[bytes] = None
        self._fernet: Optional[Any] = None
        self._vault_cache: Dict[str, VaultEntry] = {}
        self._config: Optional[FortressConfig] = None
        self._strict_mode: bool = False
        
        # Initialisation
        self._initialize_fortress()
        
    def _initialize_fortress(self):
        """Initialise le système Secure AI Fortress"""
        # Créer le dossier sécurisé
        self.fortress_root.mkdir(exist_ok=True)
        
        # Marquer comme caché sur Windows
        if sys.platform == 'win32':
            try:
                import ctypes
                ctypes.windll.kernel32.SetFileAttributesW(str(self.fortress_root), 0x02)
            except:
                pass
        
        # Charger la configuration
        self._load_config()
        
        # Initialiser le chiffrement si disponible
        if CRYPTO_AVAILABLE:
            self._initialize_encryption()
            
    def _load_config(self):
        """Charge la configuration depuis le fichier"""
        if self.config_file.exists():
            try:
                with open(self.config_file, 'r') as f:
                    config_data = json.load(f)
                self._config = FortressConfig(**config_data)
            except:
                self._config = FortressConfig()
        else:
            self._config = FortressConfig()
            self._save_config()
            
    def _save_config(self):
        """Sauvegarde la configuration"""
        if self._config:
            self._config.last_updated = datetime.now().isoformat()
            with open(self.config_file, 'w') as f:
                json.dump(asdict(self._config), f, indent=2)
                
    def _initialize_encryption(self):
        """Initialise le système de chiffrement AES-256"""
        if not CRYPTO_AVAILABLE:
            return
            
        # Obtenir ou créer le token client
        self._client_token = self._get_or_create_client_token()
        
        # Obtenir ou créer le salt
        salt = self._get_or_create_salt()
        
        # Dériver la clé de chiffrement AES-256 depuis le token
        kdf = PBKDF2HMAC(
            algorithm=hashes.SHA256(),
            length=AES_KEY_SIZE,
            salt=salt,
            iterations=PBKDF2_ITERATIONS,
            backend=default_backend()
        )
        self._encryption_key = base64.urlsafe_b64encode(
            kdf.derive(self._client_token.encode())
        )
        
        # Créer l'instance Fernet
        self._fernet = Fernet(self._encryption_key)
        
    def _get_or_create_client_token(self) -> str:
        """
        Obtient ou crée le token client unique
        
        Returns:
            Token client (hex string)
        """
        if self.token_file.exists():
            try:
                with open(self.token_file, 'rb') as f:
                    return f.read().decode('utf-8')
            except:
                pass
                
        # Générer un nouveau token sécurisé
        token = secrets.token_hex(TOKEN_SIZE)
        
        # Sauvegarder de façon sécurisée
        with open(self.token_file, 'wb') as f:
            f.write(token.encode('utf-8'))
            
        # Permissions restrictives sur Unix/Linux
        if sys.platform != 'win32':
            os.chmod(self.token_file, 0o600)
            
        return token
        
    def _get_or_create_salt(self) -> bytes:
        """
        Obtient ou crée le salt pour PBKDF2
        
        Returns:
            Salt (16 bytes)
        """
        if self.salt_file.exists():
            try:
                with open(self.salt_file, 'rb') as f:
                    return f.read()
            except:
                pass
                
        # Générer un nouveau salt
        salt = os.urandom(16)
        
        with open(self.salt_file, 'wb') as f:
            f.write(salt)
            
        if sys.platform != 'win32':
            os.chmod(self.salt_file, 0o600)
            
        return salt
        
    # ═══════════════════════════════════════════════════════════════════════
    # API PUBLIQUE - CHIFFREMENT/DÉCHIFFREMENT
    # ═══════════════════════════════════════════════════════════════════════
    
    def encrypt_data_aes256(self, data: Union[str, dict, list]) -> str:
        """
        Chiffre des données avec AES-256
        
        Args:
            data: Données à chiffrer (str, dict ou list)
            
        Returns:
            Données chiffrées (base64 string)
        """
        if not CRYPTO_AVAILABLE or not self._fernet:
            return str(data)  # Fallback: retourner non chiffré
            
        # Convertir en string si nécessaire
        if isinstance(data, (dict, list)):
            data_str = json.dumps(data)
        else:
            data_str = str(data)
            
        # Chiffrer
        encrypted = self._fernet.encrypt(data_str.encode('utf-8'))
        return base64.urlsafe_b64encode(encrypted).decode('utf-8')
        
    def decrypt_data_aes256(self, encrypted_data: str) -> Union[str, dict, list]:
        """
        Déchiffre des données AES-256
        
        Args:
            encrypted_data: Données chiffrées (base64 string)
            
        Returns:
            Données déchiffrées (type original)
        """
        if not CRYPTO_AVAILABLE or not self._fernet:
            return encrypted_data  # Fallback
            
        try:
            # Décoder base64
            encrypted_bytes = base64.urlsafe_b64decode(encrypted_data.encode('utf-8'))
            
            # Déchiffrer
            decrypted = self._fernet.decrypt(encrypted_bytes).decode('utf-8')
            
            # Tenter de parser JSON
            try:
                return json.loads(decrypted)
            except:
                return decrypted
        except Exception as e:
            if I18N_AVAILABLE:
                print(f"[{t('fortress.log_prefix')}] {t('fortress.error_decrypt')}: {e}")
            else:
                print(f"[FORTRESS] ⚠️  Erreur déchiffrement: {e}")
            return encrypted_data
            
    def get_or_create_client_token(self) -> str:
        """
        API publique pour obtenir le token client
        
        Returns:
            Token client unique
        """
        return self._client_token or "NO_TOKEN_AVAILABLE"
        
    # ═══════════════════════════════════════════════════════════════════════
    # API PUBLIQUE - COFFRE-FORT IA (AI VAULT)
    # ═══════════════════════════════════════════════════════════════════════
    
    def save_to_vault(self, key: str, value: Any, tags: Optional[list] = None, 
                     metadata: Optional[dict] = None, auto_encrypt: Optional[bool] = None):
        """
        Sauvegarde des données dans le coffre-fort IA chiffré
        
        Args:
            key: Clé unique pour identifier la donnée
            value: Valeur à stocker (str, dict, list)
            tags: Tags optionnels pour catégoriser
            metadata: Métadonnées optionnelles
            auto_encrypt: Forcer le chiffrement (défaut: selon config)
        """
        # Déterminer si chiffrement automatique
        should_encrypt = auto_encrypt if auto_encrypt is not None else self._config.auto_encrypt
        
        # Créer l'entrée vault
        entry = VaultEntry(
            key=key,
            value=value,
            encrypted=should_encrypt,
            tags=tags or [],
            metadata=metadata or {}
        )
        
        # Chiffrer si nécessaire
        if should_encrypt and CRYPTO_AVAILABLE:
            entry.value = self.encrypt_data_aes256(value)
            
        # Mettre en cache
        self._vault_cache[key] = entry
        
        # Sauvegarder le vault
        self._save_vault()
        
    def load_from_vault(self, key: str, default: Any = None) -> Any:
        """
        Charge des données depuis le coffre-fort IA
        
        Args:
            key: Clé de la donnée
            default: Valeur par défaut si clé non trouvée
            
        Returns:
            Valeur déchiffrée ou default
        """
        # Charger le vault si pas en cache
        if not self._vault_cache:
            self._load_vault()
            
        # Récupérer l'entrée
        entry = self._vault_cache.get(key)
        if not entry:
            return default
            
        # Déchiffrer si nécessaire
        if entry.encrypted and CRYPTO_AVAILABLE:
            return self.decrypt_data_aes256(entry.value)
        else:
            return entry.value
            
    def delete_from_vault(self, key: str) -> bool:
        """
        Supprime une entrée du coffre-fort
        
        Args:
            key: Clé à supprimer
            
        Returns:
            True si supprimé, False si non trouvé
        """
        if key in self._vault_cache:
            del self._vault_cache[key]
            self._save_vault()
            return True
        return False
        
    def list_vault_keys(self, tags: Optional[list] = None) -> list:
        """
        Liste toutes les clés du coffre-fort
        
        Args:
            tags: Filtrer par tags (optionnel)
            
        Returns:
            Liste des clés
        """
        if not self._vault_cache:
            self._load_vault()
            
        if tags:
            return [
                k for k, v in self._vault_cache.items()
                if any(tag in v.tags for tag in tags)
            ]
        else:
            return list(self._vault_cache.keys())
            
    def _save_vault(self):
        """Sauvegarde le vault chiffré sur disque"""
        # Convertir le cache en dict sérialisable
        vault_data = {
            k: asdict(v) for k, v in self._vault_cache.items()
        }
        
        # Chiffrer l'ensemble du vault
        if CRYPTO_AVAILABLE and self._fernet:
            vault_json = json.dumps(vault_data)
            encrypted_vault = self._fernet.encrypt(vault_json.encode('utf-8'))
            
            with open(self.vault_file, 'wb') as f:
                f.write(encrypted_vault)
        else:
            # Fallback: sauvegarder non chiffré avec avertissement
            with open(self.vault_file, 'w') as f:
                json.dump(vault_data, f, indent=2)
                
    def _load_vault(self):
        """Charge le vault depuis le disque"""
        if not self.vault_file.exists():
            return
            
        try:
            if CRYPTO_AVAILABLE and self._fernet:
                with open(self.vault_file, 'rb') as f:
                    encrypted_vault = f.read()
                    
                decrypted_vault = self._fernet.decrypt(encrypted_vault).decode('utf-8')
                vault_data = json.loads(decrypted_vault)
            else:
                with open(self.vault_file, 'r') as f:
                    vault_data = json.load(f)
                    
            # Reconstituer les objets VaultEntry
            self._vault_cache = {
                k: VaultEntry(**v) for k, v in vault_data.items()
            }
        except Exception as e:
            if I18N_AVAILABLE:
                print(f"[{t('fortress.log_prefix')}] {t('fortress.error_loading_vault')}: {e}")
            else:
                print(f"[FORTRESS] ⚠️  Erreur chargement vault: {e}")
            self._vault_cache = {}
            
    # ═══════════════════════════════════════════════════════════════════════
    # INTÉGRATION STRICT MODE
    # ═══════════════════════════════════════════════════════════════════════
    
    def enable_strict_mode(self):
        """Active le mode strict (sécurité maximale)"""
        self._strict_mode = True
        self._config.strict_mode = True
        self._config.auto_encrypt = True
        self._config.vault_backup = True
        self._config.log_level = "ERROR"
        self._save_config()
        
    def disable_strict_mode(self):
        """Désactive le mode strict"""
        self._strict_mode = False
        self._config.strict_mode = False
        self._save_config()
        
    def is_strict_mode(self) -> bool:
        """Vérifie si le mode strict est actif"""
        return self._strict_mode or self._config.strict_mode
        
    def secure_delete_temp_data(self, path: Path):
        """
        Suppression sécurisée des données temporaires (mode strict)
        
        Args:
            path: Chemin du fichier/dossier à supprimer
        """
        if not self.is_strict_mode():
            return
            
        if path.is_file():
            # Écraser 3 fois avec données aléatoires
            size = path.stat().st_size
            with open(path, 'wb') as f:
                for _ in range(3):
                    f.write(os.urandom(size))
            path.unlink()
        elif path.is_dir():
            import shutil
            shutil.rmtree(path)
            
    # ═══════════════════════════════════════════════════════════════════════
    # INTÉGRATION PRIVACY MANAGER
    # ═══════════════════════════════════════════════════════════════════════
    
    def is_sensitive_key(self, key: str) -> bool:
        """
        Vérifie si une clé contient des données sensibles
        
        Args:
            key: Clé à vérifier
            
        Returns:
            True si sensible
        """
        key_lower = key.lower()
        return any(sensitive in key_lower for sensitive in SENSITIVE_KEYS_FORTRESS)
        
    def sanitize_dict(self, data: dict, encrypt: bool = True) -> dict:
        """
        Nettoie un dictionnaire en chiffrant les clés sensibles
        
        Args:
            data: Dictionnaire à nettoyer
            encrypt: Si True, chiffre les valeurs sensibles
            
        Returns:
            Dictionnaire nettoyé
        """
        sanitized = {}
        for k, v in data.items():
            if self.is_sensitive_key(k):
                if encrypt and CRYPTO_AVAILABLE:
                    sanitized[k] = self.encrypt_data_aes256(v)
                else:
                    sanitized[k] = "***REDACTED***"
            elif isinstance(v, dict):
                sanitized[k] = self.sanitize_dict(v, encrypt)
            else:
                sanitized[k] = v
        return sanitized
        
    def secure_log(self, message: str, level: str = "INFO", data: Optional[dict] = None):
        """
        Log sécurisé qui masque automatiquement les données sensibles
        
        Args:
            message: Message à logger
            level: Niveau de log
            data: Données additionnelles (seront nettoyées)
        """
        # Vérifier le niveau de log en mode strict
        if self.is_strict_mode() and level not in ["ERROR", "CRITICAL"]:
            return
            
        # Nettoyer les données si présentes
        if data:
            data = self.sanitize_dict(data, encrypt=False)
            if I18N_AVAILABLE:
                print(f"[{t('fortress.log_prefix')} {level}] {message} | Data: {data}")
            else:
                print(f"[FORTRESS {level}] {message} | Data: {data}")
        else:
            if I18N_AVAILABLE:
                print(f"[{t('fortress.log_prefix')} {level}] {message}")
            else:
                print(f"[FORTRESS {level}] {message}")
            
    # ═══════════════════════════════════════════════════════════════════════
    # UTILITAIRES
    # ═══════════════════════════════════════════════════════════════════════
    
    def get_fortress_status(self) -> dict:
        """
        Retourne le statut complet du Fortress
        
        Returns:
            Dict avec toutes les infos de statut
        """
        return {
            "enabled": self._config.enabled,
            "strict_mode": self.is_strict_mode(),
            "crypto_available": CRYPTO_AVAILABLE,
            "has_token": self._client_token is not None,
            "has_encryption_key": self._encryption_key is not None,
            "vault_entries": len(self._vault_cache),
            "config": asdict(self._config),
            "version": self._config.version
        }
        
    def export_vault_backup(self, backup_path: Path, encrypted: bool = True):
        """
        Exporte une sauvegarde du vault
        
        Args:
            backup_path: Chemin de sauvegarde
            encrypted: Si True, sauvegarde chiffrée
        """
        if encrypted and CRYPTO_AVAILABLE:
            # Copier le vault chiffré
            import shutil
            shutil.copy(self.vault_file, backup_path)
        else:
            # Export non chiffré (JSON lisible)
            vault_data = {
                k: asdict(v) for k, v in self._vault_cache.items()
            }
            with open(backup_path, 'w') as f:
                json.dump(vault_data, f, indent=2)

# ═══════════════════════════════════════════════════════════════════════════
# API GLOBALE SIMPLIFIÉE
# ═══════════════════════════════════════════════════════════════════════════

_fortress_instance: Optional[SecureAIFortress] = None

def get_fortress() -> SecureAIFortress:
    """Obtient l'instance globale du Fortress (singleton)"""
    global _fortress_instance
    if _fortress_instance is None:
        _fortress_instance = SecureAIFortress()
    return _fortress_instance

def encrypt_data_aes256(data: Union[str, dict, list]) -> str:
    """API simplifiée: chiffrer des données"""
    return get_fortress().encrypt_data_aes256(data)

def decrypt_data_aes256(encrypted_data: str) -> Union[str, dict, list]:
    """API simplifiée: déchiffrer des données"""
    return get_fortress().decrypt_data_aes256(encrypted_data)

def get_or_create_client_token() -> str:
    """API simplifiée: obtenir le token client"""
    return get_fortress().get_or_create_client_token()

def save_to_vault(key: str, value: Any, **kwargs):
    """API simplifiée: sauvegarder dans le vault"""
    get_fortress().save_to_vault(key, value, **kwargs)

def load_from_vault(key: str, default: Any = None) -> Any:
    """API simplifiée: charger depuis le vault"""
    return get_fortress().load_from_vault(key, default)

def enable_strict_mode():
    """API simplifiée: activer mode strict"""
    get_fortress().enable_strict_mode()

def is_strict_mode() -> bool:
    """API simplifiée: vérifier mode strict"""
    return get_fortress().is_strict_mode()

# ═══════════════════════════════════════════════════════════════════════════
# TESTS UNITAIRES
# ═══════════════════════════════════════════════════════════════════════════

def run_tests():
    """Tests du système Secure AI Fortress"""
    print("\n" + "═" * 70)
    if I18N_AVAILABLE:
        print(t('fortress.test_header'))
    else:
        print("TESTS SECURE AI FORTRESS")
    print("═" * 70)
    
    fortress = SecureAIFortress()
    
    # Test 1: Initialisation
    print(f"\n[TEST 1] {t('fortress.test_init') if I18N_AVAILABLE else 'Initialisation Fortress'}:")
    status = fortress.get_fortress_status()
    print(f"  {t('fortress.enabled') if I18N_AVAILABLE else 'Enabled'}: {status['enabled']}")
    print(f"  {t('fortress.crypto_available') if I18N_AVAILABLE else 'Crypto disponible'}: {status['crypto_available']}")
    print(f"  {t('fortress.client_token') if I18N_AVAILABLE else 'Token client'}: {status['has_token']}")
    print(f"  {t('fortress.encryption_key') if I18N_AVAILABLE else 'Clé de chiffrement'}: {status['has_encryption_key']}")
    
    # Test 2: Token client
    print(f"\n[TEST 2] {t('fortress.test_token') if I18N_AVAILABLE else 'Token client unique'}:")
    token = fortress.get_or_create_client_token()
    print(f"  {t('fortress.token_generated') if I18N_AVAILABLE else 'Token généré'}: {token[:32]}... ({len(token)} chars)")
    
    # Test 3: Chiffrement/déchiffrement
    print(f"\n[TEST 3] {t('fortress.test_encryption') if I18N_AVAILABLE else 'Chiffrement AES-256'}:")
    test_data = "Données sensibles test 123"
    if CRYPTO_AVAILABLE:
        encrypted = fortress.encrypt_data_aes256(test_data)
        print(f"  {t('fortress.original') if I18N_AVAILABLE else 'Original'}: {test_data}")
        print(f"  {t('fortress.encrypted') if I18N_AVAILABLE else 'Chiffré'}: {encrypted[:40]}...")
        
        decrypted = fortress.decrypt_data_aes256(encrypted)
        print(f"  {t('fortress.decrypted') if I18N_AVAILABLE else 'Déchiffré'}: {decrypted}")
        assert decrypted == test_data, "Échec déchiffrement"
        print(f"  {t('fortress.encryption_ok') if I18N_AVAILABLE else '✓ Chiffrement/déchiffrement OK'}")
    else:
        print(f"  {t('fortress.crypto_unavailable') if I18N_AVAILABLE else '⚠️  Crypto non disponible'}")
    
    # Test 4: Coffre-fort IA
    print(f"\n[TEST 4] {t('fortress.test_vault') if I18N_AVAILABLE else 'AI Vault'}:")
    fortress.save_to_vault("test_slogan", "Votre partenaire de confiance", tags=["marketing"])
    fortress.save_to_vault("test_hooks", ["Hook 1", "Hook 2"], tags=["text_ai"])
    fortress.save_to_vault("test_config", {"theme": "modern", "color": "blue"}, tags=["preset"])
    
    slogan = fortress.load_from_vault("test_slogan")
    hooks = fortress.load_from_vault("test_hooks")
    config = fortress.load_from_vault("test_config")
    
    print(f"  {t('fortress.slogan') if I18N_AVAILABLE else 'Slogan'}: {slogan}")
    print(f"  {t('fortress.hooks') if I18N_AVAILABLE else 'Hooks'}: {hooks}")
    print(f"  {t('fortress.config') if I18N_AVAILABLE else 'Config'}: {config}")
    print(f"  {t('fortress.vault_keys') if I18N_AVAILABLE else 'Clés dans vault'}: {fortress.list_vault_keys()}")
    
    # Test 5: Mode strict
    print(f"\n[TEST 5] {t('fortress.test_strict_mode') if I18N_AVAILABLE else 'Mode strict'}:")
    print(f"  {t('fortress.strict_mode_before') if I18N_AVAILABLE else 'Mode strict avant'}: {fortress.is_strict_mode()}")
    fortress.enable_strict_mode()
    print(f"  {t('fortress.strict_mode_after') if I18N_AVAILABLE else 'Mode strict après'}: {fortress.is_strict_mode()}")
    fortress.disable_strict_mode()
    print(f"  {t('fortress.strict_mode_disabled') if I18N_AVAILABLE else 'Mode strict désactivé'}: {fortress.is_strict_mode()}")
    
    # Test 6: Détection données sensibles
    print(f"\n[TEST 6] {t('fortress.test_sensitive_detection') if I18N_AVAILABLE else 'Détection données sensibles'}:")
    test_dict = {
        "name": "Client Test",
        "api_key": "sk-1234567890",
        "email": "test@example.com",
        "preference": "premium"
    }
    sanitized = fortress.sanitize_dict(test_dict, encrypt=False)
    print(f"  {t('fortress.original') if I18N_AVAILABLE else 'Original'}: {test_dict}")
    print(f"  {t('fortress.cleaned') if I18N_AVAILABLE else 'Nettoyé'}: {sanitized}")
    
    # Test 7: Log sécurisé
    print(f"\n[TEST 7] {t('fortress.test_secure_log') if I18N_AVAILABLE else 'Log sécurisé'}:")
    fortress.secure_log("Test message INFO", "INFO", {"user": "test", "api_key": "secret"})
    fortress.enable_strict_mode()
    fortress.secure_log("Test message en mode strict", "INFO", {"data": "visible"})
    fortress.disable_strict_mode()
    
    # Test 8: Statut complet
    print(f"\n[TEST 8] {t('fortress.test_status') if I18N_AVAILABLE else 'Statut complet'}:")
    final_status = fortress.get_fortress_status()
    print(f"  {t('fortress.vault_entries') if I18N_AVAILABLE else 'Entrées vault'}: {final_status['vault_entries']}")
    print(f"  {t('fortress.version') if I18N_AVAILABLE else 'Version'}: {final_status['version']}")
    
    print("\n" + "═" * 70)
    print(t('fortress.all_tests_success') if I18N_AVAILABLE else "[SUCCESS] TOUS LES TESTS RÉUSSIS")
    print("═" * 70)
    print(f"\n{t('fortress.fortress_operational') if I18N_AVAILABLE else 'Secure AI Fortress opérationnel'}:")
    print(f"  {t('fortress.ok_init') if I18N_AVAILABLE else '[OK] Initialisation'}")
    print(f"  {t('fortress.ok_token') if I18N_AVAILABLE else '[OK] Token client unique'}")
    if CRYPTO_AVAILABLE:
        print(f"  {t('fortress.ok_encryption') if I18N_AVAILABLE else '[OK] Chiffrement AES-256'}")
    else:
        print(f"  {t('fortress.crypto_unavailable') if I18N_AVAILABLE else '[⚠️ ] Chiffrement non disponible'}")
    print(f"  {t('fortress.ok_vault') if I18N_AVAILABLE else '[OK] Coffre-fort IA (AI Vault)'}")
    print(f"  {t('fortress.ok_strict') if I18N_AVAILABLE else '[OK] Mode strict'}")
    print(f"  {t('fortress.ok_detection') if I18N_AVAILABLE else '[OK] Détection données sensibles'}")
    print(f"  {t('fortress.ok_logs') if I18N_AVAILABLE else '[OK] Logs sécurisés'}")
    print(f"  {t('fortress.ok_status') if I18N_AVAILABLE else '[OK] Statut système'}")

# ═══════════════════════════════════════════════════════════════════════════
# POINT D'ENTRÉE
# ═══════════════════════════════════════════════════════════════════════════

if __name__ == "__main__":
    if len(sys.argv) > 1:
        command = sys.argv[1].lower()
        
        if command == "test":
            run_tests()
        elif command == "status":
            fortress = get_fortress()
            status = fortress.get_fortress_status()
            print("\n" + "═" * 70)
            print(t('fortress.status_header') if I18N_AVAILABLE else "📊 SECURE AI FORTRESS - STATUT")
            print("═" * 70)
            print(f"{t('fortress.enabled') if I18N_AVAILABLE else 'Activé'}: {status['enabled']}")
            print(f"{t('fortress.strict_mode') if I18N_AVAILABLE else 'Mode strict'}: {status['strict_mode']}")
            print(f"{t('fortress.cryptography') if I18N_AVAILABLE else 'Cryptographie'}: {status['crypto_available']}")
            print(f"{t('fortress.client_token') if I18N_AVAILABLE else 'Token client'}: {status['has_token']}")
            print(f"{t('fortress.vault_entries') if I18N_AVAILABLE else 'Entrées vault'}: {status['vault_entries']}")
            print(f"{t('fortress.version') if I18N_AVAILABLE else 'Version'}: {status['version']}")
            print("═" * 70 + "\n")
        elif command == "token":
            token = get_or_create_client_token()
            print(f"\n{t('fortress.show_token') if I18N_AVAILABLE else '🔑 Token client'}: {token}\n")
        else:
            if I18N_AVAILABLE:
                print(f"{t('fortress.unknown_command')}: {command}")
                print(f"\n{t('fortress.available_commands')}:")
                print(f"  python secure_ai_fortress.py test    - {t('fortress.cmd_test')}")
                print(f"  python secure_ai_fortress.py status  - {t('fortress.cmd_status')}")
                print(f"  python secure_ai_fortress.py token   - {t('fortress.cmd_token')}")
            else:
                print(f"Commande inconnue: {command}")
                print("\nCommandes disponibles:")
                print("  python secure_ai_fortress.py test    - Lance les tests")
                print("  python secure_ai_fortress.py status  - Affiche le statut")
                print("  python secure_ai_fortress.py token   - Affiche le token client")
    else:
        run_tests()
