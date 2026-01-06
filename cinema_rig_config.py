"""
╔════════════════════════════════════════════════════════════════════════════╗
║                                                                            ║
║                    CINEMA RIG CONFIGURATION                                ║
║              Configuration centralisée Mode PRESTIGE+                      ║
║                                                                            ║
║  4 Presets de qualité :                                                   ║
║  - ECO        : Preview rapide (FHD, minimal effects)                     ║
║  - STANDARD   : Production standard (4K, gyro + color) [DÉFAUT]          ║
║  - CINEMA     : Tournage pro (4K, full effects sans motion blur/DOF)     ║
║  - ULTRA      : Qualité maximale (8K, tous effets activés)               ║
║                                                                            ║
║  PHASE P6 - Cinema Rig Professional                                       ║
║  Date: 2025-11-19                                                         ║
║                                                                            ║
╚════════════════════════════════════════════════════════════════════════════╝
"""

from typing import Dict, Any, List, Optional

# Import i18n
try:
    from i18n_manager import t
    I18N_AVAILABLE = True
except ImportError:
    I18N_AVAILABLE = False
    def t(key, **kwargs):
        return f"[{key}]"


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
        "description_key": "cinema_rig.preset_eco_description",
        "description_fallback": "Preview rapide - Qualité minimale pour tests",
        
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
        "enable_film_grain": False,
        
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
        "performance_warning_key": "cinema_rig.warning_eco",
        "performance_warning_fallback": "Mode ECO : Qualité réduite pour preview rapide"
    },
    
    # ========================================================================
    # STANDARD : Comportement actuel Mode PRESTIGE (ZÉRO BREAKING CHANGE)
    # ========================================================================
    "STANDARD": {
        "name": "STANDARD",
        "description_key": "cinema_rig.preset_standard_description",
        "description_fallback": "Production standard - Comportement actuel Mode PRESTIGE",
        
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
        "enable_film_grain": False,
        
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
        "performance_warning_key": None,
        "performance_warning_fallback": None
    },
    
    # ========================================================================
    # CINEMA : Production professionnelle
    # ========================================================================
    "CINEMA": {
        "name": "CINEMA",
        "description_key": "cinema_rig.preset_cinema_description",
        "description_fallback": "Tournage professionnel - Effets cinéma complets",
        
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
        "enable_film_grain": True,
        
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
        "subpixel_precision": True,
        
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
        
        # Film Grain
        "film_grain_preset": "35mm",
        "grain_intensity": 0.03,
        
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
        "performance_warning_key": "cinema_rig.warning_cinema",
        "performance_warning_fallback": "Mode CINEMA : Traitement ~4× plus lent, 16 GB RAM recommandés"
    },
    
    # ========================================================================
    # ULTRA : Qualité maximale cinéma / festival
    # ========================================================================
    "ULTRA": {
        "name": "ULTRA",
        "description_key": "cinema_rig.preset_ultra_description",
        "description_fallback": "Qualité maximale - Cinéma / Festival (8K, tous effets)",
        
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
        "enable_film_grain": True,
        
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
        
        # Film Grain
        "film_grain_preset": "65mm",
        "grain_intensity": 0.05,
        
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
        "performance_warning_key": "cinema_rig.warning_ultra",
        "performance_warning_fallback": "⚠️ Mode ULTRA : Traitement ~10× plus lent, 32 GB RAM + GPU requis !"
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


def list_presets() -> List[str]:
    """Liste les presets disponibles."""
    return list(CINEMA_RIG_PRESETS.keys())


def get_preset_description(name: str = "STANDARD") -> str:
    """
    Retourne la description d'un preset (i18n si disponible).
    
    Args:
        name: Nom du preset
    
    Returns:
        Description localisée ou fallback
    """
    preset = get_preset(name)
    
    if I18N_AVAILABLE and preset.get("description_key"):
        return t(preset["description_key"])
    else:
        return preset.get("description_fallback", "Pas de description")


def check_system_requirements(preset_name: str = "STANDARD") -> Dict[str, Any]:
    """
    Vérifie si le système remplit les exigences du preset.
    
    Args:
        preset_name: Nom du preset
    
    Returns:
        Dict {"ram_ok": bool, "gpu_ok": bool, "warnings": list}
    """
    try:
        import psutil
    except ImportError:
        return {
            "ram_ok": True,
            "gpu_ok": True,
            "warnings": ["⚠️ psutil non disponible - impossible de vérifier RAM"],
            "ram_available_gb": 0,
            "ram_required_gb": 0
        }
    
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
        if I18N_AVAILABLE:
            warnings.append(
                t("cinema_rig.warning_ram_insufficient",
                  available=f"{ram_available_gb:.1f}",
                  required=str(ram_required_gb))
            )
        else:
            warnings.append(
                f"⚠️ RAM insuffisante : {ram_available_gb:.1f} GB disponible, "
                f"{ram_required_gb} GB requis"
            )
    
    if not gpu_ok and gpu_required:
        if I18N_AVAILABLE:
            warnings.append(t("cinema_rig.warning_gpu_missing"))
        else:
            warnings.append("⚠️ GPU non détecté (requis pour ce preset)")
    
    # Warning spécifique au preset
    warning_key = preset.get("performance_warning_key")
    warning_fallback = preset.get("performance_warning_fallback")
    
    if warning_key and I18N_AVAILABLE:
        warnings.append(t(warning_key))
    elif warning_fallback:
        warnings.append(warning_fallback)
    
    return {
        "ram_ok": ram_ok,
        "gpu_ok": gpu_ok,
        "warnings": warnings,
        "ram_available_gb": ram_available_gb,
        "ram_required_gb": ram_required_gb
    }


def print_preset_info(preset_name: str = "STANDARD"):
    """
    Affiche les informations complètes d'un preset.
    
    Args:
        preset_name: Nom du preset à afficher
    """
    preset = get_preset(preset_name)
    
    # Description
    if I18N_AVAILABLE:
        desc = get_preset_description(preset_name)
        tag = t("cinema_rig.tag")
    else:
        desc = preset.get("description_fallback", "")
        tag = "CINEMA RIG"
    
    print("╔════════════════════════════════════════════════════════════════╗")
    print(f"║  [{tag}] PRESET : {preset['name']:<38} ║")
    print("╠════════════════════════════════════════════════════════════════╣")
    print(f"║  {desc[:60]:<60} ║")
    if len(desc) > 60:
        print(f"║  {desc[60:120]:<60} ║")
    print("╠════════════════════════════════════════════════════════════════╣")
    print(f"║  Résolution : {preset['resolution'][0]}×{preset['resolution'][1]:<38} ║")
    print(f"║  FPS        : {preset['fps']:<51} ║")
    print(f"║  RAM requise: {preset['ram_gb_required']} GB{' '*46} ║")
    print(f"║  GPU requis : {'Oui' if preset['gpu_required'] else 'Non':<51} ║")
    print(f"║  Temps      : ×{preset['time_multiplier']:.1f} (baseline){' '*38} ║")
    print("╠════════════════════════════════════════════════════════════════╣")
    
    if I18N_AVAILABLE:
        print(f"║  {t('cinema_rig.effects_activated'):<60} ║")
    else:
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
        ("Film Grain", preset["enable_film_grain"]),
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


def get_active_effects(preset_name: str = "STANDARD") -> List[str]:
    """
    Retourne la liste des effets activés pour un preset.
    
    Args:
        preset_name: Nom du preset
    
    Returns:
        Liste des noms d'effets activés
    """
    preset = get_preset(preset_name)
    
    effects_map = {
        "gyro_stabilization": "enable_gyro_stabilization",
        "cinema_rig": "enable_cinema_rig",
        "golden_hour": "enable_golden_hour",
        "lut_cinema": "enable_lut_cinema",
        "motion_blur": "enable_motion_blur",
        "depth_of_field": "enable_depth_of_field",
        "hdr_weather": "enable_hdr_weather",
        "film_grain": "enable_film_grain",
        "export_8k": "enable_8k_export"
    }
    
    active = []
    for effect_name, enable_key in effects_map.items():
        if preset.get(enable_key, False):
            active.append(effect_name)
    
    return active


# ============================================================================
# COMPATIBILITÉ LEGACY
# ============================================================================

def is_legacy_mode() -> bool:
    """
    Vérifie si le mode legacy (sans presets) doit être utilisé.
    Utile pour maintenir backward compatibility.
    
    Returns:
        True si mode legacy
    """
    import os
    return os.environ.get("CINEMA_RIG_LEGACY_MODE", "0") == "1"


# ============================================================================
# EXPORT
# ============================================================================

__all__ = [
    "CINEMA_RIG_PRESETS",
    "get_preset",
    "list_presets",
    "get_preset_description",
    "check_system_requirements",
    "print_preset_info",
    "get_active_effects",
    "is_legacy_mode"
]


if __name__ == "__main__":
    # Test affichage presets
    print("\n=== TEST CINEMA RIG CONFIG ===\n")
    
    for preset_name in list_presets():
        print_preset_info(preset_name)
        print("\n" + "="*66 + "\n")
