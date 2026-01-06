#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
===============================================
UNIVERSAL - GESTIONNAIRE MULTILINGUE (i18n)
===============================================

Système d'internationalisation pour Universal.
Supporte : Français (FR), Anglais (EN), Chinois (ZH), Russe (RU)

Fonctionnalités :
  - Chargement automatique des fichiers de langue
  - Fallback FR si langue non supportée
  - Format de clés hiérarchique (ex: "menu.main_title")
  - Interpolation de variables (ex: "{client_id}")
  - Thread-safe avec cache en mémoire

Auteur : AR-Project / Universal
Version : 1.0.0
"""

import os
import json
from pathlib import Path
from typing import Dict, Optional, Any
import threading


# ============================================
# CONFIGURATION
# ============================================

# Langues supportées
SUPPORTED_LANGUAGES = ["fr", "en", "zh", "ru"]
DEFAULT_LANGUAGE = "fr"

# Chemin du dossier languages/
PROJECT_ROOT = Path(__file__).parent.resolve()
LANGUAGES_DIR = PROJECT_ROOT / "languages"


# ============================================
# GESTIONNAIRE I18N (SINGLETON)
# ============================================

class I18nManager:
    """
    Gestionnaire d'internationalisation singleton.
    Thread-safe avec cache en mémoire.
    """
    
    _instance = None
    _lock = threading.Lock()
    
    def __new__(cls):
        """Pattern Singleton thread-safe"""
        if cls._instance is None:
            with cls._lock:
                if cls._instance is None:
                    cls._instance = super().__new__(cls)
        return cls._instance
    
    def __init__(self):
        """Initialise le gestionnaire"""
        if not hasattr(self, '_initialized'):
            self._initialized = True
            self._current_language = DEFAULT_LANGUAGE
            self._translations: Dict[str, Dict] = {}
            self._load_all_languages()
    
    def _load_all_languages(self):
        """Charge tous les fichiers de langue au démarrage"""
        for lang_code in SUPPORTED_LANGUAGES:
            lang_file = LANGUAGES_DIR / f"{lang_code}.json"
            
            if lang_file.exists():
                try:
                    with open(lang_file, "r", encoding="utf-8") as f:
                        self._translations[lang_code] = json.load(f)
                except Exception as e:
                    print(f"[i18n] WARN: Cannot load {lang_code}.json: {e}")
                    self._translations[lang_code] = {}
            else:
                print(f"[i18n] WARN: {lang_file} not found")
                self._translations[lang_code] = {}
        
        # Vérifier que FR est chargé (fallback obligatoire)
        if DEFAULT_LANGUAGE not in self._translations or not self._translations[DEFAULT_LANGUAGE]:
            raise RuntimeError(f"[i18n] FATAL: Default language '{DEFAULT_LANGUAGE}' not loaded")
    
    def set_language(self, lang_code: str) -> bool:
        """
        Définit la langue courante.
        
        Args:
            lang_code: Code langue (fr/en/zh/ru)
        
        Returns:
            True si succès, False si fallback FR utilisé
        """
        lang_code = lang_code.lower()
        
        if lang_code in SUPPORTED_LANGUAGES:
            self._current_language = lang_code
            return True
        else:
            print(f"[i18n] WARN: Language '{lang_code}' not supported, fallback to '{DEFAULT_LANGUAGE}'")
            self._current_language = DEFAULT_LANGUAGE
            return False
    
    def get_language(self) -> str:
        """Retourne la langue courante"""
        return self._current_language
    
    def get_supported_languages(self) -> list:
        """Retourne la liste des langues supportées"""
        return SUPPORTED_LANGUAGES.copy()
    
    def t(self, key: str, **kwargs) -> str:
        """
        Traduit une clé dans la langue courante.
        
        Args:
            key: Clé hiérarchique (ex: "menu.main_title")
            **kwargs: Variables à interpoler (ex: client_id="ABC123")
        
        Returns:
            Texte traduit avec variables interpolées
        
        Exemple:
            >>> i18n = I18nManager()
            >>> i18n.set_language("fr")
            >>> i18n.t("menu.main_title")
            "=== MENU PRINCIPAL ==="
            >>> i18n.t("errors.file_not_found", path="/tmp/test.txt")
            "Fichier introuvable : /tmp/test.txt"
        """
        # Récupérer le dictionnaire de la langue courante
        translations = self._translations.get(self._current_language, {})
        
        # Naviguer dans la hiérarchie (ex: "menu.main_title" -> ["menu", "main_title"])
        keys = key.split(".")
        value = translations
        
        for k in keys:
            if isinstance(value, dict):
                value = value.get(k)
            else:
                value = None
                break
        
        # Si non trouvé, fallback FR
        if value is None:
            fallback_translations = self._translations.get(DEFAULT_LANGUAGE, {})
            value = fallback_translations
            
            for k in keys:
                if isinstance(value, dict):
                    value = value.get(k)
                else:
                    value = None
                    break
        
        # Si toujours None, retourner la clé
        if value is None:
            return f"[{key}]"
        
        # Si ce n'est pas une string, retourner la clé
        if not isinstance(value, str):
            return f"[{key}]"
        
        # Interpoler les variables
        try:
            return value.format(**kwargs)
        except KeyError as e:
            # Variable manquante dans le template
            print(f"[i18n] WARN: Missing variable {e} for key '{key}'")
            return value
        except Exception as e:
            # Erreur d'interpolation
            print(f"[i18n] ERROR: Interpolation failed for key '{key}': {e}")
            return value
    
    def get_raw(self, key: str, lang_code: Optional[str] = None) -> Any:
        """
        Récupère la valeur brute (sans interpolation) d'une clé.
        
        Args:
            key: Clé hiérarchique
            lang_code: Code langue (None = langue courante)
        
        Returns:
            Valeur brute (str, dict, list, etc.)
        """
        lang = lang_code or self._current_language
        translations = self._translations.get(lang, {})
        
        keys = key.split(".")
        value = translations
        
        for k in keys:
            if isinstance(value, dict):
                value = value.get(k)
            else:
                return None
        
        return value
    
    def get_all_business_types(self, lang_code: Optional[str] = None) -> Dict[str, str]:
        """
        Récupère tous les types de business traduits.
        
        Args:
            lang_code: Code langue (None = langue courante)
        
        Returns:
            Dict avec codes et noms traduits
        """
        lang = lang_code or self._current_language
        business_types = self.get_raw("business_types", lang)
        
        if isinstance(business_types, dict):
            return business_types
        else:
            # Fallback FR
            return self.get_raw("business_types", DEFAULT_LANGUAGE) or {}


# ============================================
# INSTANCE GLOBALE (SINGLETON)
# ============================================

# Instance globale accessible partout
_i18n_instance = None
_i18n_lock = threading.Lock()


def get_i18n() -> I18nManager:
    """
    Récupère l'instance singleton du gestionnaire i18n.
    Thread-safe avec lazy initialization.
    
    Returns:
        Instance I18nManager
    
    Exemple:
        >>> from i18n_manager import get_i18n
        >>> i18n = get_i18n()
        >>> i18n.set_language("en")
        >>> print(i18n.t("app.welcome"))
        "Welcome to Universal"
    """
    global _i18n_instance
    
    if _i18n_instance is None:
        with _i18n_lock:
            if _i18n_instance is None:
                _i18n_instance = I18nManager()
    
    return _i18n_instance


def t(key: str, **kwargs) -> str:
    """
    Fonction raccourci pour traduire une clé.
    
    Args:
        key: Clé hiérarchique
        **kwargs: Variables à interpoler
    
    Returns:
        Texte traduit
    
    Exemple:
        >>> from i18n_manager import t
        >>> print(t("menu.main_title"))
        "=== MENU PRINCIPAL ==="
    """
    return get_i18n().t(key, **kwargs)


def set_language(lang_code: str) -> bool:
    """
    Définit la langue globale.
    
    Args:
        lang_code: Code langue (fr/en/zh/ru)
    
    Returns:
        True si succès, False si fallback
    
    Exemple:
        >>> from i18n_manager import set_language
        >>> set_language("en")
        True
    """
    return get_i18n().set_language(lang_code)


def get_language() -> str:
    """
    Récupère la langue courante.
    
    Returns:
        Code langue
    
    Exemple:
        >>> from i18n_manager import get_language
        >>> get_language()
        "fr"
    """
    return get_i18n().get_language()


def get_supported_languages() -> list:
    """
    Récupère les langues supportées.
    
    Returns:
        Liste de codes langues
    
    Exemple:
        >>> from i18n_manager import get_supported_languages
        >>> get_supported_languages()
        ["fr", "en", "zh", "ru"]
    """
    return get_i18n().get_supported_languages()


# ============================================
# UTILITAIRES
# ============================================

def detect_system_language() -> str:
    """
    Détecte la langue système de l'utilisateur.
    
    Returns:
        Code langue détecté ou DEFAULT_LANGUAGE
    
    Exemple:
        >>> detect_system_language()
        "en"
    """
    import locale
    
    try:
        # Récupérer locale système
        system_locale = locale.getdefaultlocale()[0]
        
        if system_locale:
            # Extraire code langue (ex: "en_US" -> "en")
            lang_code = system_locale.split("_")[0].lower()
            
            # Vérifier si supporté
            if lang_code in SUPPORTED_LANGUAGES:
                return lang_code
    except Exception:
        pass
    
    return DEFAULT_LANGUAGE


def get_language_name(lang_code: str) -> str:
    """
    Récupère le nom complet d'une langue.
    
    Args:
        lang_code: Code langue
    
    Returns:
        Nom complet de la langue
    
    Exemple:
        >>> get_language_name("fr")
        "Français"
        >>> get_language_name("zh")
        "中文"
    """
    names = {
        "fr": "Français",
        "en": "English",
        "zh": "中文",
        "ru": "Русский"
    }
    
    return names.get(lang_code.lower(), lang_code.upper())


# ============================================
# INITIALISATION AUTO
# ============================================

def auto_init_language(preferred_lang: Optional[str] = None, detect_system: bool = True) -> str:
    """
    Initialise automatiquement la langue.
    
    Ordre de priorité :
      1. preferred_lang (si fourni)
      2. Langue système (si detect_system=True)
      3. DEFAULT_LANGUAGE (FR)
    
    Args:
        preferred_lang: Langue préférée (ex: "en")
        detect_system: Détecter langue système si preferred_lang None
    
    Returns:
        Code langue initialisé
    
    Exemple:
        >>> auto_init_language("en")
        "en"
        >>> auto_init_language()  # Détecte système
        "fr"
    """
    i18n = get_i18n()
    
    # 1. Langue préférée explicite
    if preferred_lang:
        if i18n.set_language(preferred_lang):
            return preferred_lang
    
    # 2. Détection système
    if detect_system:
        system_lang = detect_system_language()
        i18n.set_language(system_lang)
        return system_lang
    
    # 3. Fallback FR
    i18n.set_language(DEFAULT_LANGUAGE)
    return DEFAULT_LANGUAGE


# ============================================
# TESTS UNITAIRES (SI EXÉCUTÉ DIRECTEMENT)
# ============================================

if __name__ == "__main__":
    print("=== TEST GESTIONNAIRE i18n ===\n")
    
    # Test 1: Chargement FR
    print("Test 1: Français (FR)")
    set_language("fr")
    print(f"  Langue courante : {get_language()}")
    print(f"  app.title : {t('app.title')}")
    print(f"  menu.main_title : {t('menu.main_title')}")
    print(f"  errors.file_not_found : {t('errors.file_not_found', path='/tmp/test.txt')}")
    
    # Test 2: Anglais
    print("\nTest 2: Anglais (EN)")
    set_language("en")
    print(f"  Langue courante : {get_language()}")
    print(f"  app.title : {t('app.title')}")
    print(f"  menu.main_title : {t('menu.main_title')}")
    print(f"  mode_prestige.title : {t('mode_prestige.title')}")
    
    # Test 3: Chinois
    print("\nTest 3: Chinois (ZH)")
    set_language("zh")
    print(f"  Langue courante : {get_language()}")
    print(f"  app.welcome : {t('app.welcome')}")
    print(f"  menu.quit : {t('menu.quit')}")
    
    # Test 4: Russe
    print("\nTest 4: Russe (RU)")
    set_language("ru")
    print(f"  Langue courante : {get_language()}")
    print(f"  app.welcome : {t('app.welcome')}")
    print(f"  export.complete : {t('export.complete')}")
    
    # Test 5: Langue non supportée (fallback FR)
    print("\nTest 5: Langue invalide (fallback FR)")
    set_language("es")  # Espagnol non supporté
    print(f"  Langue courante : {get_language()}")
    print(f"  app.title : {t('app.title')}")
    
    # Test 6: Clé invalide
    print("\nTest 6: Clé invalide")
    print(f"  invalid.key : {t('invalid.key')}")
    
    # Test 7: Business types
    print("\nTest 7: Types de business (EN)")
    set_language("en")
    business_types = get_i18n().get_all_business_types()
    print(f"  palace : {business_types.get('palace')}")
    print(f"  hotel : {business_types.get('hotel')}")
    print(f"  spa : {business_types.get('spa')}")
    
    # Test 8: Détection système
    print("\nTest 8: Détection langue système")
    system_lang = detect_system_language()
    print(f"  Langue système détectée : {system_lang} ({get_language_name(system_lang)})")
    
    # Test 9: Langues supportées
    print("\nTest 9: Langues supportées")
    for lang in get_supported_languages():
        print(f"  {lang.upper()} : {get_language_name(lang)}")
    
    print("\n=== TOUS LES TESTS TERMINÉS ===")
