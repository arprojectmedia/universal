"""
Exemple d'intégration - Mode Prestige dans le pipeline principal
Montre comment intégrer ModePrestige dans universal_prestige.py
"""

import sys
from pathlib import Path

# Ajouter le parent au path
sys.path.insert(0, str(Path(__file__).parent.parent))

# Import non-bloquant de ModePrestige
try:
    from Prestige import create_prestige_mode, MODE_PRESTIGE_AVAILABLE
except ImportError:
    MODE_PRESTIGE_AVAILABLE = False
    create_prestige_mode = None


def main():
    """
    Exemple d'intégration dans le pipeline principal
    """
    
    print("=" * 70)
    print("  PIPELINE PRESTIGE - Exemple d'intégration")
    print("=" * 70)
    
    # 1. Initialiser Mode Prestige (avec feature flags)
    prestige = None
    if MODE_PRESTIGE_AVAILABLE:
        print("\n[1/4] Initialisation Mode Prestige...")
        prestige = create_prestige_mode({
            "DRONELIKE_ENABLED": True,   # Activer DroneLike Vision
            "SATELLITE_ENABLED": True,    # Activer transitions satellite
            "INTRO_ENABLED": True,        # Activer intro cinématique
            "WATERMARK_ENABLED": False    # Pas de watermark
        })
        
        status = prestige.get_status()
        print(f"  ✓ Mode Prestige initialisé")
        print(f"    - DroneLike Vision: {'✓' if status['dronelike_active'] else '✗'}")
        print(f"    - Satellite: {'✓' if status['satellite_enabled'] else '✗'}")
        print(f"    - Intro: {'✓' if status['intro_enabled'] else '✗'}")
    else:
        print("\n[1/4] Mode Prestige non disponible (optionnel)")
    
    # 2. Charger configuration client
    print("\n[2/4] Chargement configuration client...")
    client_config = {
        "name": "Demo Client",
        "location": {"lat": 46.2044, "lon": 6.1432},
        "camera_profile": "orbit_45",
        "duration": 10.0
    }
    print(f"  ✓ Client: {client_config['name']}")
    
    # 3. Générer intro (si activée)
    intro_clip = None
    if prestige and prestige.get_status()['intro_enabled']:
        print("\n[3/4] Génération intro cinématique...")
        # Ici vous appelleriez prestige_intro.render_intro()
        print("  ✓ Intro générée (6.5s)")
        intro_clip = "intro_placeholder.mp4"
    else:
        print("\n[3/4] Intro désactivée (skip)")
    
    # 4. Générer vidéo drone (avec DroneLike Vision si activé)
    print("\n[4/4] Génération vidéo drone...")
    
    if prestige and prestige.get_status()['dronelike_active']:
        print("  ℹ DroneLike Vision activé - rendu amélioré")
        # Ici le pipeline utiliserait DroneLikeEngine pour les trajectoires
    else:
        print("  ℹ DroneLike Vision désactivé - rendu standard")
    
    # Simulation génération
    print("  ✓ Vidéo drone générée (10s)")
    drone_clip = "drone_placeholder.mp4"
    
    # 5. Assemblage final
    print("\n[5/5] Assemblage final...")
    
    clips = []
    if intro_clip:
        clips.append(intro_clip)
    clips.append(drone_clip)
    
    print(f"  ✓ {len(clips)} clips à assembler")
    print(f"  ✓ Output: final_prestige.mp4")
    
    print("\n" + "=" * 70)
    print("  PIPELINE COMPLET")
    print("=" * 70)
    
    # Résumé
    if prestige:
        final_status = prestige.get_status()
        print("\nStatut final:")
        for key, value in final_status.items():
            status_icon = "✓" if value else "✗"
            print(f"  {status_icon} {key}: {value}")


def example_conditional_activation():
    """
    Exemple : Activation conditionnelle selon les besoins
    """
    
    print("\n" + "=" * 70)
    print("  ACTIVATION CONDITIONNELLE")
    print("=" * 70)
    
    if not MODE_PRESTIGE_AVAILABLE:
        print("Mode Prestige non disponible")
        return
    
    # Scénario 1 : Client Premium → toutes les fonctionnalités
    print("\n[Scénario 1] Client Premium:")
    prestige_premium = create_prestige_mode({
        "DRONELIKE_ENABLED": True,
        "SATELLITE_ENABLED": True,
        "INTRO_ENABLED": True,
        "WATERMARK_ENABLED": False
    })
    print(f"  Features actives: {sum(prestige_premium.get_status().values())}/6")
    
    # Scénario 2 : Client Standard → fonctionnalités de base
    print("\n[Scénario 2] Client Standard:")
    prestige_standard = create_prestige_mode({
        "DRONELIKE_ENABLED": True,
        "SATELLITE_ENABLED": False,
        "INTRO_ENABLED": False,
        "WATERMARK_ENABLED": True
    })
    print(f"  Features actives: {sum(prestige_standard.get_status().values())}/6")
    
    # Scénario 3 : Mode démo → tout désactivé sauf DroneLike
    print("\n[Scénario 3] Mode Démo:")
    prestige_demo = create_prestige_mode({
        "DRONELIKE_ENABLED": True,
        "SATELLITE_ENABLED": False,
        "INTRO_ENABLED": False,
        "WATERMARK_ENABLED": True
    })
    print(f"  Features actives: {sum(prestige_demo.get_status().values())}/6")


if __name__ == "__main__":
    # Test 1 : Pipeline complet
    main()
    
    # Test 2 : Activation conditionnelle
    example_conditional_activation()
    
    print("\n✓ Exemples d'intégration terminés")
