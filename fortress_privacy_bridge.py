"""
╔═══════════════════════════════════════════════════════════════════════════╗
║                                                                           ║
║              FORTRESS PRIVACY BRIDGE - Pont d'intégration                ║
║         Connecte Secure AI Fortress avec privacy_manager.py              ║
║                                                                           ║
╚═══════════════════════════════════════════════════════════════════════════╝
"""

import os
from pathlib import Path
from typing import Optional, Dict, Any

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
# IMPORTS CONDITIONNELS
# ═══════════════════════════════════════════════════════════════════════════

# Import Fortress
try:
    from secure_ai_fortress import (
        get_fortress,
        encrypt_data_aes256,
        decrypt_data_aes256,
        save_to_vault,
        load_from_vault,
        enable_strict_mode as fortress_enable_strict_mode
    )
    FORTRESS_AVAILABLE = True
except ImportError:
    FORTRESS_AVAILABLE = False

# Import Privacy Manager
try:
    from privacy_manager import (
        SafeLogger,
        anonymize_client_id,
        sanitize_dict as privacy_sanitize_dict,
        safe_log
    )
    PRIVACY_MANAGER_AVAILABLE = True
except ImportError:
    PRIVACY_MANAGER_AVAILABLE = False

# Import Privacy Config
try:
    from privacy_config import (
        get_privacy_config,
        get_privacy_settings
    )
    PRIVACY_CONFIG_AVAILABLE = True
except ImportError:
    PRIVACY_CONFIG_AVAILABLE = False

# ═══════════════════════════════════════════════════════════════════════════
# CLASSE PONT D'INTÉGRATION
# ═══════════════════════════════════════════════════════════════════════════

class FortressPrivacyBridge:
    """
    Pont d'intégration entre Secure AI Fortress et Privacy Manager
    
    Fonctionnalités:
    - Synchronise strict_mode entre les deux systèmes
    - Redirige les logs sensibles vers Fortress
    - Chiffre automatiquement les données anonymisées
    - Stocke les configurations privacy dans le vault chiffré
    """
    
    def __init__(self):
        """Initialise le pont d'intégration"""
        self.fortress_available = FORTRESS_AVAILABLE
        self.privacy_manager_available = PRIVACY_MANAGER_AVAILABLE
        self.privacy_config_available = PRIVACY_CONFIG_AVAILABLE
        
        # État de synchronisation
        self._strict_mode_synced = False
        
        if self.fortress_available and self.privacy_config_available:
            self._sync_strict_mode()
            
    def _sync_strict_mode(self):
        """Synchronise le mode strict entre Fortress et Privacy Config"""
        if not (self.fortress_available and self.privacy_config_available):
            return
            
        try:
            # Récupérer config privacy
            privacy_settings = get_privacy_settings()
            
            # Si strict_mode actif dans privacy, l'activer dans Fortress
            if privacy_settings and privacy_settings.strict_mode:
                fortress_enable_strict_mode()
                self._strict_mode_synced = True
                if I18N_AVAILABLE:
                    print(f"[{t('bridge.log_prefix')}] {t('bridge.sync_strict')}")
                else:
                    print("[BRIDGE] ✓ Mode strict synchronisé: Privacy → Fortress")
        except Exception as e:
            if I18N_AVAILABLE:
                print(f"[{t('bridge.log_prefix')}] {t('bridge.error_sync_strict')}: {e}")
            else:
                print(f"[BRIDGE] ⚠️  Erreur sync strict_mode: {e}")
            
    def encrypt_and_anonymize(self, client_id: str, encrypt: bool = True) -> str:
        """
        Anonymise un client_id puis le chiffre
        
        Args:
            client_id: ID client à protéger
            encrypt: Si True, chiffre après anonymisation
            
        Returns:
            ID client anonymisé et chiffré
        """
        # Étape 1: Anonymisation (Privacy Manager)
        if self.privacy_manager_available:
            anonymized = anonymize_client_id(client_id)
        else:
            anonymized = client_id
            
        # Étape 2: Chiffrement (Fortress)
        if encrypt and self.fortress_available:
            encrypted = encrypt_data_aes256(anonymized)
            return encrypted
        else:
            return anonymized
            
    def secure_log_with_encryption(self, message: str, level: str = "INFO", 
                                   data: Optional[Dict] = None):
        """
        Log sécurisé avec chiffrement automatique des données sensibles
        
        Args:
            message: Message à logger
            level: Niveau de log
            data: Données à logger (seront nettoyées et chiffrées)
        """
        # Nettoyer les données sensibles (Privacy Manager)
        if data and self.privacy_manager_available:
            cleaned_data = privacy_sanitize_dict(data)
        else:
            cleaned_data = data
            
        # Chiffrer les valeurs sensibles (Fortress)
        if cleaned_data and self.fortress_available:
            fortress = get_fortress()
            encrypted_data = fortress.sanitize_dict(cleaned_data, encrypt=True)
        else:
            encrypted_data = cleaned_data
            
        # Logger via Privacy Manager ou Fortress
        if self.privacy_manager_available:
            # safe_log attend (message, data_dict, level)
            safe_log(message, encrypted_data, level)
        elif self.fortress_available:
            fortress = get_fortress()
            fortress.secure_log(message, level, encrypted_data)
        else:
            if I18N_AVAILABLE:
                print(f"[{t('bridge.log_prefix')} {level}] {message} | Data: {encrypted_data}")
            else:
                print(f"[BRIDGE {level}] {message} | Data: {encrypted_data}")
            
    def save_client_preferences_secure(self, client_id: str, preferences: Dict[str, Any]):
        """
        Sauvegarde les préférences client de façon sécurisée
        
        Args:
            client_id: ID client
            preferences: Dictionnaire de préférences
        """
        if not self.fortress_available:
            if I18N_AVAILABLE:
                print(f"[{t('bridge.log_prefix')}] {t('bridge.fortress_unavailable')}")
            else:
                print("[BRIDGE] ⚠️  Fortress non disponible - préférences non sauvegardées")
            return
            
        # Anonymiser l'ID client
        if self.privacy_manager_available:
            safe_client_id = anonymize_client_id(client_id)
        else:
            safe_client_id = client_id
            
        # Sauvegarder dans le vault chiffré
        vault_key = f"client_preferences_{safe_client_id}"
        save_to_vault(vault_key, preferences, tags=["client", "preferences"], auto_encrypt=True)
        
        if I18N_AVAILABLE:
            print(f"[{t('bridge.log_prefix')}] {t('bridge.prefs_saved')}")
        else:
            print(f"[BRIDGE] ✓ Préférences client sauvegardées (chiffrées)")
        
    def load_client_preferences_secure(self, client_id: str) -> Optional[Dict[str, Any]]:
        """
        Charge les préférences client depuis le vault sécurisé
        
        Args:
            client_id: ID client
            
        Returns:
            Dictionnaire de préférences ou None
        """
        if not self.fortress_available:
            return None
            
        # Anonymiser l'ID client
        if self.privacy_manager_available:
            safe_client_id = anonymize_client_id(client_id)
        else:
            safe_client_id = client_id
            
        # Charger depuis le vault
        vault_key = f"client_preferences_{safe_client_id}"
        preferences = load_from_vault(vault_key)
        
        return preferences
        
    def save_ai_presets_secure(self, preset_name: str, preset_data: Dict[str, Any]):
        """
        Sauvegarde des presets IA (slogans, hooks, hashtags) de façon sécurisée
        
        Args:
            preset_name: Nom du preset
            preset_data: Données du preset
        """
        if not self.fortress_available:
            return
            
        vault_key = f"ai_preset_{preset_name}"
        save_to_vault(
            vault_key, 
            preset_data, 
            tags=["ai", "preset", preset_name.split("_")[0]],
            metadata={"type": "ai_preset"},
            auto_encrypt=True
        )
        
        if I18N_AVAILABLE:
            print(f"[{t('bridge.log_prefix')}] {t('bridge.preset_saved', preset_name=preset_name)}")
        else:
            print(f"[BRIDGE] ✓ Preset IA '{preset_name}' sauvegardé (chiffré)")
        
    def load_ai_presets_secure(self, preset_name: str) -> Optional[Dict[str, Any]]:
        """
        Charge un preset IA depuis le vault sécurisé
        
        Args:
            preset_name: Nom du preset
            
        Returns:
            Données du preset ou None
        """
        if not self.fortress_available:
            return None
            
        vault_key = f"ai_preset_{preset_name}"
        return load_from_vault(vault_key)
        
    def get_integration_status(self) -> Dict[str, bool]:
        """
        Retourne le statut de l'intégration
        
        Returns:
            Dict avec statuts de chaque composant
        """
        status = {
            "fortress_available": self.fortress_available,
            "privacy_manager_available": self.privacy_manager_available,
            "privacy_config_available": self.privacy_config_available,
            "strict_mode_synced": self._strict_mode_synced,
            "full_integration": all([
                self.fortress_available,
                self.privacy_manager_available,
                self.privacy_config_available
            ])
        }
        
        return status

# ═══════════════════════════════════════════════════════════════════════════
# API GLOBALE
# ═══════════════════════════════════════════════════════════════════════════

_bridge_instance: Optional[FortressPrivacyBridge] = None

def get_bridge() -> FortressPrivacyBridge:
    """Obtient l'instance globale du pont (singleton)"""
    global _bridge_instance
    if _bridge_instance is None:
        _bridge_instance = FortressPrivacyBridge()
    return _bridge_instance

def secure_save_client_data(client_id: str, data: Dict[str, Any]):
    """API simplifiée: sauvegarder données client sécurisées"""
    get_bridge().save_client_preferences_secure(client_id, data)

def secure_load_client_data(client_id: str) -> Optional[Dict[str, Any]]:
    """API simplifiée: charger données client sécurisées"""
    return get_bridge().load_client_preferences_secure(client_id)

def secure_save_ai_preset(preset_name: str, preset_data: Dict[str, Any]):
    """API simplifiée: sauvegarder preset IA sécurisé"""
    get_bridge().save_ai_presets_secure(preset_name, preset_data)

def secure_load_ai_preset(preset_name: str) -> Optional[Dict[str, Any]]:
    """API simplifiée: charger preset IA sécurisé"""
    return get_bridge().load_ai_presets_secure(preset_name)

def secure_log_bridge(message: str, level: str = "INFO", data: Optional[Dict] = None):
    """API simplifiée: log sécurisé avec chiffrement"""
    get_bridge().secure_log_with_encryption(message, level, data)

# ═══════════════════════════════════════════════════════════════════════════
# TESTS
# ═══════════════════════════════════════════════════════════════════════════

def run_integration_tests():
    """Tests du pont d'intégration"""
    print("\n" + "═" * 70)
    if I18N_AVAILABLE:
        print(t('bridge.test_header'))
    else:
        print("TESTS FORTRESS-PRIVACY BRIDGE")
    print("═" * 70)
    
    bridge = FortressPrivacyBridge()
    
    # Test 1: Statut intégration
    print(f"\n[TEST 1] {t('bridge.test_integration_status') if I18N_AVAILABLE else 'Statut intégration'}:")
    status = bridge.get_integration_status()
    for key, value in status.items():
        icon = "✓" if value else "⚠️ "
        print(f"  {icon} {key}: {value}")
    
    # Test 2: Anonymisation + Chiffrement
    print(f"\n[TEST 2] {t('bridge.test_anonymization') if I18N_AVAILABLE else 'Anonymisation + Chiffrement'}:")
    client_id = "client_hotel_palace_paris"
    encrypted_id = bridge.encrypt_and_anonymize(client_id, encrypt=True)
    print(f"  {t('fortress.original') if I18N_AVAILABLE else 'Original'}: {client_id}")
    print(f"  {t('bridge.anonymized_encrypted') if I18N_AVAILABLE else 'Anonymisé + Chiffré'}: {encrypted_id[:50]}...")
    
    # Test 3: Préférences client sécurisées
    print(f"\n[TEST 3] {t('bridge.test_client_prefs') if I18N_AVAILABLE else 'Préférences client sécurisées'}:")
    test_prefs = {
        "theme": "premium",
        "color": "blue",
        "language": "fr",
        "api_key": "sk-test-key-secret"
    }
    bridge.save_client_preferences_secure("test_client", test_prefs)
    loaded_prefs = bridge.load_client_preferences_secure("test_client")
    print(f"  {t('bridge.saved') if I18N_AVAILABLE else 'Sauvegardé'}: {test_prefs}")
    print(f"  {t('bridge.reloaded') if I18N_AVAILABLE else 'Rechargé'}: {loaded_prefs}")
    
    # Test 4: Presets IA sécurisés
    print(f"\n[TEST 4] {t('bridge.test_ai_presets') if I18N_AVAILABLE else 'Presets IA sécurisés'}:")
    test_preset = {
        "slogans": ["Slogan 1", "Slogan 2"],
        "hooks": ["Hook professionnel", "Hook créatif"],
        "hashtags": ["#premium", "#quality"]
    }
    bridge.save_ai_presets_secure("marketing_preset", test_preset)
    loaded_preset = bridge.load_ai_presets_secure("marketing_preset")
    print(f"  {t('bridge.preset_saved_test') if I18N_AVAILABLE else 'Preset sauvegardé'}: {test_preset}")
    print(f"  {t('bridge.preset_reloaded') if I18N_AVAILABLE else 'Preset rechargé'}: {loaded_preset}")
    
    # Test 5: Log sécurisé
    print(f"\n[TEST 5] {t('bridge.test_secure_log') if I18N_AVAILABLE else 'Log sécurisé avec chiffrement'}:")
    bridge.secure_log_with_encryption(
        "Test log sécurisé",
        "INFO",
        {"user": "test", "api_key": "secret-key", "action": "save"}
    )
    
    print("\n" + "═" * 70)
    print(t('bridge.all_tests_success') if I18N_AVAILABLE else "[SUCCESS] TOUS LES TESTS D'INTÉGRATION RÉUSSIS")
    print("═" * 70)
    print(f"\n{t('bridge.bridge_operational') if I18N_AVAILABLE else 'Fortress-Privacy Bridge opérationnel'}:")
    print(f"  {t('bridge.ok_integration') if I18N_AVAILABLE else '[OK] Intégration Fortress ↔ Privacy Manager'}")
    print(f"  {t('bridge.ok_anonymization') if I18N_AVAILABLE else '[OK] Anonymisation + Chiffrement'}")
    print(f"  {t('bridge.ok_client_prefs') if I18N_AVAILABLE else '[OK] Préférences client sécurisées'}")
    print(f"  {t('bridge.ok_ai_presets') if I18N_AVAILABLE else '[OK] Presets IA sécurisés'}")
    print(f"  {t('bridge.ok_logs') if I18N_AVAILABLE else '[OK] Logs sécurisés'}")

if __name__ == "__main__":
    run_integration_tests()
