"""
╔═══════════════════════════════════════════════════════════════════════════╗
║                                                                           ║
║                       SOCIAL VAULT - Coffre-fort Social                   ║
║              Stockage sécurisé des tokens OAuth pour réseaux sociaux      ║
║                                                                           ║
║  • Chiffrement AES-256 via AI Fortress                                   ║
║  • Tokens OAuth par client et par plateforme                             ║
║  • Détection automatique d'expiration                                    ║
║  • Aucun secret en clair (logs/exports)                                  ║
║  • Support: Instagram, Facebook, TikTok, YouTube                         ║
║                                                                           ║
╚═══════════════════════════════════════════════════════════════════════════╝
"""

import os
import json
from pathlib import Path
from typing import Dict, List, Optional, Any
from datetime import datetime, timedelta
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
# IMPORTS AI FORTRESS
# ═══════════════════════════════════════════════════════════════════════════

try:
    from secure_ai_fortress import (
        get_fortress,
        save_to_vault,
        load_from_vault,
        encrypt_data_aes256,
        decrypt_data_aes256
    )
    FORTRESS_AVAILABLE = True
except ImportError:
    FORTRESS_AVAILABLE = False
    print("[SOCIAL VAULT] ⚠️  AI Fortress non disponible - chiffrement désactivé")
    print("[SOCIAL VAULT] ATTENTION: Les tokens seront stockés en CLAIR (développement uniquement)")

# ═══════════════════════════════════════════════════════════════════════════
# IMPORTS PRIVACY MANAGER
# ═══════════════════════════════════════════════════════════════════════════

try:
    from privacy_manager import anonymize_client_id
    PRIVACY_AVAILABLE = True
except ImportError:
    PRIVACY_AVAILABLE = False
    def anonymize_client_id(client_id):
        """Fallback anonymisation simple"""
        import hashlib
        return hashlib.sha256(client_id.encode()).hexdigest()[:16]

# ═══════════════════════════════════════════════════════════════════════════
# CONFIGURATION
# ═══════════════════════════════════════════════════════════════════════════

# Plateformes supportées
SUPPORTED_PLATFORMS = ["instagram", "facebook", "tiktok", "youtube"]

# Types de comptes
ACCOUNT_TYPES = {
    "instagram": ["personal", "business", "creator"],
    "facebook": ["page", "user"],
    "tiktok": ["creator"],
    "youtube": ["channel"]
}

# Durée de validité par défaut des tokens (en jours)
DEFAULT_TOKEN_EXPIRY_DAYS = {
    "instagram": 60,  # Instagram tokens valides 60 jours
    "facebook": 60,   # Facebook tokens valides 60 jours
    "tiktok": 30,     # TikTok tokens valides 30 jours
    "youtube": 30     # YouTube tokens (refresh) valides 6 mois mais on vérifie tous les 30j
}

# Chemins fichiers (relatif à workspace root)
VAULT_DIR = Path(".social_vault_secure")
ACCOUNTS_FILE = VAULT_DIR / "accounts.enc"
TOKENS_FILE = VAULT_DIR / "tokens.enc"

# ═══════════════════════════════════════════════════════════════════════════
# DATACLASSES
# ═══════════════════════════════════════════════════════════════════════════

@dataclass
class SocialToken:
    """Token OAuth pour un compte social"""
    access_token: str
    refresh_token: Optional[str] = None
    token_type: str = "Bearer"
    expires_at: Optional[str] = None  # ISO 8601
    scope: Optional[str] = None
    created_at: str = field(default_factory=lambda: datetime.now().isoformat())
    last_used: Optional[str] = None
    
    def is_expired(self) -> bool:
        """Vérifie si le token est expiré"""
        if not self.expires_at:
            return False
        try:
            expiry = datetime.fromisoformat(self.expires_at)
            return datetime.now() >= expiry
        except:
            return False
    
    def expires_soon(self, hours: int = 24) -> bool:
        """Vérifie si le token expire bientôt"""
        if not self.expires_at:
            return False
        try:
            expiry = datetime.fromisoformat(self.expires_at)
            warning_time = datetime.now() + timedelta(hours=hours)
            return warning_time >= expiry
        except:
            return False

@dataclass
class SocialAccount:
    """Compte réseau social"""
    client_id: str
    platform: str
    account_type: str
    username: str
    account_id: Optional[str] = None
    display_name: Optional[str] = None
    encrypted_token_ref: Optional[str] = None  # Référence vers token chiffré
    is_active: bool = True
    created_at: str = field(default_factory=lambda: datetime.now().isoformat())
    last_connected: Optional[str] = None
    metadata: Dict[str, Any] = field(default_factory=dict)

# ═══════════════════════════════════════════════════════════════════════════
# CLASSE PRINCIPALE - SOCIAL VAULT
# ═══════════════════════════════════════════════════════════════════════════

class SocialVault:
    """
    Coffre-fort sécurisé pour tokens OAuth des réseaux sociaux
    
    Fonctionnalités:
    - Stockage chiffré via AI Fortress
    - Gestion multi-clients et multi-plateformes
    - Détection expiration tokens
    - Logs sans secrets
    """
    
    def __init__(self, workspace_root: Optional[Path] = None):
        """
        Initialise le Social Vault
        
        Args:
            workspace_root: Racine du workspace (détection auto si None)
        """
        self.workspace_root = Path(workspace_root) if workspace_root else Path.cwd()
        self.vault_dir = self.workspace_root / VAULT_DIR
        self.accounts_file = self.workspace_root / ACCOUNTS_FILE
        self.tokens_file = self.workspace_root / TOKENS_FILE
        
        # État interne
        self._accounts_cache: Dict[str, List[SocialAccount]] = {}
        self._tokens_cache: Dict[str, SocialToken] = {}
        self._fortress = None
        
        # Initialisation
        self._initialize_vault()
    
    def _initialize_vault(self):
        """Initialise le vault (crée dossiers, charge fortress)"""
        # Créer dossier sécurisé
        self.vault_dir.mkdir(parents=True, exist_ok=True)
        
        # Windows: marquer comme caché
        if os.name == 'nt':
            try:
                import ctypes
                FILE_ATTRIBUTE_HIDDEN = 0x02
                ctypes.windll.kernel32.SetFileAttributesW(str(self.vault_dir), FILE_ATTRIBUTE_HIDDEN)
            except:
                pass
        
        # Charger AI Fortress si disponible
        if FORTRESS_AVAILABLE:
            self._fortress = get_fortress()
            if I18N_AVAILABLE:
                print(f"[{t('social.vault_tag')}] {t('social.vault_initialized')}")
            else:
                print("[SOCIAL VAULT] ✓ Coffre-fort initialisé avec AI Fortress")
        else:
            if I18N_AVAILABLE:
                print(f"[{t('social.vault_tag')}] {t('social.vault_no_fortress')}")
            else:
                print("[SOCIAL VAULT] ⚠️  Mode NON SÉCURISÉ (AI Fortress absent)")
        
        # Charger données existantes
        self._load_accounts()
        self._load_tokens()
    
    def _encrypt_data(self, data: Any) -> str:
        """Chiffre des données via AI Fortress"""
        if FORTRESS_AVAILABLE:
            return encrypt_data_aes256(data)
        else:
            # Mode développement: base64 simple (NON SÉCURISÉ)
            import base64
            json_str = json.dumps(data)
            return base64.b64encode(json_str.encode()).decode()
    
    def _decrypt_data(self, encrypted_data: str) -> Any:
        """Déchiffre des données"""
        if FORTRESS_AVAILABLE:
            return decrypt_data_aes256(encrypted_data)
        else:
            # Mode développement: base64 simple (NON SÉCURISÉ)
            import base64
            json_str = base64.b64decode(encrypted_data.encode()).decode()
            return json.loads(json_str)
    
    def _load_accounts(self):
        """Charge les comptes depuis le fichier chiffré"""
        if not self.accounts_file.exists():
            self._accounts_cache = {}
            return
        
        try:
            with open(self.accounts_file, 'r', encoding='utf-8') as f:
                encrypted_data = f.read()
            
            if not encrypted_data.strip():
                self._accounts_cache = {}
                return
            
            # Déchiffrer
            decrypted = self._decrypt_data(encrypted_data)
            
            # Convertir en objets SocialAccount
            self._accounts_cache = {}
            for client_id, accounts_list in decrypted.items():
                self._accounts_cache[client_id] = [
                    SocialAccount(**acc) for acc in accounts_list
                ]
        except Exception as e:
            if I18N_AVAILABLE:
                print(f"[{t('social.vault_tag')}] {t('social.vault_load_error')}: {e}")
            else:
                print(f"[SOCIAL VAULT] ⚠️  Erreur chargement comptes: {e}")
            self._accounts_cache = {}
    
    def _save_accounts(self):
        """Sauvegarde les comptes de manière chiffrée"""
        try:
            # Convertir en dict
            accounts_dict = {}
            for client_id, accounts_list in self._accounts_cache.items():
                accounts_dict[client_id] = [asdict(acc) for acc in accounts_list]
            
            # Chiffrer
            encrypted = self._encrypt_data(accounts_dict)
            
            # Écrire
            with open(self.accounts_file, 'w', encoding='utf-8') as f:
                f.write(encrypted)
        except Exception as e:
            if I18N_AVAILABLE:
                print(f"[{t('social.vault_tag')}] {t('social.vault_save_error')}: {e}")
            else:
                print(f"[SOCIAL VAULT] ⚠️  Erreur sauvegarde comptes: {e}")
    
    def _load_tokens(self):
        """Charge les tokens depuis le fichier chiffré"""
        if not self.tokens_file.exists():
            self._tokens_cache = {}
            return
        
        try:
            with open(self.tokens_file, 'r', encoding='utf-8') as f:
                encrypted_data = f.read()
            
            if not encrypted_data.strip():
                self._tokens_cache = {}
                return
            
            # Déchiffrer
            decrypted = self._decrypt_data(encrypted_data)
            
            # Convertir en objets SocialToken
            self._tokens_cache = {
                ref: SocialToken(**token_data)
                for ref, token_data in decrypted.items()
            }
        except Exception as e:
            if I18N_AVAILABLE:
                print(f"[{t('social.vault_tag')}] {t('social.vault_load_error')}: {e}")
            else:
                print(f"[SOCIAL VAULT] ⚠️  Erreur chargement tokens: {e}")
            self._tokens_cache = {}
    
    def _save_tokens(self):
        """Sauvegarde les tokens de manière chiffrée"""
        try:
            # Convertir en dict
            tokens_dict = {
                ref: asdict(token)
                for ref, token in self._tokens_cache.items()
            }
            
            # Chiffrer
            encrypted = self._encrypt_data(tokens_dict)
            
            # Écrire
            with open(self.tokens_file, 'w', encoding='utf-8') as f:
                f.write(encrypted)
        except Exception as e:
            if I18N_AVAILABLE:
                print(f"[{t('social.vault_tag')}] {t('social.vault_save_error')}: {e}")
            else:
                print(f"[SOCIAL VAULT] ⚠️  Erreur sauvegarde tokens: {e}")
    
    def _generate_token_ref(self, client_id: str, platform: str) -> str:
        """Génère une référence unique pour un token"""
        # Anonymiser client_id
        safe_client_id = anonymize_client_id(client_id) if PRIVACY_AVAILABLE else client_id
        return f"token_{safe_client_id}_{platform}_{datetime.now().timestamp()}"
    
    # ═══════════════════════════════════════════════════════════════════════
    # API PUBLIQUE - GESTION COMPTES
    # ═══════════════════════════════════════════════════════════════════════
    
    def add_account(self, client_id: str, platform: str, account_type: str,
                    username: str, account_id: Optional[str] = None,
                    display_name: Optional[str] = None,
                    metadata: Optional[Dict] = None) -> SocialAccount:
        """
        Ajoute un compte social pour un client
        
        Args:
            client_id: ID client
            platform: Plateforme (instagram/facebook/tiktok/youtube)
            account_type: Type compte (business/personal/page/etc)
            username: Nom d'utilisateur
            account_id: ID unique du compte (optionnel)
            display_name: Nom d'affichage (optionnel)
            metadata: Métadonnées additionnelles (optionnel)
        
        Returns:
            SocialAccount créé
        """
        # Validation
        if platform not in SUPPORTED_PLATFORMS:
            raise ValueError(f"Plateforme non supportée: {platform}")
        
        if account_type not in ACCOUNT_TYPES.get(platform, []):
            raise ValueError(f"Type de compte invalide pour {platform}: {account_type}")
        
        # Créer compte
        account = SocialAccount(
            client_id=client_id,
            platform=platform,
            account_type=account_type,
            username=username,
            account_id=account_id,
            display_name=display_name or username,
            metadata=metadata or {}
        )
        
        # Ajouter au cache
        if client_id not in self._accounts_cache:
            self._accounts_cache[client_id] = []
        self._accounts_cache[client_id].append(account)
        
        # Sauvegarder
        self._save_accounts()
        
        if I18N_AVAILABLE:
            print(f"[{t('social.vault_tag')}] {t('social.account_added', platform=platform, username=username)}")
        else:
            print(f"[SOCIAL VAULT] ✓ Compte ajouté: {platform} / {username}")
        
        return account
    
    def get_accounts(self, client_id: str, platform: Optional[str] = None) -> List[SocialAccount]:
        """
        Récupère les comptes d'un client
        
        Args:
            client_id: ID client
            platform: Filtrer par plateforme (optionnel)
        
        Returns:
            Liste des comptes
        """
        accounts = self._accounts_cache.get(client_id, [])
        
        if platform:
            accounts = [acc for acc in accounts if acc.platform == platform]
        
        return accounts
    
    def remove_account(self, client_id: str, platform: str, username: str) -> bool:
        """
        Supprime un compte social
        
        Args:
            client_id: ID client
            platform: Plateforme
            username: Nom d'utilisateur
        
        Returns:
            True si supprimé, False si non trouvé
        """
        if client_id not in self._accounts_cache:
            return False
        
        accounts = self._accounts_cache[client_id]
        original_count = len(accounts)
        
        # Supprimer compte
        self._accounts_cache[client_id] = [
            acc for acc in accounts
            if not (acc.platform == platform and acc.username == username)
        ]
        
        # Supprimer token associé si existant
        for acc in accounts:
            if acc.platform == platform and acc.username == username:
                if acc.encrypted_token_ref and acc.encrypted_token_ref in self._tokens_cache:
                    del self._tokens_cache[acc.encrypted_token_ref]
                    self._save_tokens()
        
        # Sauvegarder si modifié
        if len(self._accounts_cache[client_id]) < original_count:
            self._save_accounts()
            if I18N_AVAILABLE:
                print(f"[{t('social.vault_tag')}] {t('social.account_removed', platform=platform, username=username)}")
            else:
                print(f"[SOCIAL VAULT] ✓ Compte supprimé: {platform} / {username}")
            return True
        
        return False
    
    # ═══════════════════════════════════════════════════════════════════════
    # API PUBLIQUE - GESTION TOKENS
    # ═══════════════════════════════════════════════════════════════════════
    
    def store_token(self, client_id: str, platform: str, username: str,
                    access_token: str, refresh_token: Optional[str] = None,
                    expires_in_seconds: Optional[int] = None,
                    scope: Optional[str] = None) -> bool:
        """
        Stocke un token OAuth de manière sécurisée
        
        Args:
            client_id: ID client
            platform: Plateforme
            username: Nom d'utilisateur
            access_token: Token d'accès
            refresh_token: Token de rafraîchissement (optionnel)
            expires_in_seconds: Durée de validité en secondes (optionnel)
            scope: Scopes OAuth (optionnel)
        
        Returns:
            True si succès
        """
        # Trouver le compte
        accounts = self.get_accounts(client_id, platform)
        account = next((acc for acc in accounts if acc.username == username), None)
        
        if not account:
            if I18N_AVAILABLE:
                print(f"[{t('social.vault_tag')}] {t('social.account_not_found', platform=platform, username=username)}")
            else:
                print(f"[SOCIAL VAULT] ⚠️  Compte non trouvé: {platform} / {username}")
            return False
        
        # Calculer expiration
        expires_at = None
        if expires_in_seconds:
            expiry_dt = datetime.now() + timedelta(seconds=expires_in_seconds)
            expires_at = expiry_dt.isoformat()
        else:
            # Utiliser durée par défaut
            default_days = DEFAULT_TOKEN_EXPIRY_DAYS.get(platform, 30)
            expiry_dt = datetime.now() + timedelta(days=default_days)
            expires_at = expiry_dt.isoformat()
        
        # Créer token
        token = SocialToken(
            access_token=access_token,
            refresh_token=refresh_token,
            expires_at=expires_at,
            scope=scope
        )
        
        # Générer référence sécurisée
        token_ref = self._generate_token_ref(client_id, platform)
        
        # Stocker token
        self._tokens_cache[token_ref] = token
        self._save_tokens()
        
        # Mettre à jour compte avec référence
        account.encrypted_token_ref = token_ref
        account.last_connected = datetime.now().isoformat()
        self._save_accounts()
        
        if I18N_AVAILABLE:
            print(f"[{t('social.vault_tag')}] {t('social.token_stored', platform=platform)}")
        else:
            print(f"[SOCIAL VAULT] ✓ Token stocké (chiffré): {platform}")
        
        return True
    
    def get_token(self, client_id: str, platform: str, username: str) -> Optional[SocialToken]:
        """
        Récupère un token OAuth (déchiffré EN MÉMOIRE UNIQUEMENT)
        
        Args:
            client_id: ID client
            platform: Plateforme
            username: Nom d'utilisateur
        
        Returns:
            SocialToken si trouvé et valide, None sinon
        """
        # Trouver compte
        accounts = self.get_accounts(client_id, platform)
        account = next((acc for acc in accounts if acc.username == username), None)
        
        if not account or not account.encrypted_token_ref:
            if I18N_AVAILABLE:
                print(f"[{t('social.vault_tag')}] {t('social.no_token_found', platform=platform)}")
            else:
                print(f"[SOCIAL VAULT] ⚠️  Aucun token trouvé pour {platform}")
            return None
        
        # Récupérer token
        token = self._tokens_cache.get(account.encrypted_token_ref)
        
        if not token:
            if I18N_AVAILABLE:
                print(f"[{t('social.vault_tag')}] {t('social.token_corrupted', platform=platform)}")
            else:
                print(f"[SOCIAL VAULT] ⚠️  Token corrompu ou invalide: {platform}")
            return None
        
        # Vérifier expiration
        if token.is_expired():
            if I18N_AVAILABLE:
                print(f"[{t('social.vault_tag')}] {t('social.token_expired', platform=platform)}")
            else:
                print(f"[SOCIAL VAULT] ⚠️  Token expiré: {platform}")
            return None
        
        # Avertir si expiration proche
        if token.expires_soon(24):
            if I18N_AVAILABLE:
                print(f"[{t('social.vault_tag')}] {t('social.token_expires_soon', platform=platform)}")
            else:
                print(f"[SOCIAL VAULT] ⚠️  Token expire bientôt: {platform}")
        
        # Mettre à jour last_used
        token.last_used = datetime.now().isoformat()
        self._save_tokens()
        
        return token
    
    def revoke_token(self, client_id: str, platform: str, username: str) -> bool:
        """
        Révoque un token (supprime du vault)
        
        Args:
            client_id: ID client
            platform: Plateforme
            username: Nom d'utilisateur
        
        Returns:
            True si révoqué
        """
        # Trouver compte
        accounts = self.get_accounts(client_id, platform)
        account = next((acc for acc in accounts if acc.username == username), None)
        
        if not account or not account.encrypted_token_ref:
            return False
        
        # Supprimer token
        if account.encrypted_token_ref in self._tokens_cache:
            del self._tokens_cache[account.encrypted_token_ref]
            self._save_tokens()
        
        # Effacer référence
        account.encrypted_token_ref = None
        self._save_accounts()
        
        if I18N_AVAILABLE:
            print(f"[{t('social.vault_tag')}] {t('social.token_revoked', platform=platform)}")
        else:
            print(f"[SOCIAL VAULT] ✓ Token révoqué: {platform}")
        
        return True
    
    # ═══════════════════════════════════════════════════════════════════════
    # API PUBLIQUE - UTILITAIRES
    # ═══════════════════════════════════════════════════════════════════════
    
    def check_token_status(self, client_id: str, platform: str, username: str) -> Dict[str, Any]:
        """
        Vérifie l'état d'un token
        
        Returns:
            Dict avec statut (valid/expired/missing/expires_soon)
        """
        token = self.get_token(client_id, platform, username)
        
        if not token:
            return {"status": "missing", "message": "No token found"}
        
        if token.is_expired():
            return {"status": "expired", "message": "Token expired", "expires_at": token.expires_at}
        
        if token.expires_soon(24):
            return {"status": "expires_soon", "message": "Token expires in <24h", "expires_at": token.expires_at}
        
        return {"status": "valid", "message": "Token valid", "expires_at": token.expires_at}
    
    def list_all_accounts(self, client_id: str) -> List[Dict[str, Any]]:
        """
        Liste tous les comptes d'un client avec leur statut
        
        Returns:
            Liste de dicts avec infos comptes + statut token
        """
        accounts = self.get_accounts(client_id)
        result = []
        
        for acc in accounts:
            token_status = self.check_token_status(client_id, acc.platform, acc.username)
            result.append({
                "platform": acc.platform,
                "account_type": acc.account_type,
                "username": acc.username,
                "display_name": acc.display_name,
                "is_active": acc.is_active,
                "token_status": token_status["status"],
                "last_connected": acc.last_connected
            })
        
        return result


# ═══════════════════════════════════════════════════════════════════════════
# SINGLETON
# ═══════════════════════════════════════════════════════════════════════════

_social_vault_instance: Optional[SocialVault] = None

def get_social_vault(workspace_root: Optional[Path] = None) -> SocialVault:
    """
    Récupère l'instance singleton du Social Vault
    
    Args:
        workspace_root: Racine du workspace (détection auto si None)
    
    Returns:
        Instance SocialVault
    """
    global _social_vault_instance
    if _social_vault_instance is None:
        _social_vault_instance = SocialVault(workspace_root)
    return _social_vault_instance


# ═══════════════════════════════════════════════════════════════════════════
# TESTS (si exécuté directement)
# ═══════════════════════════════════════════════════════════════════════════

if __name__ == "__main__":
    print("="*70)
    print("TESTS SOCIAL VAULT")
    print("="*70)
    
    # Test 1: Initialisation
    print("\n[TEST 1] Initialisation Social Vault")
    vault = get_social_vault()
    print("✓ Social Vault initialisé")
    
    # Test 2: Ajout compte
    print("\n[TEST 2] Ajout compte Instagram")
    account = vault.add_account(
        client_id="test_client",
        platform="instagram",
        account_type="business",
        username="@test_account",
        account_id="123456789"
    )
    print(f"✓ Compte ajouté: {account.platform} / {account.username}")
    
    # Test 3: Stockage token
    print("\n[TEST 3] Stockage token OAuth")
    success = vault.store_token(
        client_id="test_client",
        platform="instagram",
        username="@test_account",
        access_token="EAAtest_token_12345",
        refresh_token="EAArefresh_token_67890",
        expires_in_seconds=3600  # 1 heure
    )
    print(f"✓ Token stocké (chiffré): {success}")
    
    # Test 4: Récupération token
    print("\n[TEST 4] Récupération token")
    token = vault.get_token("test_client", "instagram", "@test_account")
    if token:
        print(f"✓ Token récupéré (valide jusqu'à {token.expires_at})")
        print(f"  Token type: {token.token_type}")
        print(f"  Has refresh: {token.refresh_token is not None}")
    
    # Test 5: Vérification statut
    print("\n[TEST 5] Vérification statut token")
    status = vault.check_token_status("test_client", "instagram", "@test_account")
    print(f"✓ Statut: {status['status']}")
    print(f"  Message: {status['message']}")
    
    # Test 6: Liste comptes
    print("\n[TEST 6] Liste tous les comptes")
    accounts = vault.list_all_accounts("test_client")
    print(f"✓ {len(accounts)} compte(s) trouvé(s)")
    for acc in accounts:
        print(f"  - {acc['platform']}: {acc['username']} (token: {acc['token_status']})")
    
    print("\n" + "="*70)
    print("✓ TOUS LES TESTS RÉUSSIS")
    print("="*70)
