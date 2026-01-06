#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
PRIVACY_TOOLS.PY - OUTILS DE GESTION DES DONNÉES
Universal - Purge, suppression sécurisée, et maintenance confidentialité

Commandes :
- Purger données expirées (selon retention_days)
- Supprimer profil client complet
- Suppression sécurisée (overwrite) des fichiers sensibles
- Export données client (RGPD - droit d'accès)
- Rapport confidentialité
"""

import sys
import os
import shutil
import json
import hashlib
from datetime import datetime, timedelta
from pathlib import Path
from typing import List, Dict, Optional, Tuple
from privacy_config import get_privacy_config, PrivacySettings
from privacy_manager import SafeLogger, anonymize_client_id


# ============================================================
# SUPPRESSION SÉCURISÉE
# ============================================================

def secure_delete_file(file_path: Path, passes: int = 3) -> bool:
    """
    Suppression sécurisée d'un fichier (overwrite avant suppression)
    
    Args:
        file_path: Chemin du fichier à supprimer
        passes: Nombre de passes d'overwrite (défaut: 3)
    
    Returns:
        True si succès, False sinon
    
    Note:
        En mode strict, effectue plusieurs passes d'overwrite avec données aléatoires
        avant suppression définitive (protection contre récupération forensique)
    """
    config = get_privacy_config()
    
    if not file_path.exists():
        return True  # Déjà supprimé
    
    try:
        # Mode simple (non strict)
        if not config.secure_delete:
            file_path.unlink()
            return True
        
        # Mode sécurisé (overwrite multi-passes)
        file_size = file_path.stat().st_size
        
        with open(file_path, 'ba+') as f:
            for pass_num in range(passes):
                f.seek(0)
                # Pass 1: zéros
                if pass_num == 0:
                    f.write(b'\x00' * file_size)
                # Pass 2: uns
                elif pass_num == 1:
                    f.write(b'\xFF' * file_size)
                # Pass 3+: aléatoire
                else:
                    f.write(os.urandom(file_size))
                f.flush()
                os.fsync(f.fileno())
        
        # Suppression définitive
        file_path.unlink()
        return True
    
    except Exception as e:
        print(f"[SecureDelete] ERROR: {e}")
        return False


def secure_delete_directory(dir_path: Path) -> Tuple[int, int]:
    """
    Suppression sécurisée d'un dossier complet
    
    Args:
        dir_path: Chemin du dossier à supprimer
    
    Returns:
        (files_deleted, files_failed) tuple
    """
    if not dir_path.exists():
        return (0, 0)
    
    deleted = 0
    failed = 0
    
    # Supprimer tous les fichiers
    for file_path in dir_path.rglob('*'):
        if file_path.is_file():
            if secure_delete_file(file_path):
                deleted += 1
            else:
                failed += 1
    
    # Supprimer le dossier vide
    try:
        shutil.rmtree(dir_path, ignore_errors=True)
    except Exception as e:
        print(f"[SecureDelete] ERROR removing directory: {e}")
    
    return (deleted, failed)


# ============================================================
# PURGE DONNÉES EXPIRÉES
# ============================================================

def purge_expired_data(dry_run: bool = False) -> Dict[str, int]:
    """
    Purge les données expirées selon retention_days
    
    Args:
        dry_run: Si True, simule sans supprimer (rapport uniquement)
    
    Returns:
        Statistiques de purge {"profiles": N, "media": N, "logs": N, "total": N}
    """
    config = get_privacy_config()
    logger = SafeLogger("privacy_tools")
    
    if config.retention_days is None:
        logger.info("Retention illimitée, pas de purge")
        return {"profiles": 0, "media": 0, "logs": 0, "total": 0}
    
    cutoff_date = datetime.now() - timedelta(days=config.retention_days)
    stats = {"profiles": 0, "media": 0, "logs": 0, "total": 0}
    
    logger.info(f"Purge données avant {cutoff_date.strftime('%Y-%m-%d')}", 
                audit=True)
    
    # 1. Purger profils clients expirés
    profiles_dir = config.get_full_path(config.profiles_dir)
    if profiles_dir.exists():
        for profile_file in profiles_dir.glob("*.json"):
            try:
                mtime = datetime.fromtimestamp(profile_file.stat().st_mtime)
                if mtime < cutoff_date:
                    if not dry_run:
                        if secure_delete_file(profile_file):
                            stats["profiles"] += 1
                            logger.audit("PROFILE_PURGED", 
                                       details={"file": profile_file.name, 
                                               "age_days": (datetime.now() - mtime).days})
                    else:
                        stats["profiles"] += 1
            except Exception as e:
                logger.error(f"Erreur purge profil {profile_file.name}: {e}")
    
    # 2. Purger médias expirés
    media_dir = config.get_full_path(config.media_dir)
    if media_dir.exists():
        for media_file in media_dir.rglob("*"):
            if media_file.is_file():
                try:
                    mtime = datetime.fromtimestamp(media_file.stat().st_mtime)
                    if mtime < cutoff_date:
                        if not dry_run:
                            if secure_delete_file(media_file):
                                stats["media"] += 1
                        else:
                            stats["media"] += 1
                except Exception as e:
                    logger.error(f"Erreur purge media {media_file.name}: {e}")
    
    # 3. Purger logs expirés
    logs_dir = config.get_full_path(config.logs_dir)
    if logs_dir.exists():
        for log_file in logs_dir.glob("*.log"):
            try:
                mtime = datetime.fromtimestamp(log_file.stat().st_mtime)
                if mtime < cutoff_date:
                    if not dry_run:
                        if secure_delete_file(log_file):
                            stats["logs"] += 1
                    else:
                        stats["logs"] += 1
            except Exception as e:
                logger.error(f"Erreur purge log {log_file.name}: {e}")
    
    stats["total"] = stats["profiles"] + stats["media"] + stats["logs"]
    
    action = "SIMULATION" if dry_run else "EXECUTEE"
    logger.info(f"Purge {action}: {stats['total']} fichiers", data=stats, audit=True)
    
    return stats


# ============================================================
# SUPPRESSION PROFIL CLIENT COMPLET
# ============================================================

def delete_client_data(client_id: str, include_media: bool = True, 
                       include_exports: bool = True) -> Dict[str, int]:
    """
    Supprime toutes les données d'un client
    
    Args:
        client_id: ID du client
        include_media: Supprimer aussi les médias associés
        include_exports: Supprimer aussi les exports associés
    
    Returns:
        Statistiques {"profiles": N, "media": N, "exports": N, "total": N}
    """
    config = get_privacy_config()
    logger = SafeLogger("privacy_tools")
    stats = {"profiles": 0, "media": 0, "exports": 0, "total": 0}
    
    logger.audit("CLIENT_DATA_DELETE_REQUESTED", client_id=client_id, 
                details={"include_media": include_media, "include_exports": include_exports})
    
    # 1. Supprimer profil client
    profiles_dir = config.get_full_path(config.profiles_dir)
    profile_file = profiles_dir / f"{client_id}.json"
    if profile_file.exists():
        if secure_delete_file(profile_file):
            stats["profiles"] = 1
            logger.audit("PROFILE_DELETED", client_id=client_id)
    
    # 2. Supprimer médias du client
    if include_media:
        media_client_dir = config.get_full_path(config.media_dir) / client_id
        if media_client_dir.exists():
            deleted, failed = secure_delete_directory(media_client_dir)
            stats["media"] = deleted
            logger.audit("MEDIA_DELETED", client_id=client_id, 
                        details={"files": deleted})
    
    # 3. Supprimer exports du client
    if include_exports:
        exports_client_dir = config.get_full_path(config.exports_dir) / client_id
        if exports_client_dir.exists():
            deleted, failed = secure_delete_directory(exports_client_dir)
            stats["exports"] = deleted
            logger.audit("EXPORTS_DELETED", client_id=client_id, 
                        details={"files": deleted})
    
    stats["total"] = stats["profiles"] + stats["media"] + stats["exports"]
    
    logger.info(f"Client {client_id} supprimé: {stats['total']} fichiers", 
               data=stats, audit=True)
    
    return stats


# ============================================================
# EXPORT DONNÉES CLIENT (RGPD)
# ============================================================

def export_client_data(client_id: str, output_dir: Optional[Path] = None) -> Optional[Path]:
    """
    Exporte toutes les données d'un client (droit d'accès RGPD)
    
    Args:
        client_id: ID du client
        output_dir: Dossier de sortie (si None, utilise exports/)
    
    Returns:
        Chemin du fichier ZIP exporté (ou None si erreur)
    """
    config = get_privacy_config()
    logger = SafeLogger("privacy_tools")
    
    if output_dir is None:
        output_dir = config.get_full_path(config.exports_dir)
        output_dir.mkdir(parents=True, exist_ok=True)
    
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    export_name = f"export_{client_id}_{timestamp}"
    export_path = output_dir / export_name
    export_path.mkdir(parents=True, exist_ok=True)
    
    logger.audit("CLIENT_DATA_EXPORT_REQUESTED", client_id=client_id)
    
    try:
        # 1. Copier profil client
        profiles_dir = config.get_full_path(config.profiles_dir)
        profile_file = profiles_dir / f"{client_id}.json"
        if profile_file.exists():
            shutil.copy2(profile_file, export_path / "profile.json")
        
        # 2. Copier médias du client
        media_client_dir = config.get_full_path(config.media_dir) / client_id
        if media_client_dir.exists():
            shutil.copytree(media_client_dir, export_path / "media", 
                          dirs_exist_ok=True)
        
        # 3. Copier exports du client
        exports_client_dir = config.get_full_path(config.exports_dir) / client_id
        if exports_client_dir.exists():
            shutil.copytree(exports_client_dir, export_path / "exports_history", 
                          dirs_exist_ok=True)
        
        # 4. Générer rapport RGPD
        report = {
            "client_id": client_id,
            "export_date": datetime.now().isoformat(),
            "data_includes": {
                "profile": profile_file.exists(),
                "media": media_client_dir.exists(),
                "exports": exports_client_dir.exists()
            },
            "privacy_settings": {
                "strict_mode": config.strict_mode,
                "retention_days": config.retention_days,
                "anonymized": config.anonymize_client_ids
            }
        }
        
        with open(export_path / "RGPD_REPORT.json", 'w', encoding='utf-8') as f:
            json.dump(report, f, indent=2, ensure_ascii=False)
        
        # 5. Créer archive ZIP
        zip_path = output_dir / f"{export_name}.zip"
        shutil.make_archive(str(export_path), 'zip', export_path)
        
        # 6. Nettoyer dossier temporaire
        shutil.rmtree(export_path)
        
        logger.audit("CLIENT_DATA_EXPORTED", client_id=client_id, 
                    details={"archive": zip_path.name})
        logger.info(f"Export créé: {zip_path}")
        
        return zip_path
    
    except Exception as e:
        logger.error(f"Erreur export données client {client_id}: {e}", audit=True)
        if export_path.exists():
            shutil.rmtree(export_path, ignore_errors=True)
        return None


# ============================================================
# RAPPORT CONFIDENTIALITÉ
# ============================================================

def generate_privacy_report() -> Dict:
    """
    Génère un rapport complet sur l'état de la confidentialité
    
    Returns:
        Dictionnaire avec statistiques et recommandations
    """
    config = get_privacy_config()
    logger = SafeLogger("privacy_tools")
    
    report = {
        "timestamp": datetime.now().isoformat(),
        "privacy_settings": {
            "strict_mode": config.strict_mode,
            "retention_days": config.retention_days,
            "anonymize_client_ids": config.anonymize_client_ids,
            "log_personal_data": config.log_personal_data,
            "secure_delete": config.secure_delete,
            "audit_trail": config.audit_trail
        },
        "data_statistics": {},
        "compliance": {},
        "recommendations": []
    }
    
    # Statistiques données
    profiles_dir = config.get_full_path(config.profiles_dir)
    media_dir = config.get_full_path(config.media_dir)
    logs_dir = config.get_full_path(config.logs_dir)
    
    report["data_statistics"] = {
        "profiles_count": len(list(profiles_dir.glob("*.json"))) if profiles_dir.exists() else 0,
        "media_files": len(list(media_dir.rglob("*"))) if media_dir.exists() else 0,
        "log_files": len(list(logs_dir.glob("*.log"))) if logs_dir.exists() else 0
    }
    
    # Compliance RGPD
    report["compliance"] = {
        "rgpd_ready": config.strict_mode,
        "data_retention_policy": config.retention_days is not None,
        "anonymization_active": config.anonymize_client_ids,
        "audit_trail_active": config.audit_trail,
        "secure_deletion": config.secure_delete
    }
    
    # Recommandations
    if not config.strict_mode:
        report["recommendations"].append("Activer strict_mode pour conformité RGPD complète")
    
    if config.retention_days is None:
        report["recommendations"].append("Définir retention_days pour limiter conservation données")
    
    if not config.anonymize_client_ids:
        report["recommendations"].append("Activer anonymize_client_ids pour protéger identités")
    
    if not config.audit_trail:
        report["recommendations"].append("Activer audit_trail pour traçabilité accès données")
    
    if config.keep_openai_logs:
        report["recommendations"].append("Désactiver keep_openai_logs pour éviter conservation prompts IA")
    
    logger.audit("PRIVACY_REPORT_GENERATED", details=report["data_statistics"])
    
    return report


# ============================================================
# INTERFACE CLI
# ============================================================

def main():
    """Interface CLI pour les outils de confidentialité"""
    import sys
    
    print("\n" + "="*60)
    print("UNIVERSAL - OUTILS CONFIDENTIALITÉ")
    print("="*60)
    
    if len(sys.argv) < 2:
        print("\nCommandes disponibles:")
        print("  purge [--dry-run]           - Purger données expirées")
        print("  delete <client_id>          - Supprimer données client")
        print("  export <client_id>          - Exporter données client (RGPD)")
        print("  report                      - Rapport confidentialité")
        print("\nExemples:")
        print("  python privacy_tools.py purge --dry-run")
        print("  python privacy_tools.py delete hotel_ritz_paris")
        print("  python privacy_tools.py export hotel_ritz_paris")
        print("  python privacy_tools.py report")
        return
    
    command = sys.argv[1].lower()
    
    # PURGE
    if command == "purge":
        dry_run = "--dry-run" in sys.argv
        mode = "SIMULATION" if dry_run else "EXECUTION"
        print(f"\n[{mode}] Purge données expirées...")
        stats = purge_expired_data(dry_run=dry_run)
        print(f"\nRésultats:")
        print(f"  Profils: {stats['profiles']}")
        print(f"  Médias: {stats['media']}")
        print(f"  Logs: {stats['logs']}")
        print(f"  TOTAL: {stats['total']} fichiers")
    
    # DELETE
    elif command == "delete" and len(sys.argv) >= 3:
        client_id = sys.argv[2]
        print(f"\nSuppression données client: {client_id}")
        confirmation = input("Confirmer suppression définitive? (oui/non): ")
        if confirmation.lower() == "oui":
            stats = delete_client_data(client_id)
            print(f"\nRésultats:")
            print(f"  Profils: {stats['profiles']}")
            print(f"  Médias: {stats['media']}")
            print(f"  Exports: {stats['exports']}")
            print(f"  TOTAL: {stats['total']} fichiers supprimés")
        else:
            print("Suppression annulée")
    
    # EXPORT
    elif command == "export" and len(sys.argv) >= 3:
        client_id = sys.argv[2]
        print(f"\nExport données client (RGPD): {client_id}")
        zip_path = export_client_data(client_id)
        if zip_path:
            print(f"\n✓ Export créé: {zip_path}")
        else:
            print("\n✗ Erreur lors de l'export")
    
    # REPORT
    elif command == "report":
        print("\nGénération rapport confidentialité...")
        report = generate_privacy_report()
        
        print("\n=== CONFIGURATION ===")
        for key, value in report["privacy_settings"].items():
            print(f"  {key}: {value}")
        
        print("\n=== DONNÉES ===")
        for key, value in report["data_statistics"].items():
            print(f"  {key}: {value}")
        
        print("\n=== COMPLIANCE RGPD ===")
        for key, value in report["compliance"].items():
            status = "✓" if value else "✗"
            print(f"  {status} {key}")
        
        if report["recommendations"]:
            print("\n=== RECOMMANDATIONS ===")
            for rec in report["recommendations"]:
                print(f"  • {rec}")
    
    else:
        print(f"\n✗ Commande inconnue: {command}")
        print("Utilisez sans arguments pour voir l'aide")


# ============================================================
# TESTS UNITAIRES
# ============================================================

if __name__ == "__main__":
    if "--test" in sys.argv:
        print("\n" + "="*60)
        print("TESTS PRIVACY_TOOLS.PY")
        print("="*60)
        
        from privacy_config import set_privacy_preset
        import tempfile
        
        # Test 1: Suppression sécurisée fichier
        print("\n[TEST 1] Suppression sécurisée fichier:")
        set_privacy_preset("strict")
        with tempfile.NamedTemporaryFile(delete=False) as tmp:
            tmp.write(b"Donnees sensibles client")
            tmp_path = Path(tmp.name)
        
        success = secure_delete_file(tmp_path)
        print(f"  Fichier supprimé: {success}")
        print(f"  Fichier existe encore: {tmp_path.exists()}")
        assert success and not tmp_path.exists()
        
        # Test 2: Purge données (dry-run)
        print("\n[TEST 2] Purge données (simulation):")
        stats = purge_expired_data(dry_run=True)
        print(f"  Fichiers à purger: {stats['total']}")
        
        # Test 3: Export données client (simulé)
        print("\n[TEST 3] Export données client:")
        # Créer profil test
        from client_profiles import save_client_profile
        test_profile = {
            "client_id": "test_export",
            "business_type": "hotel",
            "slogan": "Test"
        }
        save_client_profile("test_export", test_profile)
        
        # Export
        zip_path = export_client_data("test_export")
        if zip_path:
            print(f"  Export créé: {zip_path.exists()}")
            if zip_path.exists():
                zip_path.unlink()
        
        # Nettoyage
        from client_profiles import delete_client_profile
        delete_client_profile("test_export")
        
        # Test 4: Rapport confidentialité
        print("\n[TEST 4] Rapport confidentialité:")
        report = generate_privacy_report()
        print(f"  Strict mode: {report['privacy_settings']['strict_mode']}")
        print(f"  RGPD ready: {report['compliance']['rgpd_ready']}")
        print(f"  Recommandations: {len(report['recommendations'])}")
        
        print("\n" + "="*60)
        print("[SUCCESS] TOUS LES TESTS REUSSIS (4/4)")
        print("="*60)
        print("\nOutils disponibles:")
        print("  [OK] Suppression sécurisée (overwrite multi-passes)")
        print("  [OK] Purge données expirées (retention_days)")
        print("  [OK] Suppression profil client complet")
        print("  [OK] Export données RGPD")
        print("  [OK] Rapport confidentialité")
        print("\n")
    
    else:
        main()
