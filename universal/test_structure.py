"""
Module de test - Vérification rapide sans dépendances lourdes
Ce script vérifie que la structure du module est correcte
"""

import os
from pathlib import Path

def test_structure():
    """Vérifie que tous les fichiers attendus existent"""
    
    base_dir = Path(__file__).parent
    
    # Fichiers attendus
    expected_files = [
        # Racine
        "universal_prestige.py",
        "demo_prestige.py",
        "requirements.txt",
        ".env.example",
        "__init__.py",
        
        # Documentation
        "README_PRESTIGE.md",
        "INSTALL.md",
        "QUICKSTART.md",
        "DELIVERY_SUMMARY.md",
        "CHANGELOG.md",
        
        # Scripts
        "setup_prestige.ps1",
        
        # Config
        "config/prestige.json",
        "config/clients/sample_client.json",
        
        # Module drone_live_vision
        "drone_live_vision/__init__.py",
        "drone_live_vision/pipeline.py",
        "drone_live_vision/geo_utils.py",
        "drone_live_vision/camera_profiles.py",
        "drone_live_vision/overlays.py",
        "drone_live_vision/audio_voice.py",
        "drone_live_vision/exporters.py",
        
        # Assets
        "assets/luts/cinematic.cube",
    ]
    
    # Dossiers attendus
    expected_dirs = [
        "config",
        "config/clients",
        "drone_live_vision",
        "assets",
        "assets/sfx",
        "assets/luts",
    ]
    
    print("=" * 60)
    print("TEST DE STRUCTURE - Module Prestige")
    print("=" * 60)
    print()
    
    # Vérifie les dossiers
    print("[1/2] Vérification dossiers...")
    missing_dirs = []
    for dir_path in expected_dirs:
        full_path = base_dir / dir_path
        if full_path.exists():
            print(f"  ✓ {dir_path}")
        else:
            print(f"  ✗ {dir_path} - MANQUANT")
            missing_dirs.append(dir_path)
    
    print()
    
    # Vérifie les fichiers
    print("[2/2] Vérification fichiers...")
    missing_files = []
    for file_path in expected_files:
        full_path = base_dir / file_path
        if full_path.exists():
            size_kb = os.path.getsize(full_path) / 1024
            print(f"  ✓ {file_path:45s} ({size_kb:6.1f} KB)")
        else:
            print(f"  ✗ {file_path} - MANQUANT")
            missing_files.append(file_path)
    
    print()
    print("=" * 60)
    
    # Résumé
    if not missing_dirs and not missing_files:
        print("✓ STRUCTURE COMPLÈTE - Tous les fichiers présents")
        print("=" * 60)
        print()
        print("Prochaines étapes:")
        print("  1. pip install -r requirements.txt")
        print("  2. python demo_prestige.py")
        print("  3. python universal_prestige.py --city 'Paris' --lang fr")
        print()
        return True
    else:
        print("✗ STRUCTURE INCOMPLÈTE")
        print("=" * 60)
        print()
        if missing_dirs:
            print("Dossiers manquants:")
            for d in missing_dirs:
                print(f"  - {d}")
        if missing_files:
            print("Fichiers manquants:")
            for f in missing_files:
                print(f"  - {f}")
        print()
        return False


if __name__ == "__main__":
    test_structure()
