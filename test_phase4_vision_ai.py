"""
Test du moteur DroneLike Vision AI - PHASE 4
Validation complète génération vidéo drone IA
"""

import os
import sys

# Import des modules
try:
    from drone_virtual_engine import (
        MissionDroneVirtuelle, 
        SegmentDeVol, 
        Waypoint,
        generer_mission_drone_virtuelle
    )
    print("[TEST] ✓ drone_virtual_engine chargé")
except ImportError as e:
    print(f"[TEST] ✗ Impossible de charger drone_virtual_engine: {e}")
    sys.exit(1)

try:
    from drone_world_engine import generate_3d_preview
    print("[TEST] ✓ drone_world_engine chargé")
except ImportError as e:
    print(f"[TEST] ✗ Impossible de charger drone_world_engine: {e}")
    sys.exit(1)

try:
    from drone_vision_ai import generer_video_drone_ai
    print("[TEST] ✓ drone_vision_ai chargé")
except ImportError as e:
    print(f"[TEST] ✗ Impossible de charger drone_vision_ai: {e}")
    sys.exit(1)


def test_pipeline_complet():
    """
    Test end-to-end du pipeline PHASE 1-4.
    """
    print("\n" + "=" * 80)
    print("TEST PIPELINE COMPLET - PHASES 1-4")
    print("=" * 80 + "\n")
    
    # Configuration test
    lieu_test = "château de ripaille vongy 74200"
    scenario_test = "château vue de haut avec convives"
    style_test = "orbit"
    client_test = "test_phase4"
    
    output_folder = os.path.join("C:\\clients", client_test, "exports", "drone_virtuel_prestige")
    os.makedirs(output_folder, exist_ok=True)
    
    print(f"[TEST] Lieu: {lieu_test}")
    print(f"[TEST] Scénario: {scenario_test}")
    print(f"[TEST] Style: {style_test}")
    print(f"[TEST] Output: {output_folder}\n")
    
    # === PHASE 1: GÉNÉRATION PLAN DE VOL ===
    print("-" * 80)
    print("PHASE 1 - GÉNÉRATION PLAN DE VOL")
    print("-" * 80)
    
    try:
        mission = generer_mission_drone_virtuelle(
            lieu_input=lieu_test,
            scenario_description=scenario_test,
            style_tournage=style_test,
            client_name=client_test
        )
        print(f"[TEST] ✓ PHASE 1 réussie")
        print(f"[TEST]   - Segments: {len(mission.segments)}")
        print(f"[TEST]   - Waypoints: {mission.nombre_total_waypoints()}")
        print(f"[TEST]   - Durée: {mission.duree_totale():.1f}s\n")
    except Exception as e:
        print(f"[TEST] ✗ PHASE 1 échouée: {e}")
        return False
    
    # === PHASE 3: GÉNÉRATION PREVIEW 3D ===
    print("-" * 80)
    print("PHASE 3 - GÉNÉRATION PREVIEW 3D")
    print("-" * 80)
    
    try:
        success_3d = generate_3d_preview(mission, output_folder)
        if success_3d:
            frames_folder = os.path.join(output_folder, "3d_preview")
            if os.path.exists(frames_folder):
                frames_count = len([f for f in os.listdir(frames_folder) if f.endswith('.png')])
                print(f"[TEST] ✓ PHASE 3 réussie")
                print(f"[TEST]   - Frames 3D: {frames_count}")
                print(f"[TEST]   - Dossier: {frames_folder}\n")
            else:
                print(f"[TEST] ⚠ PHASE 3: dossier frames non trouvé")
                return False
        else:
            print(f"[TEST] ✗ PHASE 3 échouée")
            return False
    except Exception as e:
        print(f"[TEST] ✗ PHASE 3 échouée: {e}")
        import traceback
        traceback.print_exc()
        return False
    
    # === PHASE 4: GÉNÉRATION VIDÉO IA ===
    print("-" * 80)
    print("PHASE 4 - GÉNÉRATION VIDÉO IA")
    print("-" * 80)
    
    try:
        success_video = generer_video_drone_ai(mission, output_folder)
        if success_video:
            video_file = os.path.join(output_folder, "video", "drone_prestige_video.mp4")
            if os.path.exists(video_file):
                size_mb = os.path.getsize(video_file) / (1024 * 1024)
                print(f"[TEST] ✓ PHASE 4 réussie")
                print(f"[TEST]   - Vidéo: {video_file}")
                print(f"[TEST]   - Taille: {size_mb:.2f} MB\n")
            else:
                print(f"[TEST] ⚠ PHASE 4: vidéo non trouvée")
                return False
        else:
            print(f"[TEST] ✗ PHASE 4 échouée")
            return False
    except Exception as e:
        print(f"[TEST] ✗ PHASE 4 échouée: {e}")
        import traceback
        traceback.print_exc()
        return False
    
    # === RÉSUMÉ FINAL ===
    print("=" * 80)
    print("✓ TEST PIPELINE COMPLET RÉUSSI")
    print("=" * 80)
    print("\nFICHIERS GÉNÉRÉS:")
    print(f"  📄 drone_plan.json")
    print(f"  📄 drone_plan.txt")
    print(f"  🎬 3d_preview/ ({frames_count} frames)")
    print(f"  📸 3d_snapshot.png")
    print(f"  🎥 video/drone_prestige_video.mp4 ({size_mb:.2f} MB)")
    print()
    
    return True


if __name__ == "__main__":
    print("\n")
    print("=" * 80)
    print("TEST DRONELIKE VISION AI - PHASE 4")
    print("=" * 80)
    print("\nValidation complète pipeline PHASE 1-4:")
    print("  - PHASE 1: Génération plan de vol")
    print("  - PHASE 3: Preview 3D terrain")
    print("  - PHASE 4: Vidéo IA photoréaliste")
    print()
    
    try:
        success = test_pipeline_complet()
        if success:
            print("\n" + "=" * 80)
            print("✅ TOUS LES TESTS RÉUSSIS")
            print("=" * 80)
            print("\nPHASE 4 opérationnelle - Système complet PHASE 1-4 validé!")
            sys.exit(0)
        else:
            print("\n" + "=" * 80)
            print("❌ TESTS ÉCHOUÉS")
            print("=" * 80)
            sys.exit(1)
    except KeyboardInterrupt:
        print("\n\n[TEST] Interrompu par l'utilisateur")
        sys.exit(130)
    except Exception as e:
        print(f"\n[TEST] Erreur inattendue: {e}")
        import traceback
        traceback.print_exc()
        sys.exit(1)
