# 🏗️ PHASE P6 – PROPOSITION ARCHITECTURE CINEMA RIG

**Date**: 2025-11-18  
**Version**: 1.0  
**Statut**: 📋 PROPOSITION – EN ATTENTE VALIDATION

---

## 🎯 OBJECTIF

Transformer le **Mode PRESTIGE** en **Cinema Rig professionnel** avec :
- ✅ **4 presets de qualité** : ECO / STANDARD / CINEMA / ULTRA
- ✅ **Configuration centralisée** : `cinema_rig_config.py`
- ✅ **Zéro breaking change** : Preset STANDARD = comportement actuel exact
- ✅ **Performance optimisée** : Warnings RAM/GPU, temps estimé
- ✅ **Granularité des effets** : Activation sélective selon preset

---

## 📊 TABLEAU COMPARATIF DES PRESETS

| Caractéristique | ECO | STANDARD | CINEMA | ULTRA |
|-----------------|-----|----------|--------|-------|
| **Résolution** | 1920×1080 (FHD) | 3840×2160 (4K) | 3840×2160 (4K) | 7680×4320 (8K) |
| **FPS** | 30 | 24 (cinema) | 24 (cinema) | 24 (cinema) |
| **Gyro stabilization** | ✅ Smoothness 15 | ✅ Smoothness 30 | ✅ Smoothness 50 | ✅ Smoothness 80 |
| **Cinema Rig micro-shakes** | ❌ | ❌ | ✅ Cinematic | ✅ Cinematic |
| **Golden Hour** | ❌ | ❌ | ✅ Dramatic | ✅ Dramatic |
| **LUT Cinema** | ❌ | ❌ | ✅ Teal&Orange | ✅ Teal&Orange |
| **Motion Blur** | ❌ | ❌ | ❌ | ✅ 40 samples |
| **Depth of Field** | ❌ | ❌ | ❌ | ✅ f/1.4 |
| **HDR Weather** | ❌ | ❌ | ✅ Blue haze | ✅ Blue haze |
| **Color Grading** | Natural | Cinema | Cinema+ | DJI+ |
| **Export 4K bitrate** | 25 Mbps | 55 Mbps | 80 Mbps | 120 Mbps |
| **FFmpeg preset** | veryfast | slow | slower | veryslow |
| **Export 8K** | ❌ | ❌ | ❌ | ✅ RealESRGAN |
| **RAM requise** | 4 GB | 8 GB | 16 GB | 32 GB |
| **GPU requis** | ❌ | ❌ | ❌ | ✅ Recommandé |
| **Temps traitement** | ×1.0 | ×2.0 | ×4.0 | ×10.0 |
| **Cas d'usage** | Preview rapide | Production standard | Tournage pro | Cinéma / Festival |

---

## 📦 ARCHITECTURE : FICHIER DE CONFIGURATION CENTRALISÉ

### **Nouveau fichier : `cinema_rig_config.py`**

```python
"""
╔════════════════════════════════════════════════════════════════════════════╗
║                                                                            ║
║                    CINEMA RIG CONFIGURATION                                ║
║              Configuration centralisée Mode PRESTIGE                       ║
║                                                                            ║
║  4 Presets de qualité :                                                   ║
║  - ECO        : Preview rapide (FHD, minimal effects)                     ║
║  - STANDARD   : Production standard (4K, gyro + color) [DÉFAUT]          ║
║  - CINEMA     : Tournage pro (4K, full effects sans motion blur/DOF)     ║
║  - ULTRA      : Qualité maximale (8K, tous effets activés)               ║
║                                                                            ║
╚════════════════════════════════════════════════════════════════════════════╝
"""

from typing import Dict, Any

# ============================================================================
# PRESETS CINEMA RIG
# ============================================================================

CINEMA_RIG_PRESETS: Dict[str, Dict[str, Any]] = {
    
    # ========================================================================
    # ECO : Preview rapide, qualité minimale
    # ========================================================================
    "ECO": {
        # Métadonnées
        "name": "ECO",
        "description": "Preview rapide - Qualité minimale pour tests",
        
        # Résolution / FPS
        "resolution": (1920, 1080),  # Full HD
        "fps": 30,
        
        # Modules activés
        "enable_gyro_stabilization": True,
        "enable_cinema_rig": False,
        "enable_golden_hour": False,
        "enable_lut_cinema": False,
        "enable_motion_blur": False,
        "enable_depth_of_field": False,
        "enable_hdr_weather": False,
        
        # Stabilisation gyro
        "gyro_smoothness": 15.0,
        "gyro_window": 3,
        "gyro_strength": 0.5,
        
        # Color grading (minimal)
        "color_preset": "natural",
        "contrast": 1.0,
        "saturation": 1.0,
        "temperature": 1.0,
        "brightness": 1.0,
        "sharpen": False,
        
        # Export 4K
        "bitrate_4k_mbps": 25,
        "ffmpeg_preset_4k": "veryfast",
        
        # Export 8K
        "enable_8k_export": False,
        
        # Performance
        "ram_gb_required": 4,
        "time_multiplier": 1.0,
        "gpu_required": False,
        "performance_warning": "Mode ECO : Qualité réduite pour preview rapide"
    },
    
    # ========================================================================
    # STANDARD : Comportement actuel Mode PRESTIGE (ZÉRO BREAKING CHANGE)
    # ========================================================================
    "STANDARD": {
        "name": "STANDARD",
        "description": "Production standard - Comportement actuel Mode PRESTIGE",
        
        # Résolution / FPS
        "resolution": (3840, 2160),  # 4K UHD
        "fps": 24,  # Cinema
        
        # Modules activés (comportement actuel)
        "enable_gyro_stabilization": True,
        "enable_cinema_rig": False,
        "enable_golden_hour": False,
        "enable_lut_cinema": False,
        "enable_motion_blur": False,
        "enable_depth_of_field": False,
        "enable_hdr_weather": False,
        
        # Stabilisation gyro (valeurs actuelles)
        "gyro_smoothness": 30.0,
        "gyro_window": 5,
        "gyro_strength": 0.7,
        
        # Color grading (preset cinema actuel)
        "color_preset": "cinema",
        "contrast": 1.2,
        "saturation": 1.1,
        "temperature": 1.05,
        "brightness": 0.95,
        "sharpen": True,
        
        # Export 4K (valeurs actuelles)
        "bitrate_4k_mbps": 55,
        "ffmpeg_preset_4k": "slow",
        
        # Export 8K
        "enable_8k_export": False,
        
        # Performance
        "ram_gb_required": 8,
        "time_multiplier": 2.0,
        "gpu_required": False,
        "performance_warning": None
    },
    
    # ========================================================================
    # CINEMA : Production professionnelle
    # ========================================================================
    "CINEMA": {
        "name": "CINEMA",
        "description": "Tournage professionnel - Effets cinéma complets",
        
        # Résolution / FPS
        "resolution": (3840, 2160),  # 4K UHD
        "fps": 24,  # Cinema
        
        # Modules activés
        "enable_gyro_stabilization": True,
        "enable_cinema_rig": True,
        "enable_golden_hour": True,
        "enable_lut_cinema": True,
        "enable_motion_blur": False,  # Trop lourd pour CINEMA
        "enable_depth_of_field": False,  # Réservé ULTRA
        "enable_hdr_weather": True,
        
        # Stabilisation gyro (augmentée)
        "gyro_smoothness": 50.0,
        "gyro_window": 7,
        "gyro_strength": 0.8,
        
        # Cinema Rig micro-shakes
        "cinema_rig_preset": "cinematic",
        "shake_intensity": 0.020,  # 2% amplitude
        "breathing_amount": 0.008,
        "roll_intensity": 0.003,
        "perlin_octaves": 4,
        "temporal_smoothing": 7,
        
        # Golden Hour
        "golden_hour_preset": "dramatic",
        "golden_hour_intensity": 0.9,
        "warmth": 1.5,
        "bloom_amount": 0.5,
        "contrast_boost": 1.25,
        "enable_vignette": True,
        
        # LUT Cinema
        "lut_name": "TealOrange",
        
        # HDR Weather
        "weather_preset": "blue",
        "fog_density": 0.15,
        "haze_amount": 0.25,
        "volumetric_strength": 0.2,
        
        # Color grading (renforcé)
        "color_preset": "cinema",
        "contrast": 1.3,
        "saturation": 1.2,
        "temperature": 1.08,
        "brightness": 0.93,
        "sharpen": True,
        
        # Export 4K (qualité élevée)
        "bitrate_4k_mbps": 80,
        "ffmpeg_preset_4k": "slower",
        
        # Export 8K
        "enable_8k_export": False,
        
        # Performance
        "ram_gb_required": 16,
        "time_multiplier": 4.0,
        "gpu_required": False,
        "performance_warning": "Mode CINEMA : Traitement ~4× plus lent, 16 GB RAM recommandés"
    },
    
    # ========================================================================
    # ULTRA : Qualité maximale cinéma / festival
    # ========================================================================
    "ULTRA": {
        "name": "ULTRA",
        "description": "Qualité maximale - Cinéma / Festival (8K, tous effets)",
        
        # Résolution / FPS
        "resolution": (7680, 4320),  # 8K UHD
        "fps": 24,  # Cinema
        
        # Modules activés (TOUS)
        "enable_gyro_stabilization": True,
        "enable_cinema_rig": True,
        "enable_golden_hour": True,
        "enable_lut_cinema": True,
        "enable_motion_blur": True,
        "enable_depth_of_field": True,
        "enable_hdr_weather": True,
        
        # Stabilisation gyro (maximale)
        "gyro_smoothness": 80.0,
        "gyro_window": 9,
        "gyro_strength": 0.9,
        
        # Cinema Rig micro-shakes
        "cinema_rig_preset": "cinematic",
        "shake_intensity": 0.025,  # 2.5%
        "breathing_amount": 0.010,
        "roll_intensity": 0.004,
        "perlin_octaves": 4,
        "temporal_smoothing": 9,
        "subpixel_precision": True,
        
        # Golden Hour
        "golden_hour_preset": "dramatic",
        "golden_hour_intensity": 1.0,
        "warmth": 1.6,
        "bloom_amount": 0.6,
        "contrast_boost": 1.3,
        "enable_vignette": True,
        
        # LUT Cinema
        "lut_name": "TealOrange",
        
        # Motion Blur
        "motion_blur_shutter_angle": 180,
        "motion_blur_samples": 40,  # Qualité maximale
        "motion_blur_intensity": 1.0,
        
        # Depth of Field
        "dof_aperture": 1.4,  # f/1.4 (très ouvert)
        "dof_focal_length": 50.0,
        "dof_focus_distance": 5.0,
        "dof_bokeh_quality": "cinematic",
        
        # HDR Weather
        "weather_preset": "blue",
        "fog_density": 0.18,
        "haze_amount": 0.28,
        "volumetric_strength": 0.25,
        
        # Color grading (maximal)
        "color_preset": "dji",
        "contrast": 1.4,
        "saturation": 1.3,
        "temperature": 1.10,
        "brightness": 0.90,
        "sharpen": True,
        "edge_enhance": True,
        
        # Export 4K (qualité max avant upscale)
        "bitrate_4k_mbps": 120,
        "ffmpeg_preset_4k": "veryslow",
        
        # Export 8K
        "enable_8k_export": True,
        "upscale_method": "realesrgan",  # IA (fallback: lanczos)
        "crf_8k": 16,  # Qualité très élevée
        "ffmpeg_preset_8k": "veryslow",
        "sharpen_8k_strength": 0.4,
        
        # Performance
        "ram_gb_required": 32,
        "time_multiplier": 10.0,
        "gpu_required": True,
        "performance_warning": "⚠️ Mode ULTRA : Traitement ~10× plus lent, 32 GB RAM + GPU requis !"
    }
}


# ============================================================================
# FONCTIONS HELPER
# ============================================================================

def get_preset(name: str = "STANDARD") -> Dict[str, Any]:
    """
    Retourne la configuration d'un preset.
    
    Args:
        name: Nom du preset (ECO, STANDARD, CINEMA, ULTRA)
              Défaut: "STANDARD" (comportement actuel)
    
    Returns:
        Dictionnaire de configuration
    """
    preset_name = name.upper()
    
    if preset_name not in CINEMA_RIG_PRESETS:
        print(f"[CINEMA RIG] ⚠ Preset '{name}' inconnu, utilisation de STANDARD")
        preset_name = "STANDARD"
    
    return CINEMA_RIG_PRESETS[preset_name].copy()


def list_presets() -> list:
    """Liste les presets disponibles."""
    return list(CINEMA_RIG_PRESETS.keys())


def get_preset_description(name: str = "STANDARD") -> str:
    """Retourne la description d'un preset."""
    preset = get_preset(name)
    return preset.get("description", "Pas de description")


def check_system_requirements(preset_name: str = "STANDARD") -> dict:
    """
    Vérifie si le système remplit les exigences du preset.
    
    Args:
        preset_name: Nom du preset
    
    Returns:
        Dict {"ram_ok": bool, "gpu_ok": bool, "warnings": list}
    """
    import psutil
    
    preset = get_preset(preset_name)
    
    # Vérifier RAM
    ram_available_gb = psutil.virtual_memory().available / (1024**3)
    ram_required_gb = preset["ram_gb_required"]
    ram_ok = ram_available_gb >= ram_required_gb
    
    # Vérifier GPU (basique : juste détection présence)
    gpu_required = preset["gpu_required"]
    gpu_ok = True  # Par défaut OK si pas requis
    
    if gpu_required:
        try:
            import torch
            gpu_ok = torch.cuda.is_available()
        except ImportError:
            gpu_ok = False
    
    # Warnings
    warnings = []
    if not ram_ok:
        warnings.append(
            f"⚠️ RAM insuffisante : {ram_available_gb:.1f} GB disponible, "
            f"{ram_required_gb} GB requis"
        )
    if not gpu_ok and gpu_required:
        warnings.append("⚠️ GPU non détecté (requis pour ce preset)")
    
    if preset.get("performance_warning"):
        warnings.append(preset["performance_warning"])
    
    return {
        "ram_ok": ram_ok,
        "gpu_ok": gpu_ok,
        "warnings": warnings,
        "ram_available_gb": ram_available_gb,
        "ram_required_gb": ram_required_gb
    }


def print_preset_info(preset_name: str = "STANDARD"):
    """Affiche les informations complètes d'un preset."""
    preset = get_preset(preset_name)
    
    print("╔════════════════════════════════════════════════════════════════╗")
    print(f"║  PRESET : {preset['name']:<50} ║")
    print("╠════════════════════════════════════════════════════════════════╣")
    print(f"║  {preset['description']:<60} ║")
    print("╠════════════════════════════════════════════════════════════════╣")
    print(f"║  Résolution : {preset['resolution'][0]}×{preset['resolution'][1]:<38} ║")
    print(f"║  FPS        : {preset['fps']:<51} ║")
    print(f"║  RAM requise: {preset['ram_gb_required']} GB{' '*46} ║")
    print(f"║  GPU requis : {'Oui' if preset['gpu_required'] else 'Non':<51} ║")
    print(f"║  Temps      : ×{preset['time_multiplier']:.1f} (baseline){' '*38} ║")
    print("╠════════════════════════════════════════════════════════════════╣")
    print("║  EFFETS ACTIVÉS                                                ║")
    print("╠════════════════════════════════════════════════════════════════╣")
    
    effects = [
        ("Gyro Stabilization", preset["enable_gyro_stabilization"]),
        ("Cinema Rig", preset["enable_cinema_rig"]),
        ("Golden Hour", preset["enable_golden_hour"]),
        ("LUT Cinema", preset["enable_lut_cinema"]),
        ("Motion Blur", preset["enable_motion_blur"]),
        ("Depth of Field", preset["enable_depth_of_field"]),
        ("HDR Weather", preset["enable_hdr_weather"]),
        ("Export 8K", preset["enable_8k_export"])
    ]
    
    for effect_name, enabled in effects:
        status = "✅" if enabled else "❌"
        print(f"║  {status} {effect_name:<56} ║")
    
    print("╚════════════════════════════════════════════════════════════════╝")
    
    # Vérification système
    sys_check = check_system_requirements(preset_name)
    if sys_check["warnings"]:
        print()
        for warning in sys_check["warnings"]:
            print(warning)
```

---

## 🔧 MODIFICATIONS DES MODULES EXISTANTS

### **1. `video_export_4k.py`** (ligne ~150)

**AVANT** :
```python
# Codé en dur
VIDEO_4K_BITRATE = 55  # Mbps
VIDEO_4K_PRESET = 'slow'
```

**APRÈS** :
```python
# Import config
from cinema_rig_config import get_preset

def export_prestige_4k(frames_dir, output_file, preset_name="STANDARD"):
    """
    Export vidéo 4K avec preset Cinema Rig.
    
    Args:
        frames_dir: Dossier frames PNG
        output_file: Chemin vidéo MP4
        preset_name: Preset (ECO/STANDARD/CINEMA/ULTRA)
    """
    preset = get_preset(preset_name)
    
    # Extraire paramètres depuis preset
    resolution = preset["resolution"]
    fps = preset["fps"]
    bitrate = preset["bitrate_4k_mbps"]
    ffmpeg_preset = preset["ffmpeg_preset_4k"]
    
    # Appliquer effets selon preset
    frames = load_frames(frames_dir)
    
    if preset["enable_gyro_stabilization"]:
        frames = apply_gyro_stabilization(
            frames,
            smoothness=preset["gyro_smoothness"],
            window=preset["gyro_window"],
            strength=preset["gyro_strength"]
        )
    
    if preset["enable_cinema_rig"]:
        frames = apply_cinema_rig_to_frames(
            frames,
            quality=preset["cinema_rig_preset"],
            shake_intensity=preset["shake_intensity"]
        )
    
    # ... (autres effets)
    
    # Export FFmpeg
    export_video_ffmpeg(
        frames, output_file,
        resolution=resolution,
        fps=fps,
        bitrate_mbps=bitrate,
        preset=ffmpeg_preset
    )
```

---

### **2. `prestige_auto_enable.py`** (ligne ~200)

**APRÈS** :
```python
def activate_prestige_mode(preset_name: str = "STANDARD"):
    """
    Active Mode Prestige avec preset spécifié.
    
    Args:
        preset_name: ECO / STANDARD / CINEMA / ULTRA
    """
    from cinema_rig_config import get_preset, check_system_requirements
    
    preset = get_preset(preset_name)
    
    print(f"╔════════════════════════════════════════════════════════════╗")
    print(f"║   ACTIVATION MODE PRESTIGE - PRESET {preset_name:<20} ║")
    print(f"╚════════════════════════════════════════════════════════════╝")
    
    # Vérification système
    sys_check = check_system_requirements(preset_name)
    
    if sys_check["warnings"]:
        print()
        for warning in sys_check["warnings"]:
            print(warning)
        
        # Demander confirmation si warnings
        if not sys_check["ram_ok"] or not sys_check["gpu_ok"]:
            confirm = input("\nContinuer malgré les warnings ? (o/N) : ")
            if confirm.lower() != 'o':
                print("[PRESTIGE] Activation annulée")
                return False
    
    # Activer modules selon preset
    if preset["enable_gyro_stabilization"]:
        os.environ["STABILIZE_GYRO_PRO"] = "1"
        print("[PRESTIGE] ✅ Gyro Stabilization activée")
    
    if preset["enable_cinema_rig"]:
        os.environ["CINEMA_RIG_ENABLED"] = "1"
        print("[PRESTIGE] ✅ Cinema Rig activé")
    
    if preset["enable_golden_hour"]:
        os.environ["HDR_GOLDEN_HOUR"] = "1"
        print("[PRESTIGE] ✅ Golden Hour activé")
    
    # ... (autres modules)
    
    print(f"\n[PRESTIGE] Mode {preset_name} activé avec succès !")
    print(f"  RAM requise : {preset['ram_gb_required']} GB")
    print(f"  Temps estimé : ×{preset['time_multiplier']:.1f}")
    
    return True
```

---

### **3. `script.py`** (ligne ~442, menu Mode Prestige)

**APRÈS** :
```python
def menu_cinema_rig_preset():
    """Menu sélection preset Cinema Rig"""
    from cinema_rig_config import list_presets, get_preset_description, print_preset_info
    
    print("╔════════════════════════════════════════════════════════════╗")
    print("║           SÉLECTION PRESET CINEMA RIG                     ║")
    print("╚════════════════════════════════════════════════════════════╝")
    print()
    
    presets = list_presets()
    
    for i, preset_name in enumerate(presets, 1):
        desc = get_preset_description(preset_name)
        print(f"{i}. {preset_name:<12} - {desc}")
    
    print()
    choice = input("Choisir un preset (1-4) [défaut: 2=STANDARD] : ").strip()
    
    if not choice:
        choice = "2"
    
    try:
        idx = int(choice) - 1
        preset_name = presets[idx]
    except:
        print("Choix invalide, utilisation de STANDARD")
        preset_name = "STANDARD"
    
    print()
    print_preset_info(preset_name)
    print()
    
    confirm = input(f"Activer preset {preset_name} ? (O/n) : ").strip()
    if confirm.lower() == 'n':
        print("Activation annulée")
        return None
    
    return preset_name


# Dans animation_prestige_premium():
def animation_prestige_premium():
    """Animation Mode PRESTIGE avec sélection preset"""
    print("╔════════════════════════════════════════════════════════════╗")
    print("║           MODE PRESTIGE PREMIUM ACTIVÉ                    ║")
    print("╚════════════════════════════════════════════════════════════╝")
    
    # Menu sélection preset
    preset_name = menu_cinema_rig_preset()
    
    if preset_name:
        activate_prestige_mode(preset_name)
    else:
        print("[PRESTIGE] Mode non activé")
```

---

## 🧪 TESTS DE VALIDATION

### **Test 1 : Régression STANDARD = Legacy**

```python
# test_phase_p6_standard_regression.py
"""
Test de régression : STANDARD doit produire output identique au legacy
"""

import numpy as np
from video_export_4k import export_prestige_4k

def test_standard_preset_matches_legacy():
    """Vérifie que STANDARD = comportement actuel (zéro breaking change)"""
    
    # Générer vidéo avec legacy pipeline (sans preset)
    export_prestige_4k_legacy("test_frames/", "output_legacy.mp4")
    frames_legacy = load_video_frames("output_legacy.mp4")
    
    # Générer vidéo avec preset STANDARD
    export_prestige_4k("test_frames/", "output_standard.mp4", preset_name="STANDARD")
    frames_standard = load_video_frames("output_standard.mp4")
    
    # Comparaison pixel par pixel
    assert len(frames_legacy) == len(frames_standard), "Nombre de frames différent"
    
    for i, (f1, f2) in enumerate(zip(frames_legacy, frames_standard)):
        diff = np.abs(f1.astype(float) - f2.astype(float)).mean()
        assert diff < 0.5, f"Frame {i} differs by {diff} (threshold: 0.5)"
    
    print("✅ Test régression STANDARD = Legacy : PASSED")
```

---

### **Test 2 : Activation modules par preset**

```python
# test_phase_p6_presets_activation.py
"""
Test : Vérifier activation correcte des modules selon preset
"""

from prestige_auto_enable import activate_prestige_mode
import os

def test_eco_activates_minimal_modules():
    """ECO : Seulement Gyro"""
    activate_prestige_mode("ECO")
    
    assert os.environ.get("STABILIZE_GYRO_PRO") == "1"
    assert os.environ.get("CINEMA_RIG_ENABLED") != "1"
    assert os.environ.get("HDR_GOLDEN_HOUR") != "1"
    print("✅ ECO : Modules corrects")


def test_cinema_activates_pro_modules():
    """CINEMA : Gyro + Cinema Rig + Golden Hour + LUT + Weather"""
    activate_prestige_mode("CINEMA")
    
    assert os.environ.get("STABILIZE_GYRO_PRO") == "1"
    assert os.environ.get("CINEMA_RIG_ENABLED") == "1"
    assert os.environ.get("HDR_GOLDEN_HOUR") == "1"
    assert os.environ.get("FILM_LUT_CINEMA") == "1"
    assert os.environ.get("HDR_WEATHER_ENGINE") == "1"
    
    # Motion Blur et DOF réservés à ULTRA
    assert os.environ.get("MOTION_BLUR_PRO") != "1"
    assert os.environ.get("DEPTH_OF_FIELD") != "1"
    print("✅ CINEMA : Modules corrects")


def test_ultra_activates_all_modules():
    """ULTRA : Tous les modules"""
    activate_prestige_mode("ULTRA")
    
    assert os.environ.get("STABILIZE_GYRO_PRO") == "1"
    assert os.environ.get("CINEMA_RIG_ENABLED") == "1"
    assert os.environ.get("MOTION_BLUR_PRO") == "1"
    assert os.environ.get("DEPTH_OF_FIELD") == "1"
    assert os.environ.get("UPSCALE_8K") == "1"
    print("✅ ULTRA : Modules corrects")
```

---

### **Test 3 : Warnings performance**

```python
# test_phase_p6_performance.py
"""
Test : Vérifier warnings RAM/GPU
"""

import psutil
from cinema_rig_config import check_system_requirements

def test_ultra_warns_on_low_ram():
    """ULTRA doit avertir si RAM < 32 GB"""
    ram_available = psutil.virtual_memory().available / (1024**3)
    
    sys_check = check_system_requirements("ULTRA")
    
    if ram_available < 32:
        assert len(sys_check["warnings"]) > 0
        assert not sys_check["ram_ok"]
        print(f"✅ Warning RAM correct : {ram_available:.1f} GB < 32 GB")
    else:
        print(f"⚠️ Test skip : RAM suffisante ({ram_available:.1f} GB)")


def test_ultra_warns_on_no_gpu():
    """ULTRA doit avertir si GPU absent"""
    sys_check = check_system_requirements("ULTRA")
    
    try:
        import torch
        gpu_available = torch.cuda.is_available()
    except ImportError:
        gpu_available = False
    
    if not gpu_available:
        assert not sys_check["gpu_ok"]
        assert any("GPU" in w for w in sys_check["warnings"])
        print("✅ Warning GPU correct")
    else:
        print("⚠️ Test skip : GPU détecté")
```

---

## 📅 PLAN D'IMPLÉMENTATION

### **Phase P6.1 : Configuration centralisée** (~2h)
- ✅ Créer `cinema_rig_config.py` (250 lignes)
- ✅ Définir 4 presets complets
- ✅ Fonctions helper (`get_preset`, `check_system_requirements`)
- ✅ Documentation inline

### **Phase P6.2 : Intégration modules** (~4h)
- ✅ Modifier `video_export_4k.py` (argument `preset_name`)
- ✅ Modifier `export_8k_ai.py` (CRF, upscale method depuis preset)
- ✅ Ajouter helpers dans `cinema_rig.py`, `golden_hour.py`, `motion_blur.py`
- ✅ Modifier `prestige_auto_enable.py` (activation sélective modules)

### **Phase P6.3 : Interface utilisateur** (~2h)
- ✅ Menu dans `script.py` (fonction `menu_cinema_rig_preset()`)
- ✅ Affichage infos preset (`print_preset_info()`)
- ✅ Confirmation si warnings RAM/GPU

### **Phase P6.4 : Tests** (~3h)
- ✅ `test_phase_p6_standard_regression.py` (zéro breaking change)
- ✅ `test_phase_p6_presets_activation.py` (modules corrects)
- ✅ `test_phase_p6_performance.py` (warnings)

### **Phase P6.5 : i18n** (~1h)
- ✅ Ajouter section `cinema_rig` dans `languages/*.json`
- ✅ ~30 clés × 4 langues = 120 traductions

### **Phase P6.6 : Documentation** (~2h)
- ✅ `PHASE_P6_RAPPORT_COMPLET.md`
- ✅ `PHASE_P6_RESUME.md`
- ✅ `PHASE_P6_SUMMARY.txt`

---

## ✅ GARANTIES ZÉRO BREAKING CHANGE

1. **Preset par défaut = STANDARD** : Comportement actuel exact
2. **Backward compatibility** : Anciens scripts fonctionnent sans modification
3. **Tests de régression** : Validation frame par frame STANDARD = Legacy
4. **Activation opt-in** : Nouveaux presets (CINEMA/ULTRA) nécessitent choix explicite
5. **Pas de modification legacy** : Fonction `export_prestige_4k_legacy()` conservée

---

## 🎬 PRÊT POUR VALIDATION ET IMPLÉMENTATION

**Proposé par** : Assistant AI  
**Date** : 2025-11-18  
**Statut** : 📋 EN ATTENTE VALIDATION UTILISATEUR

