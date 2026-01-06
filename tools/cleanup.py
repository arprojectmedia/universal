#!/usr/bin/env python3
"""
tools/cleanup.py
Nettoyage post-production automatique

Fonctionnalités:
- Archive les exports/vidéos dans un ZIP horodaté
- Supprime les fichiers temporaires inutiles (temp, cache, logs, etc.)
- Sécurité: refuse nettoyage si chemin trop haut dans arborescence
- Mode dry-run pour prévisualiser les actions
"""

import os
import shutil
import zipfile
import datetime


def clean_after_run(
    client_root: str,
    keep=('exports', 'videos'),
    delete=('temp', 'images', 'frames', 'preview', 'logs', 'cache',
            '.pytest_cache', '__pycache__', '.mypy_cache', '.ruff_cache', '.playwright'),
    dry_run=False,
    archive_zip=True
):
    """
    Nettoyage post-production : archive les exports/vidéos et supprime les fichiers temporaires inutiles.
    
    Args:
        client_root: Chemin racine du dossier client (ex: C:\\AR-Project\\client_name)
        keep: Tuple des dossiers à conserver et archiver (défaut: exports, videos)
        delete: Tuple des dossiers à supprimer (défaut: temp, cache, logs, etc.)
        dry_run: Si True, affiche les actions sans les exécuter (défaut: False)
        archive_zip: Si True, crée un ZIP des dossiers à conserver (défaut: True)
    
    Returns:
        None
    
    Exemples:
        >>> # Nettoyage standard
        >>> clean_after_run("C:\\AR-Project\\mon_client")
        
        >>> # Prévisualisation (dry-run)
        >>> clean_after_run("C:\\AR-Project\\mon_client", dry_run=True)
        
        >>> # Nettoyage sans archivage
        >>> clean_after_run("C:\\AR-Project\\mon_client", archive_zip=False)
    """
    
    # Vérification sécurité
    if not client_root or not os.path.exists(client_root):
        print(f"[ERREUR] Chemin client invalide : {client_root}")
        return
    
    # Sécurité: refuser nettoyage si chemin trop haut dans l'arborescence
    normalized_path = os.path.normpath(client_root).lower()
    if len(client_root) < 5:
        print("[SECURITE] Nettoyage refusé : chemin trop court (risque de suppression racine).")
        return
    
    # Vérifier que le chemin contient bien un projet (AR-Project, clients, etc.)
    safe_patterns = ['\\ar-project\\', '\\clients\\', '\\projects\\', '\\output\\']
    if normalized_path.startswith(('c:\\', 'd:\\')) and not any(pattern in normalized_path for pattern in safe_patterns):
        print("[SECURITE] Nettoyage refusé : chemin trop haut dans l'arborescence.")
        print(f"[SECURITE] Chemin doit contenir un des patterns: {', '.join(safe_patterns)}")
        return
    
    print(f"[INFO] Nettoyage de {client_root}")
    if dry_run:
        print("[DRY-RUN] Mode prévisualisation - aucune action ne sera effectuée")
    
    archives_dir = os.path.join(client_root, "archives")
    
    # Archive exports & vidéos
    if archive_zip:
        if not dry_run:
            os.makedirs(archives_dir, exist_ok=True)
        
        timestamp = datetime.datetime.now().strftime("%y%m%d_%H%M")
        zip_name = os.path.join(archives_dir, f"{timestamp}_client.zip")
        
        print(f"\n[ZIP] Création archive: {zip_name}")
        
        if not dry_run:
            with zipfile.ZipFile(zip_name, "w", zipfile.ZIP_DEFLATED) as zipf:
                for folder in keep:
                    path = os.path.join(client_root, folder)
                    if os.path.exists(path):
                        file_count = 0
                        for root, _, files in os.walk(path):
                            for f in files:
                                full_path = os.path.join(root, f)
                                rel_path = os.path.relpath(full_path, client_root)
                                zipf.write(full_path, rel_path)
                                file_count += 1
                        print(f"  ✓ {folder} archivé ({file_count} fichiers)")
                    else:
                        print(f"  ⊘ {folder} inexistant")
        else:
            for folder in keep:
                path = os.path.join(client_root, folder)
                if os.path.exists(path):
                    file_count = sum(1 for _, _, files in os.walk(path) for _ in files)
                    print(f"  [PREVIEW] {folder} → {file_count} fichiers")
                else:
                    print(f"  [SKIP] {folder} inexistant")
    
    # Suppression des dossiers inutiles
    print("\n[DELETE] Suppression fichiers temporaires:")
    deleted_count = 0
    skipped_count = 0
    
    for d in delete:
        path = os.path.join(client_root, d)
        if os.path.exists(path):
            if os.path.isdir(path):
                # Compter fichiers pour statistiques
                file_count = sum(1 for _, _, files in os.walk(path) for _ in files)
                
                if not dry_run:
                    shutil.rmtree(path, ignore_errors=True)
                    print(f"  ✓ {d} supprimé ({file_count} fichiers)")
                    deleted_count += 1
                else:
                    print(f"  [PREVIEW] {d} ({file_count} fichiers)")
            else:
                # Fichier unique
                if not dry_run:
                    os.remove(path)
                    print(f"  ✓ {d} supprimé")
                    deleted_count += 1
                else:
                    print(f"  [PREVIEW] {d} (fichier)")
        else:
            print(f"  ⊘ {d} inexistant")
            skipped_count += 1
    
    # Résumé
    print("\n" + "=" * 60)
    if not dry_run:
        print(f"[OK] Nettoyage terminé : {deleted_count} éléments supprimés, {skipped_count} ignorés")
        if archive_zip:
            print(f"[OK] Archive créée : {zip_name}")
    else:
        print(f"[DRY-RUN] Aperçu terminé : {len([d for d in delete if os.path.exists(os.path.join(client_root, d))])} éléments à supprimer")


if __name__ == "__main__":
    import sys
    
    # Exemples d'utilisation
    print("🧹 Cleanup Tool - Nettoyage Post-Production")
    print("=" * 60)
    
    if len(sys.argv) > 1:
        client_path = sys.argv[1]
        dry_run = "--dry-run" in sys.argv or "-n" in sys.argv
        no_archive = "--no-archive" in sys.argv
        
        clean_after_run(
            client_path,
            dry_run=dry_run,
            archive_zip=not no_archive
        )
    else:
        print("\nUsage:")
        print("  python tools/cleanup.py <client_path> [options]")
        print("\nOptions:")
        print("  --dry-run, -n     Prévisualisation sans exécution")
        print("  --no-archive      Pas d'archivage ZIP")
        print("\nExemples:")
        print('  python tools/cleanup.py "C:\\AR-Project\\mon_client"')
        print('  python tools/cleanup.py "C:\\AR-Project\\mon_client" --dry-run')
        print('  python tools/cleanup.py "C:\\AR-Project\\mon_client" --no-archive')
        print("\n⚠️  Aucun chemin client fourni - affichage aide")
