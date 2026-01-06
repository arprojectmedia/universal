"""
Test du systeme de nettoyage final
Cree une structure de test avec fichiers inutiles et verifie la suppression
"""

import os
import shutil
import sys
from pathlib import Path

def create_test_structure():
    """Cree une structure de test avec fichiers utiles et inutiles"""
    
    test_base = r"C:\clients\test_cleanup"
    
    print("\n" + "="*70)
    print("[TEST] Creation de la structure de test...")
    print("="*70)
    
    # Supprimer structure existante
    if os.path.exists(test_base):
        shutil.rmtree(test_base)
    
    # Structure de base
    os.makedirs(test_base, exist_ok=True)
    
    # Dossiers a SUPPRIMER
    temp_dir = os.path.join(test_base, 'temp')
    images_dir = os.path.join(test_base, 'images')
    videos_dir = os.path.join(test_base, 'videos')
    rejets_dir = os.path.join(test_base, 'rejets')
    proxy_dir = os.path.join(test_base, 'Proxy')
    
    for d in [temp_dir, images_dir, videos_dir, rejets_dir, proxy_dir]:
        os.makedirs(d, exist_ok=True)
        # Creer quelques fichiers dedans
        for i in range(3):
            with open(os.path.join(d, f'fichier_{i}.jpg'), 'w') as f:
                f.write('test')
    
    print(f"[OK] Cree dossiers temporaires : temp, images, videos, rejets, Proxy")
    
    # Dossier exports (a PRESERVER)
    exports_dir = os.path.join(test_base, 'exports')
    os.makedirs(exports_dir, exist_ok=True)
    
    # Sous-dossiers exports avec preview a supprimer
    instagram_post = os.path.join(exports_dir, 'instagram', 'post')
    os.makedirs(instagram_post, exist_ok=True)
    
    # Photos finales (a PRESERVER)
    photos_dir = os.path.join(instagram_post, 'photos')
    os.makedirs(photos_dir, exist_ok=True)
    with open(os.path.join(photos_dir, 'photo_finale_1.jpg'), 'w') as f:
        f.write('contenu final')
    with open(os.path.join(photos_dir, 'photo_finale_2.jpg'), 'w') as f:
        f.write('contenu final')
    
    print(f"[OK] Cree dossier exports avec 2 photos finales")
    
    # Dossier preview (a SUPPRIMER)
    preview_dir = os.path.join(instagram_post, 'preview')
    os.makedirs(preview_dir, exist_ok=True)
    for i in range(5):
        with open(os.path.join(preview_dir, f'preview_{i}.jpg'), 'w') as f:
            f.write('preview')
    
    print(f"[OK] Cree dossier preview avec 5 fichiers")
    
    # Fichiers temporaires (a SUPPRIMER)
    fichiers_temp = [
        os.path.join(test_base, 'temp_file.tmp'),
        os.path.join(test_base, 'backup.bak'),
        os.path.join(test_base, '~temporary.txt'),
        os.path.join(test_base, 'cache.pyc'),
        os.path.join(test_base, 'Thumbs.db'),
        os.path.join(test_base, '.DS_Store'),
        os.path.join(exports_dir, 'debug.log')
    ]
    
    for f in fichiers_temp:
        with open(f, 'w') as file:
            file.write('temp')
    
    print(f"[OK] Cree {len(fichiers_temp)} fichiers temporaires/cache")
    
    # Dossier __pycache__ (a SUPPRIMER)
    pycache = os.path.join(test_base, '__pycache__')
    os.makedirs(pycache, exist_ok=True)
    with open(os.path.join(pycache, 'module.pyc'), 'w') as f:
        f.write('cache')
    
    print(f"[OK] Cree dossier __pycache__")
    
    # Fichier texte utile (a PRESERVER)
    texte_dir = os.path.join(exports_dir, 'texte')
    os.makedirs(texte_dir, exist_ok=True)
    with open(os.path.join(texte_dir, 'accroches_hashtags.txt'), 'w') as f:
        f.write('Contenu editorial important')
    
    print(f"[OK] Cree fichier texte important (a preserver)")
    
    # Dossier archive (a PRESERVER)
    archive_dir = os.path.join(test_base, 'archive')
    os.makedirs(archive_dir, exist_ok=True)
    with open(os.path.join(archive_dir, 'old_export.jpg'), 'w') as f:
        f.write('archive')
    
    print(f"[OK] Cree dossier archive (a preserver)")
    
    print("="*70)
    print("[TEST] Structure de test creee avec succes !")
    print("="*70 + "\n")
    
    return test_base


def count_structure(base_path):
    """Compte les fichiers et dossiers dans une structure"""
    nb_fichiers = 0
    nb_dossiers = 0
    
    for root, dirs, files in os.walk(base_path):
        nb_dossiers += len(dirs)
        nb_fichiers += len(files)
    
    return nb_fichiers, nb_dossiers


def verify_cleanup(base_path):
    """Verifie que le nettoyage a bien fonctionne"""
    
    print("\n" + "="*70)
    print("[VERIFICATION] Controle des suppressions...")
    print("="*70)
    
    tests_passed = 0
    tests_failed = 0
    
    # Verifier que les dossiers temporaires sont supprimes
    dossiers_supprimes = ['temp', 'images', 'videos', 'rejets', 'Proxy']
    
    for d in dossiers_supprimes:
        path = os.path.join(base_path, d)
        if not os.path.exists(path):
            print(f"[OK] ✓ Dossier '{d}' correctement supprime")
            tests_passed += 1
        else:
            print(f"[ERREUR] ✗ Dossier '{d}' existe encore !")
            tests_failed += 1
    
    # Verifier que les dossiers preview sont supprimes
    if not os.path.exists(os.path.join(base_path, 'exports', 'instagram', 'post', 'preview')):
        print(f"[OK] ✓ Dossier 'preview' correctement supprime")
        tests_passed += 1
    else:
        print(f"[ERREUR] ✗ Dossier 'preview' existe encore !")
        tests_failed += 1
    
    # Verifier que les fichiers temporaires sont supprimes
    fichiers_temp = ['temp_file.tmp', 'backup.bak', '~temporary.txt', 
                     'cache.pyc', 'Thumbs.db', '.DS_Store']
    
    for f in fichiers_temp:
        path = os.path.join(base_path, f)
        if not os.path.exists(path):
            print(f"[OK] ✓ Fichier temporaire '{f}' correctement supprime")
            tests_passed += 1
        else:
            print(f"[ERREUR] ✗ Fichier '{f}' existe encore !")
            tests_failed += 1
    
    # Verifier que __pycache__ est supprime
    if not os.path.exists(os.path.join(base_path, '__pycache__')):
        print(f"[OK] ✓ Dossier '__pycache__' correctement supprime")
        tests_passed += 1
    else:
        print(f"[ERREUR] ✗ Dossier '__pycache__' existe encore !")
        tests_failed += 1
    
    # Verifier que les fichiers finaux sont preserves
    photos_dir = os.path.join(base_path, 'exports', 'instagram', 'post', 'photos')
    if os.path.exists(photos_dir):
        nb_photos = len([f for f in os.listdir(photos_dir) if f.endswith('.jpg')])
        if nb_photos == 2:
            print(f"[OK] ✓ Photos finales preservees ({nb_photos} fichiers)")
            tests_passed += 1
        else:
            print(f"[ERREUR] ✗ Photos finales incorrectes ({nb_photos} au lieu de 2)")
            tests_failed += 1
    else:
        print(f"[ERREUR] ✗ Dossier photos finales supprime !")
        tests_failed += 1
    
    # Verifier que le fichier texte est preserve
    texte_file = os.path.join(base_path, 'exports', 'texte', 'accroches_hashtags.txt')
    if os.path.exists(texte_file):
        print(f"[OK] ✓ Fichier texte preserve")
        tests_passed += 1
    else:
        print(f"[ERREUR] ✗ Fichier texte supprime !")
        tests_failed += 1
    
    # Verifier que l'archive est preservee
    archive_dir = os.path.join(base_path, 'archive')
    if os.path.exists(archive_dir) and len(os.listdir(archive_dir)) > 0:
        print(f"[OK] ✓ Dossier archive preserve")
        tests_passed += 1
    else:
        print(f"[ERREUR] ✗ Dossier archive supprime ou vide !")
        tests_failed += 1
    
    print("="*70)
    print(f"[VERIFICATION] Tests reussis : {tests_passed}/{tests_passed + tests_failed}")
    
    if tests_failed == 0:
        print(f"[VERIFICATION] ✓ Tous les tests sont passes !")
        return True
    else:
        print(f"[VERIFICATION] ✗ {tests_failed} tests ont echoue")
        return False


def test_final_cleanup():
    """Test complet du systeme de nettoyage final"""
    
    print("\n" + "="*70)
    print("TEST DU SYSTEME DE NETTOYAGE FINAL")
    print("="*70)
    
    # Creer la structure de test
    test_base = create_test_structure()
    
    # Compter avant nettoyage
    fichiers_avant, dossiers_avant = count_structure(test_base)
    print(f"\n[AVANT NETTOYAGE]")
    print(f"  - Fichiers : {fichiers_avant}")
    print(f"  - Dossiers : {dossiers_avant}")
    
    # Importer et executer le nettoyage
    sys.path.insert(0, '.')
    from script import final_cleanup
    
    try:
        final_cleanup(test_base)
    except Exception as e:
        print(f"\n[ERREUR] Echec du nettoyage : {e}")
        import traceback
        traceback.print_exc()
        return False
    
    # Compter apres nettoyage
    fichiers_apres, dossiers_apres = count_structure(test_base)
    print(f"\n[APRES NETTOYAGE]")
    print(f"  - Fichiers : {fichiers_apres}")
    print(f"  - Dossiers : {dossiers_apres}")
    print(f"\n[REDUCTION]")
    print(f"  - Fichiers supprimes : {fichiers_avant - fichiers_apres}")
    print(f"  - Dossiers supprimes : {dossiers_avant - dossiers_apres}")
    
    # Verifier que le nettoyage a bien fonctionne
    success = verify_cleanup(test_base)
    
    # Afficher la structure finale
    print("\n" + "="*70)
    print("[STRUCTURE FINALE]")
    print("="*70)
    for root, dirs, files in os.walk(test_base):
        level = root.replace(test_base, '').count(os.sep)
        indent = ' ' * 2 * level
        print(f"{indent}{os.path.basename(root)}/")
        subindent = ' ' * 2 * (level + 1)
        for file in files:
            print(f"{subindent}{file}")
    
    print("\n" + "="*70)
    if success:
        print("[TEST] ✓ Systeme de nettoyage final operationnel !")
        print("\nLe workflow supprime correctement :")
        print("  ✓ Dossiers temporaires (temp, images, videos, rejets, Proxy)")
        print("  ✓ Dossiers preview")
        print("  ✓ Fichiers temporaires (.tmp, .bak, ~, .pyc)")
        print("  ✓ Fichiers cache (Thumbs.db, .DS_Store, __pycache__)")
        print("\nLe workflow preserve :")
        print("  ✓ Dossier exports avec photos finales")
        print("  ✓ Fichiers texte (accroches, hashtags)")
        print("  ✓ Dossier archive")
    else:
        print("[TEST] ✗ Des problemes ont ete detectes")
    print("="*70 + "\n")
    
    # Nettoyage de la structure de test
    print("[NETTOYAGE] Suppression de la structure de test...")
    try:
        shutil.rmtree(test_base)
        print(f"[OK] Structure de test supprimee : {test_base}")
    except Exception as e:
        print(f"[WARN] Impossible de supprimer {test_base} : {e}")
    
    return success


if __name__ == "__main__":
    try:
        success = test_final_cleanup()
        sys.exit(0 if success else 1)
    except Exception as e:
        print(f"\n[ERREUR FATALE] {e}")
        import traceback
        traceback.print_exc()
        sys.exit(1)
