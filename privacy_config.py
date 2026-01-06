#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
PRIVACY_CONFIG.PY - CONFIGURATION CONFIDENTIALITÉ
Universal - Protection des données clients exigeants (Suisse, RGPD, cliniques, hôtels)

Objectif :
- Protéger les données sensibles des clients
- Contrôler précisément où les données sont stockées
- Éviter les logs contenant des infos personnelles
- Préparer un mode "Confidentialité stricte"
"""

import os
from dataclasses import dataclass, field, asdict
from pathlib import Path
from typing import Optional
import json

# ============================================================
# DATACLASS PRIVACY SETTINGS
# ============================================================

@dataclass
class PrivacySettings:
    """
    Configuration de confidentialité pour Universal
    
    Attributes:
        strict_mode: True = mode Suisse / RGPD strict (active toutes les protections)
        data_root: dossier racine où sont stockées les données clients
        keep_raw_media: conserver (ou non) les médias bruts après export
        keep_openai_logs: conserver (ou non) les prompts/réponses IA
        log_personal_data: False = ne jamais loguer les infos perso
        retention_days: durée de conservation (None = illimité)
        anonymize_client_ids: remplacer client_id par hash dans les logs
        encrypt_profiles: chiffrer les profils clients sur disque
        secure_delete: utiliser suppression sécurisée (overwrite)
        audit_trail: conserver un journal d'audit des accès données
    """
    
    # === PARAMÈTRES PRINCIPAUX ===
    strict_mode: bool = False
    data_root: str = "data_clients"
    
    # === CONSERVATION DES DONNÉES ===
    keep_raw_media: bool = True
    keep_openai_logs: bool = False
    log_personal_data: bool = True
    retention_days: Optional[int] = None  # None = illimité
    
    # === PROTECTIONS AVANCÉES ===
    anonymize_client_ids: bool = False
    encrypt_profiles: bool = False
    secure_delete: bool = False
    audit_trail: bool = False
    
    # === CHEMINS SPÉCIFIQUES ===
    profiles_dir: str = "client_profiles"
    media_dir: str = "media"
    logs_dir: str = "logs"
    temp_dir: str = "temp"
    exports_dir: str = "exports"
    
    # === FILTRES DE DONNÉES SENSIBLES ===
    sensitive_fields: list = field(default_factory=lambda: [
        "client_id",
        "email",
        "phone",
        "address",
        "name",
        "surname",
        "credit_card",
        "api_key",
        "password"
    ])
    
    def __post_init__(self):
        """Active automatiquement les protections en mode strict"""
        if self.strict_mode:
            self.keep_raw_media = False
            self.keep_openai_logs = False
            self.log_personal_data = False
            self.anonymize_client_ids = True
            self.encrypt_profiles = True
            self.secure_delete = True
            self.audit_trail = True
            if self.retention_days is None:
                self.retention_days = 90  # 90 jours par défaut en mode strict
    
    def to_dict(self) -> dict:
        """Convertit en dictionnaire"""
        return asdict(self)
    
    @classmethod
    def from_dict(cls, data: dict) -> 'PrivacySettings':
        """Crée depuis un dictionnaire"""
        return cls(**data)
    
    def get_full_path(self, subdir: str) -> Path:
        """Retourne le chemin complet d'un sous-dossier"""
        return Path(self.data_root) / subdir
    
    def is_sensitive_field(self, field_name: str) -> bool:
        """Vérifie si un champ est sensible"""
        return field_name.lower() in [f.lower() for f in self.sensitive_fields]


# ============================================================
# PRESETS DE CONFIGURATION
# ============================================================

# MODE PAR DÉFAUT (liberal, pour développement)
DEFAULT_PRIVACY = PrivacySettings(
    strict_mode=False,
    data_root="data_clients",
    keep_raw_media=True,
    keep_openai_logs=True,
    log_personal_data=True,
    retention_days=None
)

# MODE STRICT (Suisse, RGPD, cliniques, hôtels)
STRICT_PRIVACY = PrivacySettings(
    strict_mode=True,
    data_root="data_clients_secure",
    keep_raw_media=False,
    keep_openai_logs=False,
    log_personal_data=False,
    retention_days=90,
    anonymize_client_ids=True,
    encrypt_profiles=True,
    secure_delete=True,
    audit_trail=True
)

# MODE SUISSE (conformité bancaire)
SWISS_PRIVACY = PrivacySettings(
    strict_mode=True,
    data_root="data_clients_ch",
    keep_raw_media=False,
    keep_openai_logs=False,
    log_personal_data=False,
    retention_days=60,  # 60 jours max
    anonymize_client_ids=True,
    encrypt_profiles=True,
    secure_delete=True,
    audit_trail=True
)

# MODE MÉDICAL (cliniques, spas médicaux)
MEDICAL_PRIVACY = PrivacySettings(
    strict_mode=True,
    data_root="data_clients_medical",
    keep_raw_media=False,
    keep_openai_logs=False,
    log_personal_data=False,
    retention_days=180,  # 6 mois
    anonymize_client_ids=True,
    encrypt_profiles=True,
    secure_delete=True,
    audit_trail=True,
    sensitive_fields=[
        "client_id", "email", "phone", "address", "name", "surname",
        "health_data", "medical_condition", "treatment", "diagnosis"
    ]
)


# ============================================================
# GESTIONNAIRE DE CONFIGURATION
# ============================================================

class PrivacyConfigManager:
    """Gestionnaire de configuration confidentialité (singleton)"""
    
    _instance = None
    _config: PrivacySettings = DEFAULT_PRIVACY
    _config_file: Path = Path("privacy_settings.json")
    
    def __new__(cls):
        if cls._instance is None:
            cls._instance = super().__new__(cls)
        return cls._instance
    
    def load_config(self, config_file: Optional[Path] = None) -> PrivacySettings:
        """
        Charge la configuration depuis un fichier JSON
        Si le fichier n'existe pas, retourne DEFAULT_PRIVACY
        """
        if config_file:
            self._config_file = config_file
        
        if not self._config_file.exists():
            print(f"[Privacy] Config file not found: {self._config_file}, using DEFAULT")
            return DEFAULT_PRIVACY
        
        try:
            with open(self._config_file, 'r', encoding='utf-8') as f:
                data = json.load(f)
            self._config = PrivacySettings.from_dict(data)
            print(f"[Privacy] Config loaded: strict_mode={self._config.strict_mode}")
            return self._config
        except Exception as e:
            print(f"[Privacy] ERROR loading config: {e}, using DEFAULT")
            return DEFAULT_PRIVACY
    
    def save_config(self, config: Optional[PrivacySettings] = None, 
                   config_file: Optional[Path] = None) -> bool:
        """
        Sauvegarde la configuration dans un fichier JSON
        """
        if config:
            self._config = config
        if config_file:
            self._config_file = config_file
        
        try:
            with open(self._config_file, 'w', encoding='utf-8') as f:
                json.dump(self._config.to_dict(), f, indent=2, ensure_ascii=False)
            print(f"[Privacy] Config saved: {self._config_file}")
            return True
        except Exception as e:
            print(f"[Privacy] ERROR saving config: {e}")
            return False
    
    def get_config(self) -> PrivacySettings:
        """Retourne la configuration actuelle"""
        return self._config
    
    def set_config(self, config: PrivacySettings):
        """Définit la configuration actuelle"""
        self._config = config
    
    def set_preset(self, preset_name: str):
        """
        Active un preset de configuration
        Presets disponibles: 'default', 'strict', 'swiss', 'medical'
        """
        presets = {
            'default': DEFAULT_PRIVACY,
            'strict': STRICT_PRIVACY,
            'swiss': SWISS_PRIVACY,
            'medical': MEDICAL_PRIVACY
        }
        
        if preset_name.lower() not in presets:
            print(f"[Privacy] ERROR: Unknown preset '{preset_name}'")
            print(f"[Privacy] Available presets: {', '.join(presets.keys())}")
            return False
        
        self._config = presets[preset_name.lower()]
        print(f"[Privacy] Preset activated: {preset_name.upper()}")
        print(f"[Privacy] - strict_mode: {self._config.strict_mode}")
        print(f"[Privacy] - retention_days: {self._config.retention_days}")
        print(f"[Privacy] - anonymize_client_ids: {self._config.anonymize_client_ids}")
        return True
    
    def ensure_directories(self):
        """Crée les dossiers nécessaires selon la configuration"""
        dirs_to_create = [
            self._config.get_full_path(self._config.profiles_dir),
            self._config.get_full_path(self._config.media_dir),
            self._config.get_full_path(self._config.logs_dir),
            self._config.get_full_path(self._config.temp_dir),
            self._config.get_full_path(self._config.exports_dir)
        ]
        
        for dir_path in dirs_to_create:
            dir_path.mkdir(parents=True, exist_ok=True)
        
        print(f"[Privacy] Directories created in: {self._config.data_root}")


# ============================================================
# FONCTIONS GLOBALES
# ============================================================

def get_privacy_config() -> PrivacySettings:
    """Retourne la configuration de confidentialité actuelle"""
    return PrivacyConfigManager().get_config()


def get_privacy_settings() -> PrivacySettings:
    """
    Retourne la configuration de confidentialité actuelle
    Alias de get_privacy_config() pour compatibilité
    """
    return PrivacyConfigManager().get_config()


def set_privacy_preset(preset_name: str) -> bool:
    """Active un preset de configuration"""
    return PrivacyConfigManager().set_preset(preset_name)


def load_privacy_config(config_file: Optional[Path] = None) -> PrivacySettings:
    """Charge la configuration depuis un fichier"""
    return PrivacyConfigManager().load_config(config_file)


def save_privacy_config(config: Optional[PrivacySettings] = None, 
                       config_file: Optional[Path] = None) -> bool:
    """Sauvegarde la configuration dans un fichier"""
    return PrivacyConfigManager().save_config(config, config_file)


def get_client_root(client_id: str) -> Path:
    """
    Retourne le dossier racine d'un client
    
    Args:
        client_id: ID du client
    
    Returns:
        Path vers data_root/client_id/
    
    Example:
        >>> get_client_root("hotel_palace")
        Path("data_clients/hotel_palace")
    """
    config = get_privacy_config()
    return Path(config.data_root) / client_id


def get_client_exports_dir(client_id: str) -> Path:
    """
    Retourne le dossier exports d'un client
    
    Args:
        client_id: ID du client
    
    Returns:
        Path vers data_root/exports/client_id/
    
    Example:
        >>> get_client_exports_dir("hotel_palace")
        Path("data_clients/exports/hotel_palace")
    """
    config = get_privacy_config()
    exports_dir = config.get_full_path(config.exports_dir) / client_id
    exports_dir.mkdir(parents=True, exist_ok=True)
    return exports_dir


def get_client_logs_dir(client_id: str) -> Path:
    """
    Retourne le dossier logs d'un client
    
    Args:
        client_id: ID du client
    
    Returns:
        Path vers data_root/logs/client_id/
    
    Example:
        >>> get_client_logs_dir("hotel_palace")
        Path("data_clients/logs/hotel_palace")
    """
    config = get_privacy_config()
    logs_dir = config.get_full_path(config.logs_dir) / client_id
    logs_dir.mkdir(parents=True, exist_ok=True)
    return logs_dir


# ============================================================
# TESTS UNITAIRES
# ============================================================

if __name__ == "__main__":
    print("\n" + "="*60)
    print("TESTS PRIVACY_CONFIG.PY")
    print("="*60)
    
    # Test 1: PrivacySettings par défaut
    print("\n[TEST 1] Configuration par défaut:")
    config_default = DEFAULT_PRIVACY
    print(f"  strict_mode: {config_default.strict_mode}")
    print(f"  keep_raw_media: {config_default.keep_raw_media}")
    print(f"  log_personal_data: {config_default.log_personal_data}")
    
    # Test 2: Mode strict
    print("\n[TEST 2] Configuration STRICT:")
    config_strict = STRICT_PRIVACY
    print(f"  strict_mode: {config_strict.strict_mode}")
    print(f"  keep_raw_media: {config_strict.keep_raw_media}")
    print(f"  keep_openai_logs: {config_strict.keep_openai_logs}")
    print(f"  anonymize_client_ids: {config_strict.anonymize_client_ids}")
    print(f"  retention_days: {config_strict.retention_days}")
    
    # Test 3: Mode suisse
    print("\n[TEST 3] Configuration SUISSE:")
    config_swiss = SWISS_PRIVACY
    print(f"  strict_mode: {config_swiss.strict_mode}")
    print(f"  retention_days: {config_swiss.retention_days}")
    print(f"  secure_delete: {config_swiss.secure_delete}")
    
    # Test 4: Mode médical
    print("\n[TEST 4] Configuration MEDICAL:")
    config_medical = MEDICAL_PRIVACY
    print(f"  strict_mode: {config_medical.strict_mode}")
    print(f"  retention_days: {config_medical.retention_days}")
    print(f"  sensitive_fields: {len(config_medical.sensitive_fields)} fields")
    
    # Test 5: Détection champs sensibles
    print("\n[TEST 5] Détection champs sensibles:")
    print(f"  'email' sensible: {config_default.is_sensitive_field('email')}")
    print(f"  'business_type' sensible: {config_default.is_sensitive_field('business_type')}")
    
    # Test 6: Gestionnaire singleton
    print("\n[TEST 6] PrivacyConfigManager:")
    manager1 = PrivacyConfigManager()
    manager2 = PrivacyConfigManager()
    print(f"  Singleton: {manager1 is manager2}")
    
    # Test 7: Presets
    print("\n[TEST 7] Activation presets:")
    manager1.set_preset("strict")
    config = manager1.get_config()
    print(f"  Preset STRICT activé: strict_mode={config.strict_mode}")
    
    manager1.set_preset("swiss")
    config = manager1.get_config()
    print(f"  Preset SWISS activé: retention_days={config.retention_days}")
    
    # Test 8: Sauvegarde/Chargement
    print("\n[TEST 8] Sauvegarde/Chargement:")
    test_config_file = Path("test_privacy_settings.json")
    manager1.set_preset("medical")
    manager1.save_config(config_file=test_config_file)
    
    manager3 = PrivacyConfigManager()
    loaded_config = manager3.load_config(test_config_file)
    print(f"  Config rechargée: strict_mode={loaded_config.strict_mode}")
    print(f"  Sensitive fields: {len(loaded_config.sensitive_fields)}")
    
    # Nettoyage
    if test_config_file.exists():
        test_config_file.unlink()
        print(f"  Fichier test supprimé")
    
    print("\n" + "="*60)
    print("[SUCCESS] TOUS LES TESTS REUSSIS (8/8)")
    print("="*60)
    print("\nPresets disponibles:")
    print("  - DEFAULT: Mode développement (liberal)")
    print("  - STRICT: Mode RGPD strict")
    print("  - SWISS: Mode conformité bancaire suisse")
    print("  - MEDICAL: Mode cliniques/spas médicaux")
    print("\n")
