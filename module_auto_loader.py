"""
MODULE AUTO-LOADER - Chargement automatique de tous les modules
Force l'activation de tous les modules installés au démarrage
"""
import os
import sys

# Dictionnaire global des modules chargés
LOADED_MODULES = {}

def auto_load_all_modules():
    """Charge automatiquement tous les modules disponibles"""
    print("\n" + "="*70)
    print("[AUTO] AUTO-LOADER - Chargement automatique des modules")
    print("="*70 + "\n")
    
    loaded_count = 0
    failed_count = 0
    
    # === MODE PRESTIGE MODULES ===
    print("[PRESTIGE] MODE PRESTIGE")
    print("-" * 70)
    
    # Gyro Stabilization
    status = _try_load("gyro_stabilization", ["GyroStabilizer"])
    _log_module("Gyro Stabilization", status)
    if status: loaded_count += 1
    else: failed_count += 1
    
    # LUT Cinema
    status = _try_load("lut_cinema", ["LUTProcessor", "apply_lut_to_frame"])
    _log_module("LUT Cinema", status)
    if status: loaded_count += 1
    else: failed_count += 1
    
    # Depth of Field
    status = _try_load("depth_of_field", ["DepthOfFieldProcessor", "apply_dof_to_frame"])
    _log_module("Depth of Field", status)
    if status: loaded_count += 1
    else: failed_count += 1
    
    # Motion Blur
    status = _try_load("motion_blur", ["MotionBlurProcessor", "apply_motion_blur"])
    _log_module("Motion Blur", status)
    if status: loaded_count += 1
    else: failed_count += 1
    
    # Night Mode
    status = _try_load("night_mode", ["NightModeProcessor", "apply_night_mode"])
    _log_module("Night Mode", status)
    if status: loaded_count += 1
    else: failed_count += 1
    
    # HDR Weather
    status = _try_load("hdr_weather", ["HDRWeatherProcessor", "apply_hdr_weather"])
    _log_module("HDR Weather", status)
    if status: loaded_count += 1
    else: failed_count += 1
    
    # Golden Hour
    status = _try_load("golden_hour", ["GoldenHourProcessor", "apply_golden_hour"])
    _log_module("Golden Hour", status)
    if status: loaded_count += 1
    else: failed_count += 1
    
    # Cinema Rig
    status = _try_load("cinema_rig", ["CinemaRig"])
    _log_module("Cinema Rig", status)
    if status: loaded_count += 1
    else: failed_count += 1
    
    # Film Grain
    status = _try_load("film_grain", ["FilmGrainProcessor", "apply_film_grain"])
    _log_module("Film Grain", status)
    if status: loaded_count += 1
    else: failed_count += 1
    
    # Map Tiles Renderer
    status = _try_load("maptiles_renderer", ["MapTilesRenderer"])
    _log_module("Map Tiles Renderer", status)
    if status: loaded_count += 1
    else: failed_count += 1
    
    # Drone Virtual Engine
    status = _try_load("drone_virtual_engine", 
                       ["generer_mission_drone_virtuelle", "MissionDroneVirtuelle"])
    _log_module("Drone Virtual Engine", status)
    if status: loaded_count += 1
    else: failed_count += 1
    
    # World Engine 3D
    status = _try_load("drone_world_engine", ["generate_3d_preview"])
    _log_module("World Engine 3D", status)
    if status: loaded_count += 1
    else: failed_count += 1
    
    # Vision AI
    status = _try_load("drone_vision_ai", ["generer_video_drone_ai"])
    _log_module("Vision AI", status)
    if status: loaded_count += 1
    else: failed_count += 1
    
    # Interactive Pilot
    status = _try_load("drone_interactive_pilot", ["run_prestige_drone_interactif"])
    _log_module("Interactive Pilot", status)
    if status: loaded_count += 1
    else: failed_count += 1
    
    # Cinematic Engine
    status = _try_load("cinematic_engine", 
                       ["CinematicEngine", "create_cinematic_from_session"])
    _log_module("Cinematic Engine", status)
    if status: loaded_count += 1
    else: failed_count += 1
    
    # Video Export 4K
    status = _try_load("video_export_4k", 
                       ["export_video_4k", "export_prestige_4k", "verify_ffmpeg"])
    _log_module("Video Export 4K", status)
    if status: loaded_count += 1
    else: failed_count += 1
    
    print()
    
    # === MODE SUPÉRIEUR MODULES ===
    print("[SUPERIEUR] MODE SUPÉRIEUR")
    print("-" * 70)
    
    # Music AI
    status = _try_load("music_ai", 
                       ["suggest_music_for_video", "apply_music_to_video"])
    _log_module("Music AI", status)
    if status: loaded_count += 1
    else: failed_count += 1
    
    # Text AI
    status = _try_load("text_ai", 
                       ["generate_hooks", "generate_hashtags", "generate_slogan"])
    _log_module("Text AI", status)
    if status: loaded_count += 1
    else: failed_count += 1
    
    # Text AI Integrator
    status = _try_load("text_ai_integrator", 
                       ["inject_text_to_story", "inject_text_to_prestige"])
    _log_module("Text AI Integrator", status)
    if status: loaded_count += 1
    else: failed_count += 1
    
    print()
    
    # === MODULES COMMUNS ===
    print("[MODULES] MODULES COMMUNS")
    print("-" * 70)
    
    # Client Profiles
    status = _try_load("client_profiles", 
                       ["ClientProfileManager", "load_profile", "create_profile"])
    _log_module("Client Profiles", status)
    if status: loaded_count += 1
    else: failed_count += 1
    
    # Performance Optimizer
    status = _try_load("core.performance_optimizer", 
                       ["fast_rotation_detector", "get_cache_stats"])
    _log_module("Performance Optimizer", status)
    if status: loaded_count += 1
    else: failed_count += 1
    
    print()
    print("="*70)
    print(f"[OK] Modules chargés: {loaded_count}")
    print(f"[WARN]  Modules manquants: {failed_count}")
    print("="*70 + "\n")
    
    return LOADED_MODULES


def _try_load(module_name: str, required_items: list = None) -> bool:
    """Tente de charger un module avec ses éléments requis"""
    try:
        # Import du module
        module = __import__(module_name, fromlist=required_items or [])
        
        # Vérifier éléments requis
        if required_items:
            for item in required_items:
                if not hasattr(module, item):
                    LOADED_MODULES[module_name] = {
                        'status': 'partial',
                        'module': module,
                        'missing': item
                    }
                    return False
        
        # Module OK
        LOADED_MODULES[module_name] = {
            'status': 'active',
            'module': module,
            'items': required_items
        }
        return True
        
    except ImportError as e:
        LOADED_MODULES[module_name] = {
            'status': 'missing',
            'error': str(e)
        }
        return False
    except Exception as e:
        LOADED_MODULES[module_name] = {
            'status': 'error',
            'error': str(e)
        }
        return False


def _log_module(name: str, status: bool):
    """Affiche le statut d'un module"""
    if status:
        print(f"  [OK] {name}")
    else:
        print(f"  [WARN]  {name} (fallback utilisé)")


def get_module(module_name: str):
    """Récupère un module chargé"""
    if module_name in LOADED_MODULES:
        info = LOADED_MODULES[module_name]
        if info['status'] == 'active':
            return info['module']
    return None


def is_module_available(module_name: str) -> bool:
    """Vérifie si un module est disponible"""
    if module_name in LOADED_MODULES:
        return LOADED_MODULES[module_name]['status'] == 'active'
    return False


def get_modules_summary() -> dict:
    """Retourne un résumé des modules chargés"""
    summary = {
        'total': len(LOADED_MODULES),
        'active': sum(1 for m in LOADED_MODULES.values() if m['status'] == 'active'),
        'missing': sum(1 for m in LOADED_MODULES.values() if m['status'] == 'missing'),
        'error': sum(1 for m in LOADED_MODULES.values() if m['status'] == 'error'),
        'partial': sum(1 for m in LOADED_MODULES.values() if m['status'] == 'partial'),
    }
    summary['inactive'] = summary['missing'] + summary['error'] + summary['partial']
    return summary


if __name__ == "__main__":
    # Test standalone
    modules = auto_load_all_modules()
    summary = get_modules_summary()
    print(f"\n[RESUME] Résumé: {summary['active']}/{summary['total']} modules actifs")
