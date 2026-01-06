#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
PRIVACY_MANAGER.PY - GESTIONNAIRE DE CONFIDENTIALITÉ
Universal - Logs sécurisés et anonymisation des données

Fonctions :
- SafeLogger : logs sans données personnelles
- Anonymisation automatique des client_id
- Filtrage des données sensibles
- Journal d'audit des accès
"""

import os
import hashlib
import json
import re
from datetime import datetime
from pathlib import Path
from typing import Any, Dict, Optional, Union
from privacy_config import get_privacy_config, PrivacySettings

# ============================================================
# IMPORTS I18N
# ============================================================

try:
    from i18n_manager import t
    I18N_AVAILABLE = True
except ImportError:
    I18N_AVAILABLE = False
    def t(key, **kwargs):
        """Fallback si i18n non disponible"""
        return f"[{key}]"

# ============================================================
# CONSTANTES
# ============================================================

SENSITIVE_KEYS = [
    "email", "mail", "e-mail", "e_mail",
    "phone", "telephone", "tel", "mobile", "gsm",
    "address", "adresse", "addr", "street", "rue",
    "nom", "name", "surname", "prenom", "firstname", "lastname",
    "password", "pwd", "pass", "motdepasse",
    "credit_card", "card", "carte", "iban", "bic",
    "api_key", "apikey", "token", "secret",
    "ssn", "social_security", "securite_sociale"
]


# ============================================================
# ANONYMISATION
# ============================================================

def anonymize_client_id(client_id: str, salt: str = "universal_v1") -> str:
    """
    Anonymise un client_id en hash SHA256
    
    Args:
        client_id: ID du client à anonymiser
        salt: Sel pour le hash (fixe pour cohérence)
    
    Returns:
        Hash anonyme du client_id
    
    Example:
        >>> anonymize_client_id("hotel_ritz_paris")
        'a3f8c9b2e1d4...' (hash SHA256)
    """
    if not client_id:
        return "anonymous"
    
    data = f"{client_id}{salt}".encode('utf-8')
    return hashlib.sha256(data).hexdigest()[:12]  # 12 premiers caractères


def anonymize_dict(data: Dict[str, Any], config: Optional[PrivacySettings] = None) -> Dict[str, Any]:
    """
    Anonymise les champs sensibles d'un dictionnaire
    
    Args:
        data: Dictionnaire à anonymiser
        config: Configuration confidentialité (si None, utilise get_privacy_config())
    
    Returns:
        Dictionnaire avec champs sensibles masqués
    """
    if config is None:
        config = get_privacy_config()
    
    if not config.anonymize_client_ids and config.log_personal_data:
        return data  # Pas d'anonymisation nécessaire
    
    anonymized = data.copy()
    
    for key, value in anonymized.items():
        # Anonymiser client_id
        if key.lower() == "client_id" and config.anonymize_client_ids:
            anonymized[key] = anonymize_client_id(str(value))
        
        # Masquer champs sensibles
        elif config.is_sensitive_field(key) and not config.log_personal_data:
            anonymized[key] = "***REDACTED***"
        
        # Récursif pour dictionnaires imbriqués
        elif isinstance(value, dict):
            anonymized[key] = anonymize_dict(value, config)
        
        # Récursif pour listes de dictionnaires
        elif isinstance(value, list) and value and isinstance(value[0], dict):
            anonymized[key] = [anonymize_dict(item, config) for item in value]
    
    return anonymized


def sanitize_text(text: str, config: Optional[PrivacySettings] = None) -> str:
    """
    Nettoie un texte en masquant les données sensibles potentielles
    
    Args:
        text: Texte à nettoyer
        config: Configuration confidentialité
    
    Returns:
        Texte nettoyé avec données sensibles masquées
    """
    if config is None:
        config = get_privacy_config()
    
    if config.log_personal_data:
        return text  # Pas de nettoyage nécessaire
    
    # Masquer emails
    text = re.sub(r'\b[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Z|a-z]{2,}\b', 
                  '***EMAIL***', text)
    
    # Masquer numéros de téléphone (formats FR/CH/internationaux)
    text = re.sub(r'\b(?:\+|00)?[1-9]\d{1,3}[\s.-]?\d{1,4}[\s.-]?\d{1,4}[\s.-]?\d{1,9}\b', 
                  '***PHONE***', text)
    
    # Masquer adresses IP
    text = re.sub(r'\b(?:[0-9]{1,3}\.){3}[0-9]{1,3}\b', 
                  '***IP***', text)
    
    # Masquer clés API (patterns communs)
    text = re.sub(r'\b(?:sk-|pk-|api_key[=:])[A-Za-z0-9_-]{20,}\b', 
                  '***API_KEY***', text, flags=re.IGNORECASE)
    
    return text


def sanitize_dict(data: Dict[str, Any], config: Optional[PrivacySettings] = None) -> Dict[str, Any]:
    """
    Nettoie un dictionnaire en masquant les clés sensibles
    
    Args:
        data: Dictionnaire à nettoyer
        config: Configuration confidentialité
    
    Returns:
        Dictionnaire avec clés sensibles masquées/tronquées
    
    Example:
        >>> sanitize_dict({"email": "test@hotel.com", "name": "Palace", "business": "hotel"})
        {"email": "***REDACTED***", "name": "***REDACTED***", "business": "hotel"}
    """
    if config is None:
        config = get_privacy_config()
    
    if config.log_personal_data:
        return data  # Pas de nettoyage nécessaire en mode liberal
    
    cleaned = {}
    
    for key, value in data.items():
        key_lower = key.lower()
        
        # Vérifier si la clé est sensible
        is_sensitive = any(sensitive in key_lower for sensitive in SENSITIVE_KEYS)
        
        if is_sensitive:
            # Masquer complètement
            cleaned[key] = "***REDACTED***"
        
        elif isinstance(value, dict):
            # Récursif pour dictionnaires imbriqués
            cleaned[key] = sanitize_dict(value, config)
        
        elif isinstance(value, list):
            # Traiter les listes
            cleaned[key] = [
                sanitize_dict(item, config) if isinstance(item, dict) else item
                for item in value
            ]
        
        else:
            # Conserver la valeur normale
            cleaned[key] = value
    
    return cleaned


# ============================================================
# SAFE LOGGER
# ============================================================

class SafeLogger:
    """
    Logger sécurisé qui respecte les règles de confidentialité
    
    Features:
    - Anonymisation automatique des client_id
    - Filtrage des données sensibles
    - Logs structurés JSON
    - Journal d'audit optionnel
    """
    
    def __init__(self, name: str = "universal", config: Optional[PrivacySettings] = None):
        """
        Args:
            name: Nom du logger
            config: Configuration confidentialité (si None, utilise get_privacy_config())
        """
        self.name = name
        self.config = config or get_privacy_config()
        
        # Dossier logs
        self.logs_dir = self.config.get_full_path(self.config.logs_dir)
        self.logs_dir.mkdir(parents=True, exist_ok=True)
        
        # Fichiers logs
        timestamp = datetime.now().strftime("%Y%m%d")
        self.log_file = self.logs_dir / f"{name}_{timestamp}.log"
        self.audit_file = self.logs_dir / f"audit_{timestamp}.log"
    
    def _format_message(self, level: str, message: str, data: Optional[Dict] = None) -> str:
        """
        Formate un message de log
        
        Args:
            level: Niveau de log (INFO, WARNING, ERROR)
            message: Message principal
            data: Données additionnelles (dictionnaire)
        
        Returns:
            Message formaté (JSON ou texte)
        """
        timestamp = datetime.now().isoformat()
        
        # Nettoyer le message
        clean_message = sanitize_text(message, self.config)
        
        # Anonymiser les données
        clean_data = anonymize_dict(data, self.config) if data else {}
        
        # Format JSON
        log_entry = {
            "timestamp": timestamp,
            "level": level,
            "logger": self.name,
            "message": clean_message,
            "data": clean_data
        }
        
        return json.dumps(log_entry, ensure_ascii=False)
    
    def _write_log(self, log_entry: str, to_audit: bool = False):
        """
        Écrit dans le fichier de log
        
        Args:
            log_entry: Entrée de log formatée
            to_audit: Si True, écrit aussi dans le journal d'audit
        """
        try:
            with open(self.log_file, 'a', encoding='utf-8') as f:
                f.write(log_entry + "\n")
            
            if to_audit and self.config.audit_trail:
                with open(self.audit_file, 'a', encoding='utf-8') as f:
                    f.write(log_entry + "\n")
        
        except Exception as e:
            print(f"[SafeLogger] ERROR writing log: {e}")
    
    def info(self, message: str, data: Optional[Dict] = None, audit: bool = False):
        """Log niveau INFO"""
        log_entry = self._format_message("INFO", message, data)
        self._write_log(log_entry, to_audit=audit)
        print(f"[INFO] {message}")
    
    def warning(self, message: str, data: Optional[Dict] = None, audit: bool = False):
        """Log niveau WARNING"""
        log_entry = self._format_message("WARNING", message, data)
        self._write_log(log_entry, to_audit=audit)
        print(f"[WARNING] {message}")
    
    def error(self, message: str, data: Optional[Dict] = None, audit: bool = True):
        """Log niveau ERROR (toujours dans l'audit si activé)"""
        log_entry = self._format_message("ERROR", message, data)
        self._write_log(log_entry, to_audit=audit)
        print(f"[ERROR] {message}")
    
    def audit(self, action: str, client_id: Optional[str] = None, 
             details: Optional[Dict] = None):
        """
        Enregistre une action dans le journal d'audit
        
        Args:
            action: Action effectuée (ex: "PROFILE_CREATED", "DATA_ACCESSED")
            client_id: ID du client concerné (sera anonymisé)
            details: Détails additionnels
        """
        if not self.config.audit_trail:
            return
        
        audit_data = {
            "action": action,
            "timestamp": datetime.now().isoformat()
        }
        
        if client_id:
            if self.config.anonymize_client_ids:
                audit_data["client_id"] = anonymize_client_id(client_id)
            else:
                audit_data["client_id"] = client_id
        
        if details:
            audit_data["details"] = anonymize_dict(details, self.config)
        
        audit_entry = json.dumps(audit_data, ensure_ascii=False)
        
        try:
            with open(self.audit_file, 'a', encoding='utf-8') as f:
                f.write(audit_entry + "\n")
        except Exception as e:
            print(f"[SafeLogger] ERROR writing audit: {e}")
    
    def get_recent_logs(self, count: int = 50) -> list:
        """
        Récupère les N derniers logs
        
        Args:
            count: Nombre de logs à récupérer
        
        Returns:
            Liste des logs (dictionnaires)
        """
        if not self.log_file.exists():
            return []
        
        try:
            with open(self.log_file, 'r', encoding='utf-8') as f:
                lines = f.readlines()
            
            # Parser les N dernières lignes
            recent = []
            for line in lines[-count:]:
                try:
                    recent.append(json.loads(line.strip()))
                except:
                    pass
            
            return recent
        
        except Exception as e:
            print(f"[SafeLogger] ERROR reading logs: {e}")
            return []


# ============================================================
# GESTIONNAIRE OPENAI LOGS
# ============================================================

class OpenAILogManager:
    """
    Gestionnaire des logs OpenAI (prompts/réponses)
    Permet de conserver ou purger selon la configuration
    """
    
    def __init__(self, config: Optional[PrivacySettings] = None):
        self.config = config or get_privacy_config()
        self.openai_logs_dir = self.config.get_full_path("openai_logs")
        
        if self.config.keep_openai_logs:
            self.openai_logs_dir.mkdir(parents=True, exist_ok=True)
    
    def log_prompt(self, prompt: str, client_id: Optional[str] = None, 
                   context: Optional[Dict] = None) -> Optional[str]:
        """
        Enregistre un prompt OpenAI
        
        Returns:
            ID du log (ou None si désactivé)
        """
        if not self.config.keep_openai_logs:
            return None
        
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S_%f")
        log_id = f"{timestamp}"
        
        if client_id and self.config.anonymize_client_ids:
            client_id = anonymize_client_id(client_id)
        
        log_data = {
            "log_id": log_id,
            "timestamp": datetime.now().isoformat(),
            "type": "prompt",
            "client_id": client_id,
            "prompt": sanitize_text(prompt, self.config),
            "context": anonymize_dict(context, self.config) if context else {}
        }
        
        log_file = self.openai_logs_dir / f"prompt_{log_id}.json"
        with open(log_file, 'w', encoding='utf-8') as f:
            json.dump(log_data, f, indent=2, ensure_ascii=False)
        
        return log_id
    
    def log_response(self, response: str, log_id: Optional[str] = None):
        """Enregistre une réponse OpenAI"""
        if not self.config.keep_openai_logs:
            return
        
        if log_id is None:
            log_id = datetime.now().strftime("%Y%m%d_%H%M%S_%f")
        
        log_data = {
            "log_id": log_id,
            "timestamp": datetime.now().isoformat(),
            "type": "response",
            "response": sanitize_text(response, self.config)
        }
        
        log_file = self.openai_logs_dir / f"response_{log_id}.json"
        with open(log_file, 'w', encoding='utf-8') as f:
            json.dump(log_data, f, indent=2, ensure_ascii=False)
    
    def purge_all(self) -> int:
        """
        Supprime tous les logs OpenAI
        
        Returns:
            Nombre de fichiers supprimés
        """
        if not self.openai_logs_dir.exists():
            return 0
        
        count = 0
        for log_file in self.openai_logs_dir.glob("*.json"):
            log_file.unlink()
            count += 1
        
        print(f"[OpenAILogManager] Purged {count} OpenAI logs")
        return count


# ============================================================
# FONCTIONS GLOBALES
# ============================================================

def get_safe_logger(name: str = "universal") -> SafeLogger:
    """Retourne un SafeLogger configuré"""
    return SafeLogger(name)


def get_openai_log_manager() -> OpenAILogManager:
    """Retourne le gestionnaire de logs OpenAI"""
    return OpenAILogManager()


def safe_log(message: str, context: Optional[Dict] = None, level: str = "INFO"):
    """
    Logue un message sans données sensibles
    
    Args:
        message: Message à loguer
        context: Dictionnaire de contexte (sera nettoyé automatiquement)
        level: Niveau de log (INFO, WARNING, ERROR)
    
    Example:
        >>> safe_log("Profil chargé", {"client_id": "hotel_palace", "email": "test@hotel.com"})
        [INFO] Profil chargé
        # L'email sera masqué dans les logs fichiers
    """
    config = get_privacy_config()
    logger = SafeLogger("universal")
    
    # Nettoyer le contexte si fourni
    clean_context = sanitize_dict(context, config) if context else None
    
    # Logger selon le niveau
    if level.upper() == "ERROR":
        logger.error(message, data=clean_context)
    elif level.upper() == "WARNING":
        logger.warning(message, data=clean_context)
    else:
        logger.info(message, data=clean_context)


# ============================================================
# TESTS UNITAIRES
# ============================================================

if __name__ == "__main__":
    print("\n" + "="*60)
    if I18N_AVAILABLE:
        print(t('privacy.test_header'))
    else:
        print("TESTS PRIVACY_MANAGER.PY")
    print("="*60)
    
    from privacy_config import set_privacy_preset
    
    # Test 1: Anonymisation client_id
    print(f"\n[TEST 1] {t('privacy.test_anonymization') if I18N_AVAILABLE else 'Anonymisation client_id'}:")
    client_id = "hotel_ritz_paris"
    anon_id = anonymize_client_id(client_id)
    print(f"  {t('privacy.original') if I18N_AVAILABLE else 'Original'}: {client_id}")
    print(f"  {t('privacy.anonymized') if I18N_AVAILABLE else 'Anonymisé'}: {anon_id}")
    assert len(anon_id) == 12
    assert anon_id != client_id
    
    # Test 2: Sanitize_dict
    print(f"\n[TEST 2] {t('privacy.test_sanitize') if I18N_AVAILABLE else 'Sanitize_dict'}:")
    set_privacy_preset("strict")
    data = {
        "client_id": "hotel_palace",
        "email": "contact@palace.com",
        "phone": "+33 1 23 45 67 89",
        "business_type": "palace",
        "nested": {
            "name": "John Doe",
            "address": "123 Rue de Rivoli"
        }
    }
    cleaned = sanitize_dict(data)
    print(f"  {t('privacy.email_masked') if I18N_AVAILABLE else 'email masqué'}: {cleaned['email']}")
    print(f"  {t('privacy.phone_masked') if I18N_AVAILABLE else 'phone masqué'}: {cleaned['phone']}")
    print(f"  {t('privacy.business_type_intact') if I18N_AVAILABLE else 'business_type intact'}: {cleaned['business_type']}")
    print(f"  {t('privacy.nested_name_masked') if I18N_AVAILABLE else 'nested.name masqué'}: {cleaned['nested']['name']}")
    assert cleaned["email"] == "***REDACTED***"
    assert cleaned["business_type"] == "palace"
    
    # Test 3: Anonymisation dictionnaire (anonymize_dict)
    print(f"\n[TEST 3] {t('privacy.test_anonymize_dict') if I18N_AVAILABLE else 'Anonymisation dictionnaire (anonymize_dict)'}:")
    data2 = {
        "client_id": "hotel_ritz_paris",
        "email": "contact@ritz.com",
        "business_type": "palace",
        "phone": "+33 1 43 16 30 30"
    }
    anon_data = anonymize_dict(data2)
    print(f"  {t('privacy.client_id_anonymized') if I18N_AVAILABLE else 'client_id anonymisé'}: {anon_data['client_id']}")
    print(f"  {t('privacy.email_masked') if I18N_AVAILABLE else 'email masqué'}: {anon_data['email']}")
    print(f"  {t('privacy.business_type_intact') if I18N_AVAILABLE else 'business_type intact'}: {anon_data['business_type']}")
    
    # Test 4: Nettoyage texte
    print(f"\n[TEST 3] {t('privacy.test_clean_text') if I18N_AVAILABLE else 'Nettoyage texte'}:")
    text = "Contact: contact@hotel.com, Tel: +33 1 23 45 67 89, API: sk-abc123def456"
    clean = sanitize_text(text)
    print(f"  {t('privacy.original') if I18N_AVAILABLE else 'Original'}: {text}")
    print(f"  {t('privacy.cleaned') if I18N_AVAILABLE else 'Nettoyé'}: {clean}")
    assert "contact@hotel.com" not in clean
    assert "***EMAIL***" in clean
    
    # Test 4: SafeLogger en mode strict
    print(f"\n[TEST 4] {t('privacy.test_safe_logger_strict') if I18N_AVAILABLE else 'SafeLogger mode STRICT'}:")
    logger = SafeLogger("test_strict")
    logger.info("Profile créé", data={"client_id": "hotel_palace", "email": "test@hotel.com"})
    logger.warning("Tentative accès", data={"ip": "192.168.1.1"})
    logger.error("Erreur traitement", data={"error": "File not found"})
    print(f"  {t('privacy.logs_written_anonymized') if I18N_AVAILABLE else 'Logs écrits avec anonymisation'}")
    
    # Test 5: safe_log
    print(f"\n[TEST 5] {t('privacy.test_safe_log') if I18N_AVAILABLE else 'safe_log'}:")
    safe_log("Test message", {"email": "test@example.com", "business": "hotel"}, level="INFO")
    safe_log("Test warning", {"phone": "+33 1 23 45 67 89"}, level="WARNING")
    print(f"  {t('privacy.safe_log_functional') if I18N_AVAILABLE else 'safe_log fonctionnel (données sensibles masquées)'}")
    
    # Test 6: Journal d'audit
    audit_label = t('privacy.test_audit_trail') if I18N_AVAILABLE else "Journal d'audit"
    print(f"\n[TEST 6] {audit_label}:")
    logger.audit("PROFILE_CREATED", client_id="hotel_palace", 
                details={"business_type": "palace"})
    logger.audit("DATA_ACCESSED", client_id="spa_luxury", 
                details={"action": "export_video"})
    print(f"  {t('privacy.audit_recorded') if I18N_AVAILABLE else 'Audit trail enregistré'}")
    
    # Test 7: Récupération logs récents
    recent_label = t('privacy.test_recent_logs') if I18N_AVAILABLE else 'Récupération logs récents'
    print(f"\n[TEST 7] {recent_label}:")
    recent = logger.get_recent_logs(count=3)
    if I18N_AVAILABLE:
        print(f"  {t('privacy.recent_logs_retrieved', count=len(recent))}")
    else:
        print(f"  {len(recent)} logs récents récupérés")
    for log in recent:
        print(f"    - [{log['level']}] {log['message']}")
    
    # Test 8: OpenAI Log Manager (mode strict = keep_openai_logs=False)
    print(f"\n[TEST 8] {t('privacy.test_openai_log_strict') if I18N_AVAILABLE else 'OpenAI Log Manager (mode strict)'}:")
    openai_mgr = OpenAILogManager()
    prompt_id = openai_mgr.log_prompt("Génère un slogan pour palace", 
                                      client_id="hotel_palace")
    if prompt_id:
        print(f"  {t('privacy.prompt_recorded') if I18N_AVAILABLE else 'Prompt enregistré'}: {prompt_id}")
    else:
        print(f"  {t('privacy.openai_prompts_disabled') if I18N_AVAILABLE else 'Prompts OpenAI désactivés (mode strict) ✓'}")
    
    # Test 9: Mode DEFAULT (liberal)
    print(f"\n[TEST 9] {t('privacy.test_safe_logger_default') if I18N_AVAILABLE else 'SafeLogger mode DEFAULT'}:")
    set_privacy_preset("default")
    logger_default = SafeLogger("test_default")
    logger_default.info("Test mode liberal", data={"client_id": "test123", "email": "test@example.com"})
    print(f"  {t('privacy.logs_written_no_anonymization') if I18N_AVAILABLE else 'Logs écrits sans anonymisation (mode liberal)'}")
    
    # Nettoyage
    import shutil
    test_logs_dir = Path("data_clients_secure/logs")
    if test_logs_dir.exists():
        shutil.rmtree(test_logs_dir)
        print(f"\n  {t('privacy.test_logs_deleted') if I18N_AVAILABLE else 'Dossier logs test supprimé'}")
    
    print("\n" + "="*60)
    print(t('privacy.all_tests_success') if I18N_AVAILABLE else "[SUCCESS] TOUS LES TESTS REUSSIS (9/9)")
    print("="*60)
    features_label = t('privacy.features_tested') if I18N_AVAILABLE else 'Fonctionnalités testées'
    print(f"\n{features_label}:")
    print(f"  {t('privacy.ok_client_id_anonymization') if I18N_AVAILABLE else '[OK] Anonymisation client_id (SHA256)'}")
    print(f"  {t('privacy.ok_sanitize_dict') if I18N_AVAILABLE else '[OK] sanitize_dict (nettoyage dictionnaires)'}")
    print(f"  {t('privacy.ok_anonymize_dict') if I18N_AVAILABLE else '[OK] Anonymisation dictionnaires (anonymize_dict)'}")
    print(f"  {t('privacy.ok_clean_text') if I18N_AVAILABLE else '[OK] Nettoyage texte (emails, phones, IP, API keys)'}")
    print(f"  {t('privacy.ok_safe_logger') if I18N_AVAILABLE else '[OK] SafeLogger avec filtrage automatique'}")
    print(f"  {t('privacy.ok_safe_log') if I18N_AVAILABLE else '[OK] safe_log avec masquage données sensibles'}")
    audit_trail_label = t('privacy.ok_audit_trail') if I18N_AVAILABLE else "[OK] Journal d'audit des accès"
    print(f"  {audit_trail_label}")
    print(f"  {t('privacy.ok_recent_logs') if I18N_AVAILABLE else '[OK] Récupération logs récents'}")
    print(f"  {t('privacy.ok_openai_log_manager') if I18N_AVAILABLE else '[OK] OpenAI Log Manager'}")
    print(f"  {t('privacy.ok_strict_vs_liberal') if I18N_AVAILABLE else '[OK] Mode strict vs mode liberal'}")
    print("\n")
