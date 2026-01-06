#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
TEST_EXPORTS_I18N.PY
=====================
Tests de validation multilingues pour les modules d'export.

Teste:
- Messages d'export en FR/EN/ZH/RU
- Exports photos/vidéos/stories/reels
- Messages de progression, succès, erreurs
- Logs et statistiques d'export
- Messages de cleanup/nettoyage

Author: Phase P4 - Exports Pipeline
Date: 2025
Version: 1.0
"""

import os
import sys

# Import du système i18n
try:
    from i18n_manager import t, set_language, get_language
    I18N_AVAILABLE = True
except ImportError as e:
    print(f"[ERROR] i18n_manager non disponible: {e}")
    sys.exit(1)

print("=" * 80)
print("TESTS EXPORTS I18N - MULTILINGUAL VALIDATION")
print("=" * 80)
print()

# Liste des langues supportées
LANGUAGES = ['fr', 'en', 'zh', 'ru']

# Compteur de tests
tests_passed = 0
tests_failed = 0


def test_tag_translations():
    """Test 1: Vérifier que tous les tags d'export sont traduits"""
    global tests_passed, tests_failed
    
    print("[TEST 1] Tags d'export (INFO, EXPORT, ERROR, etc.)")
    print("-" * 80)
    
    tag_keys = [
        'exports.tag_info',
        'exports.tag_export',
        'exports.tag_image',
        'exports.tag_pipeline',
        'exports.tag_rejet',
        'exports.tag_clean',
        'exports.tag_warn',
        'exports.tag_error',
        'exports.tag_ok',
        'exports.tag_4k',
        'exports.tag_8k',
        'exports.tag_nettoyage'
    ]
    
    for lang in LANGUAGES:
        set_language(lang)
        print(f"\n  [{lang.upper()}] Testing tags...")
        
        for key in tag_keys:
            translation = t(key)
            
            # Vérifier que la traduction n'est pas la clé elle-même
            if translation == f"[{key}]" or translation == key:
                print(f"    ✗ {key}: MISSING")
                tests_failed += 1
            else:
                print(f"    ✓ {key}: {translation}")
                tests_passed += 1
    
    print()


def test_export_messages():
    """Test 2: Messages d'export (progression, succès, erreurs)"""
    global tests_passed, tests_failed
    
    print("[TEST 2] Messages d'export")
    print("-" * 80)
    
    export_keys = [
        'exports.ffmpeg_available',
        'exports.ffmpeg_not_found',
        'exports.async_export_started',
        'exports.image_exported',
        'exports.save_error',
        'exports.pipeline_processing',
        'exports.pipeline_ok',
        'exports.export_for_network',
        'exports.no_files_found'
    ]
    
    test_params = {
        'output_path': '/tmp/test.jpg',
        'quality': 95,
        'filename': 'test.jpg',
        'reseau': 'Instagram',
        'format_nom': 'Story',
        'client': 'test_client',
        'dossier_source': '/tmp/source',
        'e': 'Test error'
    }
    
    for lang in LANGUAGES:
        set_language(lang)
        print(f"\n  [{lang.upper()}] Testing export messages...")
        
        for key in export_keys:
            translation = t(key, **test_params)
            
            if translation == f"[{key}]" or translation == key:
                print(f"    ✗ {key}: MISSING")
                tests_failed += 1
            else:
                # Afficher seulement les premiers 60 caractères
                display = translation[:60] + "..." if len(translation) > 60 else translation
                print(f"    ✓ {key}: {display}")
                tests_passed += 1
    
    print()


def test_rejection_messages():
    """Test 3: Messages de rejet (qualité insuffisante)"""
    global tests_passed, tests_failed
    
    print("[TEST 3] Messages de rejet")
    print("-" * 80)
    
    reject_keys = [
        'exports.rejected_quality',
        'exports.rejected_error',
        'exports.processing_error',
        'exports.files_rejected'
    ]
    
    test_params = {
        'fichier': 'image_test.jpg',
        'e': 'Erreur test',
        'count': 5
    }
    
    for lang in LANGUAGES:
        set_language(lang)
        print(f"\n  [{lang.upper()}] Testing rejection messages...")
        
        for key in reject_keys:
            translation = t(key, **test_params)
            
            if translation == f"[{key}]" or translation == key:
                print(f"    ✗ {key}: MISSING")
                tests_failed += 1
            else:
                display = translation[:60] + "..." if len(translation) > 60 else translation
                print(f"    ✓ {key}: {display}")
                tests_passed += 1
    
    print()


def test_photo_video_export():
    """Test 4: Export photos et vidéos"""
    global tests_passed, tests_failed
    
    print("[TEST 4] Export photos/vidéos")
    print("-" * 80)
    
    export_keys = [
        'exports.photo_exported',
        'exports.video_exported',
        'exports.copy_error'
    ]
    
    test_params = {
        'nom_fichier': 'photo_001.jpg',
        'fichier': 'video_001.mp4',
        'e': 'Permission denied'
    }
    
    for lang in LANGUAGES:
        set_language(lang)
        print(f"\n  [{lang.upper()}] Testing photo/video export...")
        
        for key in export_keys:
            translation = t(key, **test_params)
            
            if translation == f"[{key}]" or translation == key:
                print(f"    ✗ {key}: MISSING")
                tests_failed += 1
            else:
                print(f"    ✓ {key}: {translation}")
                tests_passed += 1
    
    print()


def test_preview_collage():
    """Test 5: Génération de collages preview"""
    global tests_passed, tests_failed
    
    print("[TEST 5] Preview collages")
    print("-" * 80)
    
    preview_keys = [
        'exports.preview_folder_not_found',
        'exports.no_images_for_collage',
        'exports.preview_image_error',
        'exports.collage_generated',
        'exports.collage_save_error'
    ]
    
    test_params = {
        'search_root': '/tmp/exports',
        'img_path': '/tmp/image.jpg',
        'out_path': '/tmp/collage.jpg',
        'e': 'Disk full'
    }
    
    for lang in LANGUAGES:
        set_language(lang)
        print(f"\n  [{lang.upper()}] Testing preview collage...")
        
        for key in preview_keys:
            translation = t(key, **test_params)
            
            if translation == f"[{key}]" or translation == key:
                print(f"    ✗ {key}: MISSING")
                tests_failed += 1
            else:
                display = translation[:60] + "..." if len(translation) > 60 else translation
                print(f"    ✓ {key}: {display}")
                tests_passed += 1
    
    print()


def test_cleanup_messages():
    """Test 6: Messages de nettoyage final"""
    global tests_passed, tests_failed
    
    print("[TEST 6] Nettoyage final (cleanup)")
    print("-" * 80)
    
    cleanup_keys = [
        'exports.cleanup_header',
        'exports.folder_deleted',
        'exports.folder_delete_error',
        'exports.preview_deleted',
        'exports.cache_deleted',
        'exports.temp_file_deleted',
        'exports.cache_file_deleted',
        'exports.backup_deleted',
        'exports.empty_folder_deleted',
        'exports.cleanup_complete',
        'exports.cleanup_stats_folders',
        'exports.cleanup_stats_files',
        'exports.folders_preserved',
        'exports.exports_folder_preserved',
        'exports.archive_folder_preserved'
    ]
    
    test_params = {
        'basename': 'temp',
        'nb_fichiers': 42,
        'dossier': '/tmp/temp',
        'path': '.../temp',
        'f': 'cache.tmp',
        'fichier_path': '/tmp/cache.tmp',
        'dossiers_supprimes': 5,
        'fichiers_supprimes': 123,
        'base_client': 'C:/clients/test_client',
        'e': 'Access denied'
    }
    
    for lang in LANGUAGES:
        set_language(lang)
        print(f"\n  [{lang.upper()}] Testing cleanup messages...")
        
        for key in cleanup_keys:
            translation = t(key, **test_params)
            
            if translation == f"[{key}]" or translation == key:
                print(f"    ✗ {key}: MISSING")
                tests_failed += 1
            else:
                display = translation[:60] + "..." if len(translation) > 60 else translation
                print(f"    ✓ {key}: {display}")
                tests_passed += 1
    
    print()


def test_8k_export():
    """Test 7: Export 8K AI"""
    global tests_passed, tests_failed
    
    print("[TEST 7] Export 8K AI")
    print("-" * 80)
    
    export_8k_keys = [
        'exports.8k_opencv_required',
        'exports.8k_pil_required',
        'exports.8k_upscaling_started',
        'exports.8k_upscaling_complete',
        'exports.8k_method_selected',
        'exports.8k_fallback_lanczos',
        'exports.8k_encoding_started',
        'exports.8k_encoding_complete',
        'exports.8k_export_error'
    ]
    
    test_params = {
        'output_path': '/tmp/output_8k.mp4',
        'method': 'Lanczos',
        'e': 'CUDA not available'
    }
    
    for lang in LANGUAGES:
        set_language(lang)
        print(f"\n  [{lang.upper()}] Testing 8K export...")
        
        for key in export_8k_keys:
            translation = t(key, **test_params)
            
            if translation == f"[{key}]" or translation == key:
                print(f"    ✗ {key}: MISSING")
                tests_failed += 1
            else:
                display = translation[:60] + "..." if len(translation) > 60 else translation
                print(f"    ✓ {key}: {display}")
                tests_passed += 1
    
    print()


def test_folder_names():
    """Test 8: Noms de dossiers traduits"""
    global tests_passed, tests_failed
    
    print("[TEST 8] Noms de dossiers")
    print("-" * 80)
    
    folder_keys = [
        'exports.folder_photos',
        'exports.folder_videos',
        'exports.folder_preview',
        'exports.folder_rejets',
        'exports.folder_exports'
    ]
    
    for lang in LANGUAGES:
        set_language(lang)
        print(f"\n  [{lang.upper()}] Testing folder names...")
        
        for key in folder_keys:
            translation = t(key)
            
            if translation == f"[{key}]" or translation == key:
                print(f"    ✗ {key}: MISSING")
                tests_failed += 1
            else:
                print(f"    ✓ {key}: {translation}")
                tests_passed += 1
    
    print()


# ============================================================================
# EXÉCUTION DES TESTS
# ============================================================================

if __name__ == "__main__":
    print("[INFO] Démarrage des tests multilingues pour exports...")
    print()
    
    # Exécuter tous les tests
    test_tag_translations()
    test_export_messages()
    test_rejection_messages()
    test_photo_video_export()
    test_preview_collage()
    test_cleanup_messages()
    test_8k_export()
    test_folder_names()
    
    # Résultats finaux
    print("=" * 80)
    print("RÉSULTATS FINAUX")
    print("=" * 80)
    print(f"✓ Tests réussis:  {tests_passed}")
    print(f"✗ Tests échoués:  {tests_failed}")
    print(f"Total:            {tests_passed + tests_failed}")
    print()
    
    if tests_failed == 0:
        print("[SUCCESS] ✓ TOUS LES TESTS EXPORTS I18N RÉUSSIS")
        print()
        print("Fonctionnalités testées:")
        print("  [OK] Tags d'export (INFO, EXPORT, ERROR, etc.)")
        print("  [OK] Messages de progression export")
        print("  [OK] Messages de rejet qualité")
        print("  [OK] Export photos/vidéos")
        print("  [OK] Génération preview collages")
        print("  [OK] Nettoyage final (cleanup)")
        print("  [OK] Export 8K AI")
        print("  [OK] Noms de dossiers traduits")
        print()
        print("Langues validées: FR, EN, ZH, RU")
        print("=" * 80)
        sys.exit(0)
    else:
        print(f"[FAILED] ✗ {tests_failed} TEST(S) ÉCHOUÉ(S)")
        print()
        print("⚠️ Certaines clés i18n sont manquantes ou incorrectes.")
        print("Veuillez vérifier les fichiers languages/*.json")
        print("=" * 80)
        sys.exit(1)
