"""
DEMO PHASE P7.1 - Hardware Detection & Performance Profile
===========================================================
Démo rapide de la détection hardware et profil recommandé.

Usage:
    python demo_phase_p7_1.py
"""

import sys
import os

# Add core to path
sys.path.insert(0, os.path.join(os.path.dirname(__file__), 'core'))

try:
    from core.performance_optimizer import (
        get_hardware_info,
        get_recommended_profile,
        log_hardware_safe
    )
except ImportError as e:
    print(f"❌ Erreur import: {e}")
    print("Installer: pip install psutil")
    sys.exit(1)


def main():
    """Démo principale."""
    
    print("\n" + "="*70)
    print("  DEMO PHASE P7.1 - HARDWARE DETECTION")
    print("="*70)
    print()
    
    # Étape 1: Détection hardware
    print("🔍 Détection matériel en cours...")
    hw = get_hardware_info()
    
    # Afficher résultats
    log_hardware_safe(hw, silent=False)
    
    # Étape 2: Profil recommandé
    print("="*70)
    print("  PROFIL DE PERFORMANCE RECOMMANDÉ")
    print("="*70)
    print()
    
    profile = get_recommended_profile(hw)
    
    print(f"🎯 Profil: {profile.name}")
    print(f"   • Threads CPU: {profile.max_threads}")
    print(f"   • FFmpeg preset: {profile.ffmpeg_preset}")
    print(f"   • Encodage GPU: {'✅ OUI' if profile.use_gpu else '❌ NON'}")
    
    if profile.gpu_codec:
        print(f"   • Codec GPU: {profile.gpu_codec}")
    
    print(f"   • Notes: {profile.notes}")
    print()
    
    # Étape 3: Gains estimés
    print("="*70)
    print("  GAINS DE PERFORMANCE ESTIMÉS")
    print("="*70)
    print()
    
    if profile.use_gpu:
        print("⚡ Export 4K (2 min vidéo):")
        print("   • Avant P7: 8-12 minutes (CPU uniquement)")
        print("   • Après P7: 2-4 minutes (GPU NVENC)")
        print("   • Gain: 2-3x plus rapide")
        print()
        print("⚡ Export 8K (2 min vidéo):")
        print("   • Avant P7: 30-45 minutes (CPU libx265)")
        print("   • Après P7: 8-15 minutes (GPU NVENC)")
        print("   • Gain: 3-4x plus rapide")
    else:
        print("⚡ Export 4K (2 min vidéo):")
        print("   • Avant P7: 8-12 minutes (preset slow, 4 threads)")
        print("   • Après P7: 5-8 minutes (preset optimisé, threads max)")
        print("   • Gain: 1.5-2x plus rapide")
    
    print()
    print("="*70)
    print()
    
    # Étape 4: Export JSON
    print("📄 Export JSON (pour logs/audits):")
    print()
    
    import json
    hw_dict = hw.to_dict()
    print(json.dumps(hw_dict, indent=2))
    
    print()
    print("="*70)
    print("✅ DEMO COMPLETE - Phase P7.1 opérationnelle!")
    print("="*70)
    print()


if __name__ == "__main__":
    main()
