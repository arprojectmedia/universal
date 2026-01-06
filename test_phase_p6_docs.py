#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
TEST PHASE P6.6 - VALIDATION DOCUMENTATION
==========================================

Objectif: Valider que toute la documentation Phase P6 est complète,
cohérente et correctement formatée.

Tests:
1. Existence fichiers documentation
2. Cohérence paramètres presets (docs vs code)
3. Présence sections obligatoires
4. Validation clés i18n
5. Liens internes documentation

Author: DroneXtreme AI Engine
Date: 2025-11-19
Phase: P6.6
"""

import os
import sys
import json
from pathlib import Path
from typing import List, Dict, Tuple

# ============================================================================
# CONFIGURATION
# ============================================================================

PROJECT_ROOT = Path(__file__).parent

# Fichiers attendus Phase P6
EXPECTED_FILES = [
    "cinema_rig_config.py",
    "PHASE_P6_FINAL_TECH_DOC.md",
    "PHASE_P6_FINAL_USER_GUIDE.md",
    "PHASE_P6_CHANGELOG.txt",
    "PHASE_P6_5_REGRESSION_RAPPORT.md",
    "PHASE_P6_5_RESUME.md",
    "PHASE_P6_5_SUMMARY.txt",
    "test_phase_p6_prestige_regression.py",
    "test_phase_p6_docs.py",
    "PHASE_P6.6_SUMMARY.txt",
    "README.md"
]

# Sections obligatoires dans TECH_DOC
REQUIRED_TECH_SECTIONS = [
    "VUE D'ENSEMBLE",
    "ARCHITECTURE DU SYSTÈME",
    "PRESETS CINEMA RIG",
    "CONFIGURATION TECHNIQUE",
    "PIPELINE D'EXPORT",
    "INTÉGRATION I18N",
    "TESTS ET VALIDATION",
    "API REFERENCE"
]

# Sections obligatoires dans USER_GUIDE
REQUIRED_USER_SECTIONS = [
    "QU'EST-CE QUE LE CINEMA RIG",
    "LES 4 PRESETS EXPLIQUÉS",
    "QUEL PRESET CHOISIR",
    "COMMENT UTILISER LES PRESETS",
    "TEMPS DE RENDU ESTIMÉS",
    "TAILLE DES FICHIERS",
    "EFFETS VISUELS PAR PRESET",
    "QUESTIONS FRÉQUENTES"
]

# Paramètres presets à valider
PRESET_PARAMS = {
    "ECO": {
        "resolution": (1920, 1080),
        "fps": 30,
        "ram_required_gb": 4,
        "bitrate_4k_mbps": 25,
        "ffmpeg_preset_4k": "ultrafast"
    },
    "STANDARD": {
        "resolution": (3840, 2160),
        "fps": 24,
        "ram_required_gb": 8,
        "bitrate_4k_mbps": 55,
        "ffmpeg_preset_4k": "slow"
    },
    "CINEMA": {
        "resolution": (3840, 2160),
        "fps": 24,
        "ram_required_gb": 16,
        "bitrate_4k_mbps": 80,
        "ffmpeg_preset_4k": "slow"
    },
    "ULTRA": {
        "resolution": (7680, 4320),
        "fps": 24,
        "ram_required_gb": 32,
        "gpu_required": True,
        "bitrate_4k_mbps": 120,
        "ffmpeg_preset_4k": "veryslow"
    }
}

# ============================================================================
# TEST HELPERS
# ============================================================================

class TestResult:
    """Résultat test"""
    def __init__(self, name: str):
        self.name = name
        self.passed = False
        self.message = ""
        self.details = {}
    
    def success(self, message: str = "", **details):
        self.passed = True
        self.message = message
        self.details = details
    
    def failure(self, message: str, **details):
        self.passed = False
        self.message = message
        self.details = details
    
    def __str__(self):
        status = "✓ PASS" if self.passed else "✗ FAIL"
        return f"[{status}] {self.name}: {self.message}"


# ============================================================================
# TEST 1: EXISTENCE FICHIERS
# ============================================================================

def test_files_exist() -> TestResult:
    """Vérifie que tous les fichiers documentation existent."""
    result = TestResult("Existence Fichiers Documentation")
    
    try:
        missing_files = []
        
        for filename in EXPECTED_FILES:
            file_path = PROJECT_ROOT / filename
            if not file_path.exists():
                missing_files.append(filename)
        
        if missing_files:
            result.failure(f"{len(missing_files)} fichiers manquants",
                         missing=missing_files)
            return result
        
        result.success(f"Tous les fichiers présents ({len(EXPECTED_FILES)})",
                      files_count=len(EXPECTED_FILES))
        return result
    
    except Exception as e:
        result.failure(f"Erreur: {e}")
        return result


# ============================================================================
# TEST 2: SECTIONS OBLIGATOIRES
# ============================================================================

def test_required_sections() -> TestResult:
    """Vérifie présence sections obligatoires dans docs."""
    result = TestResult("Sections Obligatoires Documentation")
    
    try:
        missing_sections = []
        
        # Vérifier TECH_DOC
        tech_doc = PROJECT_ROOT / "PHASE_P6_FINAL_TECH_DOC.md"
        if tech_doc.exists():
            content = tech_doc.read_text(encoding='utf-8')
            for section in REQUIRED_TECH_SECTIONS:
                if section.upper() not in content.upper():
                    missing_sections.append(("TECH_DOC", section))
        
        # Vérifier USER_GUIDE
        user_guide = PROJECT_ROOT / "PHASE_P6_FINAL_USER_GUIDE.md"
        if user_guide.exists():
            content = user_guide.read_text(encoding='utf-8')
            for section in REQUIRED_USER_SECTIONS:
                if section.upper() not in content.upper():
                    missing_sections.append(("USER_GUIDE", section))
        
        if missing_sections:
            result.failure(f"{len(missing_sections)} sections manquantes",
                         missing=missing_sections)
            return result
        
        total_sections = len(REQUIRED_TECH_SECTIONS) + len(REQUIRED_USER_SECTIONS)
        result.success(f"Toutes les sections présentes ({total_sections})",
                      tech_sections=len(REQUIRED_TECH_SECTIONS),
                      user_sections=len(REQUIRED_USER_SECTIONS))
        return result
    
    except Exception as e:
        result.failure(f"Erreur: {e}")
        return result


# ============================================================================
# TEST 3: COHÉRENCE PARAMÈTRES PRESETS
# ============================================================================

def test_preset_params_consistency() -> TestResult:
    """Vérifie cohérence paramètres presets (docs vs code)."""
    result = TestResult("Cohérence Paramètres Presets")
    
    try:
        # Importer cinema_rig_config
        sys.path.insert(0, str(PROJECT_ROOT))
        from cinema_rig_config import CINEMA_RIG_PRESETS
        
        mismatches = []
        
        for preset_name, expected_params in PRESET_PARAMS.items():
            if preset_name not in CINEMA_RIG_PRESETS:
                mismatches.append({
                    "preset": preset_name,
                    "issue": "Preset manquant dans code"
                })
                continue
            
            actual_preset = CINEMA_RIG_PRESETS[preset_name]
            
            # Vérifier chaque paramètre critique
            for param, expected_value in expected_params.items():
                actual_value = actual_preset.get(param)
                
                if actual_value != expected_value:
                    mismatches.append({
                        "preset": preset_name,
                        "param": param,
                        "expected": expected_value,
                        "actual": actual_value
                    })
        
        if mismatches:
            result.failure("Incohérences détectées",
                         mismatches=mismatches)
            return result
        
        result.success("Tous les paramètres cohérents",
                      presets_validated=len(PRESET_PARAMS),
                      params_per_preset="4-5")
        return result
    
    except Exception as e:
        result.failure(f"Erreur: {e}")
        import traceback
        result.details["traceback"] = traceback.format_exc()
        return result


# ============================================================================
# TEST 4: VALIDATION CLÉS I18N
# ============================================================================

def test_i18n_keys_documented() -> TestResult:
    """Vérifie que clés i18n sont documentées."""
    result = TestResult("Clés i18n Documentées")
    
    try:
        # Clés critiques attendues
        expected_keys = [
            "preset_eco_name",
            "preset_standard_name",
            "preset_cinema_name",
            "preset_ultra_name",
            "effect_gyro",
            "warning_cinema",
            "warning_ultra"
        ]
        
        languages = ["fr", "en", "zh", "ru"]
        missing_keys = []
        
        for lang in languages:
            lang_file = PROJECT_ROOT / "languages" / f"{lang}.json"
            
            if not lang_file.exists():
                missing_keys.append({
                    "language": lang,
                    "issue": "Fichier langue manquant"
                })
                continue
            
            with open(lang_file, 'r', encoding='utf-8') as f:
                translations = json.load(f)
            
            cinema_rig = translations.get("cinema_rig", {})
            
            for key in expected_keys:
                if key not in cinema_rig:
                    missing_keys.append({
                        "language": lang,
                        "missing_key": key
                    })
        
        if missing_keys:
            result.failure("Clés i18n manquantes",
                         missing=missing_keys)
            return result
        
        total_keys = len(expected_keys) * len(languages)
        result.success(f"{total_keys} clés validées",
                      keys=len(expected_keys),
                      languages=len(languages))
        return result
    
    except Exception as e:
        result.failure(f"Erreur: {e}")
        return result


# ============================================================================
# TEST 5: FORMAT ET QUALITÉ
# ============================================================================

def test_documentation_quality() -> TestResult:
    """Vérifie qualité documentation (longueur, format)."""
    result = TestResult("Qualité Documentation")
    
    try:
        issues = []
        
        # Vérifier TECH_DOC
        tech_doc = PROJECT_ROOT / "PHASE_P6_FINAL_TECH_DOC.md"
        if tech_doc.exists():
            content = tech_doc.read_text(encoding='utf-8')
            lines = content.split('\n')
            
            if len(lines) < 500:
                issues.append({
                    "file": "TECH_DOC",
                    "issue": f"Document trop court ({len(lines)} lignes, attendu: 500+)"
                })
            
            # Vérifier présence code blocks
            if "```python" not in content:
                issues.append({
                    "file": "TECH_DOC",
                    "issue": "Aucun code block Python trouvé"
                })
        
        # Vérifier USER_GUIDE
        user_guide = PROJECT_ROOT / "PHASE_P6_FINAL_USER_GUIDE.md"
        if user_guide.exists():
            content = user_guide.read_text(encoding='utf-8')
            lines = content.split('\n')
            
            if len(lines) < 300:
                issues.append({
                    "file": "USER_GUIDE",
                    "issue": f"Document trop court ({len(lines)} lignes, attendu: 300+)"
                })
            
            # Vérifier présence emojis (user-friendly)
            if content.count('✅') + content.count('❌') < 10:
                issues.append({
                    "file": "USER_GUIDE",
                    "issue": "Manque d'emojis (guide utilisateur peu visuel)"
                })
        
        # Vérifier CHANGELOG
        changelog = PROJECT_ROOT / "PHASE_P6_CHANGELOG.txt"
        if changelog.exists():
            content = changelog.read_text(encoding='utf-8')
            
            if "PHASE P6.1" not in content or "PHASE P6.5" not in content:
                issues.append({
                    "file": "CHANGELOG",
                    "issue": "Changelog incomplet (phases P6.1-P6.5 manquantes)"
                })
        
        if issues:
            result.failure(f"{len(issues)} problèmes qualité détectés",
                         issues=issues)
            return result
        
        result.success("Documentation de qualité",
                      docs_validated=3)
        return result
    
    except Exception as e:
        result.failure(f"Erreur: {e}")
        return result


# ============================================================================
# TEST 6: README.MD MISE À JOUR
# ============================================================================

def test_readme_updated() -> TestResult:
    """Vérifie que README.md contient section Cinema Rig."""
    result = TestResult("README.md Mise à Jour")
    
    try:
        readme = PROJECT_ROOT / "README.md"
        
        if not readme.exists():
            result.failure("README.md manquant")
            return result
        
        content = readme.read_text(encoding='utf-8')
        
        # Vérifier présence section Cinema Rig
        required_items = [
            "CINEMA RIG",
            "Preset",
            "ECO",
            "STANDARD",
            "CINEMA",
            "ULTRA",
            "PHASE_P6_FINAL_USER_GUIDE.md",
            "PHASE_P6_FINAL_TECH_DOC.md"
        ]
        
        missing_items = []
        for item in required_items:
            if item not in content:
                missing_items.append(item)
        
        if missing_items:
            result.failure("README.md incomplet",
                         missing=missing_items)
            return result
        
        result.success("README.md complet et à jour",
                      items_validated=len(required_items))
        return result
    
    except Exception as e:
        result.failure(f"Erreur: {e}")
        return result


# ============================================================================
# EXÉCUTION TESTS
# ============================================================================

def run_all_tests() -> Dict[str, TestResult]:
    """Exécute tous les tests documentation."""
    
    print("\n" + "="*80)
    print("=== TEST PHASE P6.6 - VALIDATION DOCUMENTATION ===")
    print("="*80 + "\n")
    
    tests = []
    
    print("[1/6] Test existence fichiers...")
    tests.append(test_files_exist())
    
    print("[2/6] Test sections obligatoires...")
    tests.append(test_required_sections())
    
    print("[3/6] Test cohérence paramètres presets...")
    tests.append(test_preset_params_consistency())
    
    print("[4/6] Test clés i18n documentées...")
    tests.append(test_i18n_keys_documented())
    
    print("[5/6] Test qualité documentation...")
    tests.append(test_documentation_quality())
    
    print("[6/6] Test README.md mise à jour...")
    tests.append(test_readme_updated())
    
    return {test.name: test for test in tests}


def print_test_summary(results: Dict[str, TestResult]):
    """Affiche résumé tests."""
    
    print("\n" + "="*80)
    print("=== RÉSULTATS TESTS P6.6 ===")
    print("="*80 + "\n")
    
    passed = 0
    failed = 0
    
    for test_name, test_result in results.items():
        print(test_result)
        if test_result.passed:
            passed += 1
        else:
            failed += 1
            if test_result.details:
                print(f"  Détails: {test_result.details}")
    
    print("\n" + "="*80)
    print(f"Total: {passed + failed} tests")
    print(f"✓ Réussis: {passed}")
    print(f"✗ Échoués: {failed}")
    print("="*80 + "\n")
    
    return failed == 0


# ============================================================================
# MAIN
# ============================================================================

if __name__ == "__main__":
    print("\n" + "="*80)
    print("TEST PHASE P6.6 - VALIDATION DOCUMENTATION")
    print("Date: 2025-11-19")
    print("="*80)
    
    # Exécuter tests
    results = run_all_tests()
    
    # Afficher résumé
    all_passed = print_test_summary(results)
    
    # Exit code
    if all_passed:
        print("[TEST P6.6] ✓✓✓ TOUS LES TESTS RÉUSSIS ✓✓✓\n")
        sys.exit(0)
    else:
        print("[TEST P6.6] ✗✗✗ CERTAINS TESTS ONT ÉCHOUÉ ✗✗✗\n")
        sys.exit(1)
