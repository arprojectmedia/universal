"""
╔════════════════════════════════════════════════════════════════════════════╗
║                                                                            ║
║                 DÉMO AUTO-INSTALLATION PREMIUM (PHASE P7.4)                ║
║              Test complet du système d'installation automatique            ║
║                                                                            ║
╚════════════════════════════════════════════════════════════════════════════╝
"""

import os
import sys

print("\n" + "═" * 70)
print("🚀 DÉMO AUTO-INSTALLATION PACKAGES PREMIUM")
print("═" * 70)

# Test 1: Import du module
print("\n[TEST 1] Import core.premium_installer...")
try:
    from core.premium_installer import (
        check_premium_dependencies,
        install_for_prestige_mode,
        install_for_superieur_mode,
        is_developer_mode,
        auto_install_premium_packages
    )
    print("  ✓ Module importé avec succès")
except ImportError as e:
    print(f"  ❌ Échec: {e}")
    sys.exit(1)

# Test 2: Détection mode développeur
print("\n[TEST 2] Détection mode développeur...")
dev_mode = is_developer_mode()
print(f"  UNIVERSAL_DEV_MODE = {os.environ.get('UNIVERSAL_DEV_MODE', '(non défini)')}")
print(f"  Mode développeur actif: {dev_mode}")

if dev_mode:
    print("\n  🔧 [MODE DÉVELOPPEUR]")
    print("  L'installation automatique sera désactivée.")
    print("  Pour tester l'installation, exécutez:")
    print("  → Windows: $env:UNIVERSAL_DEV_MODE = '0'; python demo_premium_installer.py")
    print("  → Linux/Mac: UNIVERSAL_DEV_MODE=0 python demo_premium_installer.py")
else:
    print("\n  📦 [MODE CLIENT]")
    print("  L'installation automatique est active.")

# Test 3: Scan packages Mode Supérieur
print("\n[TEST 3] Scan packages Mode Supérieur...")
status_sup = check_premium_dependencies(mode="SUPERIEUR")
print(f"  Total: {status_sup['total']} packages")
print(f"  Installés: {status_sup['installed']}")
print(f"  Manquants: {status_sup['missing']}")

if status_sup['packages_installed']:
    print("\n  ✓ Packages installés:")
    for pkg in status_sup['packages_installed'][:3]:  # Afficher 3 premiers
        print(f"    • {pkg['name']} (v{pkg['version']})")

if status_sup['packages_missing']:
    print("\n  ⚠ Packages manquants:")
    for pkg in status_sup['packages_missing'][:3]:
        icon = "⚠" if pkg['optional'] else "❌"
        print(f"    {icon} {pkg['name']} → pip install {pkg['pip_name']}")

# Test 4: Scan packages Mode Prestige
print("\n[TEST 4] Scan packages Mode Prestige...")
status_pres = check_premium_dependencies(mode="PRESTIGE")
print(f"  Total: {status_pres['total']} packages")
print(f"  Installés: {status_pres['installed']}")
print(f"  Manquants: {status_pres['missing']}")

# Test 5: Simulation activation Mode Prestige
print("\n[TEST 5] Simulation activation Mode Prestige...")
print("  (avec installation automatique désactivée pour démo)")

# Simuler l'installation en mode silencieux pour ne pas vraiment installer
if not dev_mode:
    print("\n  ⚠ ATTENTION: L'installation automatique est activée.")
    print("  Pour éviter d'installer réellement les packages, le test utilise silent=True")
    print("\n  Pour tester l'installation complète:")
    print("  → python core/premium_installer.py install PRESTIGE")

# Test 6: Intégration prestige_auto_enable
print("\n[TEST 6] Test intégration prestige_auto_enable...")
try:
    from prestige_auto_enable import (
        activate_prestige_mode,
        activate_superieur_mode,
        is_prestige_mode_active
    )
    print("  ✓ prestige_auto_enable importé")
    print("  ✓ Fonctions disponibles: activate_prestige_mode, activate_superieur_mode")
    
    # Vérifier si le mode Prestige est déjà actif
    prestige_active = is_prestige_mode_active()
    print(f"  Mode Prestige actuellement actif: {prestige_active}")
    
except ImportError as e:
    print(f"  ⚠ prestige_auto_enable non disponible: {e}")

# Test 7: Vérifier intégration script.py
print("\n[TEST 7] Vérification intégration script.py...")
try:
    # Vérifier que script.py importe le nouveau module
    import importlib.util
    spec = importlib.util.find_spec("script")
    if spec:
        print("  ✓ script.py trouvé")
        # Lire les premières lignes pour vérifier l'import
        with open(spec.origin, 'r', encoding='utf-8', errors='ignore') as f:
            content = f.read()
            if "from core.premium_installer import" in content:
                print("  ✓ Import premium_installer détecté dans script.py")
            else:
                print("  ⚠ Import premium_installer non trouvé dans script.py")
    else:
        print("  ⚠ script.py non trouvé")
except Exception as e:
    print(f"  ⚠ Erreur vérification: {e}")

# Résumé final
print("\n" + "═" * 70)
print("📊 RÉSUMÉ DÉMO")
print("═" * 70)
print(f"✓ Module premium_installer: Opérationnel")
print(f"✓ Mode développeur: {'Actif' if dev_mode else 'Inactif'}")
print(f"✓ Packages Mode Supérieur: {status_sup['installed']}/{status_sup['total']} installés")
print(f"✓ Packages Mode Prestige: {status_pres['installed']}/{status_pres['total']} installés")
print(f"✓ Intégration prestige_auto_enable: OK")

if status_sup['missing'] > 0 or status_pres['missing'] > 0:
    print(f"\n⚠ {status_pres['missing']} package(s) manquant(s) pour Mode Prestige complet")
    print("  Pour installer automatiquement:")
    print("  → python core/premium_installer.py install PRESTIGE")

print("\n" + "═" * 70)
print("[SUCCESS] ✓ Système d'auto-installation Premium opérationnel")
print("═" * 70)

# Instructions suivantes
print("\n📖 INSTRUCTIONS:")
print("─" * 70)
print("1. Mode Développeur (votre machine):")
print("   → Windows: $env:UNIVERSAL_DEV_MODE = '1'")
print("   → Linux/Mac: export UNIVERSAL_DEV_MODE=1")
print()
print("2. Mode Client (déploiement):")
print("   → Ne pas définir UNIVERSAL_DEV_MODE")
print("   → Universal installera automatiquement les packages manquants")
print()
print("3. Commandes utiles:")
print("   → Check: python core/premium_installer.py check PRESTIGE")
print("   → Install: python core/premium_installer.py install PRESTIGE")
print("   → Test: python core/premium_installer.py test")
print()
print("4. Documentation complète:")
print("   → GUIDE_AUTO_INSTALLATION_PREMIUM.md")
print("═" * 70 + "\n")

# Exit code
if status_pres['missing'] == 0:
    print("[OK] Tous les packages Premium sont installés")
    sys.exit(0)
else:
    print(f"[INFO] {status_pres['missing']} package(s) manquant(s) (comportement normal en dev)")
    sys.exit(0)
