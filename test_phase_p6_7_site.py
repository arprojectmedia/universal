#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
TEST PHASE P6.7 - VALIDATION SITE DOCUMENTATION HTML
=====================================================

Objectif: Valider que le site de documentation HTML est complet,
fonctionnel et ne contient aucune donnée sensible.

Tests:
1. Existence fichiers HTML/CSS
2. Structure HTML valide (title, h1, navigation)
3. Présence mots-clés critiques (presets, zero breaking change)
4. Absence tokens sensibles
5. Liens navigation internes
6. Cohérence contenu

Author: DroneXtreme AI Engine
Date: 2025-11-19
Phase: P6.7
"""

import os
import re
from pathlib import Path
from typing import List, Dict, Tuple

# ============================================================================
# CONFIGURATION
# ============================================================================

PROJECT_ROOT = Path(__file__).parent
DOCS_SITE_DIR = PROJECT_ROOT / "docs_site"

# Fichiers HTML attendus
EXPECTED_HTML_FILES = [
    "index.html",
    "cinema_rig.html",
    "presets.html",
    "user_guide.html",
    "tech_doc.html",
    "changelog.html"
]

# Fichier CSS attendu
EXPECTED_CSS_FILE = "style.css"

# Mots-clés critiques par page
CRITICAL_KEYWORDS = {
    "index.html": ["UNIVERSAL", "Cinema Rig", "PRESTIGE", "ECO", "STANDARD", "CINEMA", "ULTRA", "Zero Breaking Change"],
    "cinema_rig.html": ["Cinema Rig", "4 presets", "ECO", "STANDARD", "CINEMA", "ULTRA", "Architecture"],
    "presets.html": ["ECO", "STANDARD", "CINEMA", "ULTRA", "3840×2160", "4K", "8K"],
    "user_guide.html": ["Guide Utilisateur", "Quel Preset Choisir", "FAQ", "ECO", "STANDARD", "CINEMA", "ULTRA"],
    "tech_doc.html": ["Documentation Technique", "API Reference", "get_preset", "cinema_rig_config.py"],
    "changelog.html": ["Changelog", "Phase P6", "Zero Breaking Change", "5/5 tests"]
}

# Patterns à éviter (tokens sensibles, chemins absolus, etc.)
FORBIDDEN_PATTERNS = [
    r"password\s*[:=]",
    r"api[_-]?key\s*[:=]",
    r"secret\s*[:=]",
    r"token\s*[:=]",
    r"C:\\Users\\[^\"'<>]+",  # Chemins Windows absolus
    r"/home/[^\"'<>]+",        # Chemins Linux absolus
]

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
    """Vérifie que tous les fichiers HTML/CSS existent."""
    result = TestResult("Existence Fichiers Site")
    
    try:
        if not DOCS_SITE_DIR.exists():
            result.failure(f"Dossier docs_site manquant: {DOCS_SITE_DIR}")
            return result
        
        missing_files = []
        
        # Vérifier fichiers HTML
        for filename in EXPECTED_HTML_FILES:
            file_path = DOCS_SITE_DIR / filename
            if not file_path.exists():
                missing_files.append(filename)
        
        # Vérifier CSS
        css_path = DOCS_SITE_DIR / EXPECTED_CSS_FILE
        if not css_path.exists():
            missing_files.append(EXPECTED_CSS_FILE)
        
        if missing_files:
            result.failure(f"{len(missing_files)} fichiers manquants",
                         missing=missing_files)
            return result
        
        total_files = len(EXPECTED_HTML_FILES) + 1  # +1 pour CSS
        result.success(f"Tous les fichiers présents ({total_files})",
                      html_files=len(EXPECTED_HTML_FILES),
                      css_file=1)
        return result
    
    except Exception as e:
        result.failure(f"Erreur: {e}")
        return result


# ============================================================================
# TEST 2: STRUCTURE HTML
# ============================================================================

def test_html_structure() -> TestResult:
    """Vérifie structure HTML (title, h1, navigation)."""
    result = TestResult("Structure HTML Pages")
    
    try:
        issues = []
        
        for filename in EXPECTED_HTML_FILES:
            file_path = DOCS_SITE_DIR / filename
            
            if not file_path.exists():
                issues.append({
                    "file": filename,
                    "issue": "Fichier manquant"
                })
                continue
            
            content = file_path.read_text(encoding='utf-8')
            
            # Vérifier <title>
            if not re.search(r'<title>.*?</title>', content, re.IGNORECASE):
                issues.append({
                    "file": filename,
                    "issue": "Balise <title> manquante"
                })
            
            # Vérifier <h1>
            if not re.search(r'<h1>.*?</h1>', content, re.IGNORECASE):
                issues.append({
                    "file": filename,
                    "issue": "Balise <h1> manquante"
                })
            
            # Vérifier <nav>
            if not re.search(r'<nav>', content, re.IGNORECASE):
                issues.append({
                    "file": filename,
                    "issue": "Navigation <nav> manquante"
                })
            
            # Vérifier liens vers autres pages
            other_pages = [p for p in EXPECTED_HTML_FILES if p != filename]
            links_found = 0
            for other_page in other_pages:
                if f'href="{other_page}"' in content:
                    links_found += 1
            
            if links_found == 0:
                issues.append({
                    "file": filename,
                    "issue": "Aucun lien navigation vers autres pages"
                })
        
        if issues:
            result.failure(f"{len(issues)} problèmes structure détectés",
                         issues=issues)
            return result
        
        result.success("Structure HTML valide sur toutes les pages",
                      pages_validated=len(EXPECTED_HTML_FILES))
        return result
    
    except Exception as e:
        result.failure(f"Erreur: {e}")
        return result


# ============================================================================
# TEST 3: MOTS-CLÉS CRITIQUES
# ============================================================================

def test_critical_keywords() -> TestResult:
    """Vérifie présence mots-clés critiques dans chaque page."""
    result = TestResult("Mots-clés Critiques Présents")
    
    try:
        missing_keywords = []
        
        for filename, keywords in CRITICAL_KEYWORDS.items():
            file_path = DOCS_SITE_DIR / filename
            
            if not file_path.exists():
                missing_keywords.append({
                    "file": filename,
                    "issue": "Fichier manquant"
                })
                continue
            
            content = file_path.read_text(encoding='utf-8')
            
            for keyword in keywords:
                if keyword not in content:
                    missing_keywords.append({
                        "file": filename,
                        "keyword": keyword,
                        "issue": f"Mot-clé '{keyword}' absent"
                    })
        
        if missing_keywords:
            result.failure(f"{len(missing_keywords)} mots-clés manquants",
                         missing=missing_keywords)
            return result
        
        total_keywords = sum(len(kws) for kws in CRITICAL_KEYWORDS.values())
        result.success(f"Tous les mots-clés présents ({total_keywords})",
                      pages=len(CRITICAL_KEYWORDS),
                      keywords_per_page="variable")
        return result
    
    except Exception as e:
        result.failure(f"Erreur: {e}")
        return result


# ============================================================================
# TEST 4: ABSENCE TOKENS SENSIBLES
# ============================================================================

def test_no_sensitive_data() -> TestResult:
    """Vérifie qu'aucun token sensible n'est présent dans les pages."""
    result = TestResult("Absence Données Sensibles")
    
    try:
        sensitive_found = []
        
        for filename in EXPECTED_HTML_FILES:
            file_path = DOCS_SITE_DIR / filename
            
            if not file_path.exists():
                continue
            
            content = file_path.read_text(encoding='utf-8')
            
            for pattern in FORBIDDEN_PATTERNS:
                matches = re.findall(pattern, content, re.IGNORECASE)
                if matches:
                    sensitive_found.append({
                        "file": filename,
                        "pattern": pattern,
                        "matches": matches[:3]  # Limiter à 3 exemples
                    })
        
        if sensitive_found:
            result.failure(f"{len(sensitive_found)} patterns sensibles détectés",
                         sensitive=sensitive_found)
            return result
        
        result.success("Aucune donnée sensible détectée",
                      pages_scanned=len(EXPECTED_HTML_FILES),
                      patterns_checked=len(FORBIDDEN_PATTERNS))
        return result
    
    except Exception as e:
        result.failure(f"Erreur: {e}")
        return result


# ============================================================================
# TEST 5: LIENS NAVIGATION
# ============================================================================

def test_navigation_links() -> TestResult:
    """Vérifie que chaque page a des liens vers toutes les autres pages."""
    result = TestResult("Liens Navigation Internes")
    
    try:
        broken_navigation = []
        
        for filename in EXPECTED_HTML_FILES:
            file_path = DOCS_SITE_DIR / filename
            
            if not file_path.exists():
                broken_navigation.append({
                    "file": filename,
                    "issue": "Fichier manquant"
                })
                continue
            
            content = file_path.read_text(encoding='utf-8')
            
            # Chaque page doit avoir des liens vers toutes les autres pages
            other_pages = [p for p in EXPECTED_HTML_FILES if p != filename]
            missing_links = []
            
            for other_page in other_pages:
                if f'href="{other_page}"' not in content:
                    missing_links.append(other_page)
            
            if missing_links:
                broken_navigation.append({
                    "file": filename,
                    "missing_links": missing_links,
                    "issue": f"{len(missing_links)} liens manquants"
                })
        
        if broken_navigation:
            result.failure(f"{len(broken_navigation)} pages avec navigation incomplète",
                         broken=broken_navigation)
            return result
        
        total_links = len(EXPECTED_HTML_FILES) * (len(EXPECTED_HTML_FILES) - 1)
        result.success(f"Navigation complète ({total_links} liens internes)",
                      pages=len(EXPECTED_HTML_FILES))
        return result
    
    except Exception as e:
        result.failure(f"Erreur: {e}")
        return result


# ============================================================================
# TEST 6: CSS VALIDE
# ============================================================================

def test_css_valid() -> TestResult:
    """Vérifie que le fichier CSS existe et contient des règles basiques."""
    result = TestResult("CSS Valide")
    
    try:
        css_path = DOCS_SITE_DIR / EXPECTED_CSS_FILE
        
        if not css_path.exists():
            result.failure("Fichier CSS manquant")
            return result
        
        content = css_path.read_text(encoding='utf-8')
        
        # Vérifier présence règles CSS essentielles
        required_selectors = ["body", "header", "nav", "footer", "table", ".container"]
        missing_selectors = []
        
        for selector in required_selectors:
            if selector not in content:
                missing_selectors.append(selector)
        
        if missing_selectors:
            result.failure(f"{len(missing_selectors)} sélecteurs CSS manquants",
                         missing=missing_selectors)
            return result
        
        # Vérifier taille minimale (au moins 1 KB)
        size_kb = len(content) / 1024
        if size_kb < 1:
            result.failure(f"CSS trop petit ({size_kb:.1f} KB)",
                         expected_min="1 KB")
            return result
        
        result.success(f"CSS valide ({size_kb:.1f} KB)",
                      selectors_validated=len(required_selectors))
        return result
    
    except Exception as e:
        result.failure(f"Erreur: {e}")
        return result


# ============================================================================
# TEST 7: PRESETS DANS TOUTES LES PAGES
# ============================================================================

def test_presets_everywhere() -> TestResult:
    """Vérifie que les 4 presets sont mentionnés dans les pages principales."""
    result = TestResult("Presets Documentés Partout")
    
    try:
        presets = ["ECO", "STANDARD", "CINEMA", "ULTRA"]
        missing_presets = []
        
        # Pages critiques qui doivent mentionner tous les presets
        critical_pages = ["index.html", "cinema_rig.html", "presets.html", "user_guide.html"]
        
        for filename in critical_pages:
            file_path = DOCS_SITE_DIR / filename
            
            if not file_path.exists():
                missing_presets.append({
                    "file": filename,
                    "issue": "Fichier manquant"
                })
                continue
            
            content = file_path.read_text(encoding='utf-8')
            
            for preset in presets:
                if preset not in content:
                    missing_presets.append({
                        "file": filename,
                        "preset": preset,
                        "issue": f"Preset '{preset}' non mentionné"
                    })
        
        if missing_presets:
            result.failure(f"{len(missing_presets)} presets manquants",
                         missing=missing_presets)
            return result
        
        total_mentions = len(critical_pages) * len(presets)
        result.success(f"Tous les presets documentés ({total_mentions} mentions)",
                      pages=len(critical_pages),
                      presets=len(presets))
        return result
    
    except Exception as e:
        result.failure(f"Erreur: {e}")
        return result


# ============================================================================
# EXÉCUTION TESTS
# ============================================================================

def run_all_tests() -> Dict[str, TestResult]:
    """Exécute tous les tests site HTML."""
    
    print("\n" + "="*80)
    print("=== TEST PHASE P6.7 - VALIDATION SITE DOCUMENTATION HTML ===")
    print("="*80 + "\n")
    
    tests = []
    
    print("[1/7] Test existence fichiers...")
    tests.append(test_files_exist())
    
    print("[2/7] Test structure HTML...")
    tests.append(test_html_structure())
    
    print("[3/7] Test mots-clés critiques...")
    tests.append(test_critical_keywords())
    
    print("[4/7] Test absence données sensibles...")
    tests.append(test_no_sensitive_data())
    
    print("[5/7] Test liens navigation...")
    tests.append(test_navigation_links())
    
    print("[6/7] Test CSS valide...")
    tests.append(test_css_valid())
    
    print("[7/7] Test presets documentés...")
    tests.append(test_presets_everywhere())
    
    return {test.name: test for test in tests}


def print_test_summary(results: Dict[str, TestResult]):
    """Affiche résumé tests."""
    
    print("\n" + "="*80)
    print("=== RÉSULTATS TESTS P6.7 ===")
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
    print("TEST PHASE P6.7 - VALIDATION SITE DOCUMENTATION HTML")
    print("Date: 2025-11-19")
    print("="*80)
    
    # Exécuter tests
    results = run_all_tests()
    
    # Afficher résumé
    all_passed = print_test_summary(results)
    
    # Exit code
    if all_passed:
        print("[TEST P6.7] ✓✓✓ TOUS LES TESTS RÉUSSIS ✓✓✓\n")
        import sys
        sys.exit(0)
    else:
        print("[TEST P6.7] ✗✗✗ CERTAINS TESTS ONT ÉCHOUÉ ✗✗✗\n")
        import sys
        sys.exit(1)
