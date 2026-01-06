"""
UNIVERSAL LAUNCHER - Point d'entrée sécurisé avec validation complète
Lance le programme après vérification de tous les systèmes
"""
import sys
import os

def print_header():
    """Affiche l'en-tête de lancement"""
    print("\n" + "="*70)
    print("[LAUNCH] UNIVERSAL - SYSTÈME DE PRODUCTION VIDÉO INTELLIGENT")
    print("="*70)
    print("Version: 1.0 (Production)")
    print("Modes: PRESTIGE (Drone 4K/8K) | SUPÉRIEUR (Stories IA)")
    print("="*70 + "\n")


def run_complete_validation() -> bool:
    """Exécute toutes les validations du système"""
    
    print_header()
    
    # ÉTAPE 0: Performance Guard (nouvelle étape)
    print("[INFO] ÉTAPE 0/5 - Performance Guard")
    print("-" * 70)
    try:
        from performance_guard import run_performance_guard, cleanup_protection
        guard_report = run_performance_guard(silent=False)
        print(f"[OK] Mode {guard_report.get('mode', 'SUPERIEUR')} activé")
        if guard_report.get('protected', False):
            print(f"[OK] Pipeline allégé garanti ({guard_report.get('modules_disabled', 0)} modules désactivés)")
        print()
    except Exception as e:
        print(f"[WARN] Performance Guard non disponible: {e}")
        print("Poursuite du lancement...\n")
    
    # ÉTAPE 1: System Check (modules globaux)
    print("[INFO] ÉTAPE 1/5 - System Check")
    print("-" * 70)
    try:
        from system_check import run_system_check
        if not run_system_check():
            print("\n[WARN]  System check a détecté des problèmes")
            response = input("\nContinuer quand même? (o/n): ").strip().lower()
            if response != 'o':
                return False
    except Exception as e:
        print(f"[WARN]  Erreur System Check: {e}")
        print("Poursuite du lancement...\n")
    
    # ÉTAPE 2: Auto-loader (chargement automatique)
    print("\n[INFO] ÉTAPE 2/5 - Auto-Loader")
    print("-" * 70)
    try:
        from module_auto_loader import auto_load_all_modules, get_modules_summary
        modules = auto_load_all_modules()
        summary = get_modules_summary()
        
        if summary['active'] == 0:
            print("\n[ERREUR] ERREUR: Aucun module n'a pu être chargé")
            return False
        
        print(f"[OK] {summary['active']} modules chargés avec succès")
        
    except Exception as e:
        print(f"[WARN]  Erreur Auto-Loader: {e}")
        print("Poursuite avec modules déjà importés...\n")
    
    # ÉTAPE 3: Validation MODE PRESTIGE
    print("\n[INFO] ÉTAPE 3/5 - Validation MODE PRESTIGE")
    print("-" * 70)
    try:
        from prestige_validator import validate_prestige_mode
        prestige_ready = validate_prestige_mode()
        
        if not prestige_ready:
            print("[WARN]  MODE PRESTIGE non complètement opérationnel")
            print("    (Certaines fonctionnalités utiliseront des fallbacks)\n")
        else:
            print("[OK] MODE PRESTIGE pleinement opérationnel\n")
            
    except Exception as e:
        print(f"[WARN]  Erreur validation PRESTIGE: {e}")
        print("MODE PRESTIGE pourrait avoir des limitations\n")
    
    # ÉTAPE 4: Validation MODE SUPÉRIEUR
    print("\n[INFO] ÉTAPE 4/5 - Validation MODE SUPÉRIEUR")
    print("-" * 70)
    try:
        from superieur_validator import validate_superieur_mode
        superieur_ready = validate_superieur_mode()
        
        if not superieur_ready:
            print("[WARN]  MODE SUPÉRIEUR non complètement opérationnel")
            print("    (Certaines fonctionnalités utiliseront des fallbacks)\n")
        else:
            print("[OK] MODE SUPÉRIEUR pleinement opérationnel\n")
            
    except Exception as e:
        print(f"[WARN]  Erreur validation SUPÉRIEUR: {e}")
        print("MODE SUPÉRIEUR pourrait avoir des limitations\n")
    
    # RÉSUMÉ FINAL
    print("="*70)
    print("[OK] VALIDATION COMPLÈTE TERMINÉE")
    print("="*70)
    print("\n[OK] Le système est prêt à être utilisé")
    print("   Des fallbacks sont en place pour les modules manquants")
    print("   Le programme s'adaptera automatiquement\n")
    
    return True


def launch_universal():
    """Lance le programme principal après validation"""
    
    # Validation complète
    if not run_complete_validation():
        print("\n[ERREUR] Lancement annulé - Validation échouée")
        return False
    
    # Import et lancement du script principal
    try:
        print("="*70)
        print("[PRESTIGE] LANCEMENT DU PROGRAMME PRINCIPAL")
        print("="*70 + "\n")
        
        # Le script principal est lancé via son __main__
        import script
        
        return True
        
    except Exception as e:
        print(f"\n[ERREUR] ERREUR lors du lancement: {e}")
        import traceback
        traceback.print_exc()
        return False
    
    finally:
        # Nettoyage des flags Performance Guard
        try:
            from performance_guard import cleanup_protection
            cleanup_protection()
        except:
            pass


if __name__ == "__main__":
    success = launch_universal()
    sys.exit(0 if success else 1)
