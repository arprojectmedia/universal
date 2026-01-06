"""
SYSTEM CHECK MODULE - Vérification complète de tous les modules
Vérifie l'état de chaque fonctionnalité avant le lancement
"""
import os
import sys
from typing import Dict, List, Tuple

class SystemChecker:
    """Vérification complète du système avant lancement"""
    
    def __init__(self):
        self.modules_status = {}
        self.errors = []
        self.warnings = []
        self.critical_missing = []
        
    def check_all(self) -> bool:
        """Effectue toutes les vérifications - retourne True si système OK"""
        print("\n" + "="*70)
        print("[SYSTEM CHECK] Verification de tous les modules")
        print("="*70 + "\n")
        
        # 1. Environnement
        self._check_environment()
        
        # 2. Modules MODE PRESTIGE
        self._check_prestige_modules()
        
        # 3. Modules MODE SUPÉRIEUR
        self._check_superieur_modules()
        
        # 4. Modules COMMUNS
        self._check_common_modules()
        
        # 5. Profils Client
        self._check_client_profiles()
        
        # 6. Configuration
        self._check_configuration()
        
        # 7. Résumé
        return self._print_summary()
    
    def _check_environment(self):
        """Vérification environnement et .env"""
        print("[ENVIRONNEMENT]")
        print("-" * 70)
        
        # .env file
        env_exists = os.path.exists('.env')
        self._log_status("Fichier .env", env_exists, critical=True)
        
        # OpenAI API Key
        api_key = os.getenv('OPENAI_API_KEY')
        has_key = api_key and api_key.strip() and api_key != "votre_cle_openai_ici"
        self._log_status("OpenAI API Key", has_key, critical=True)
        
        # Python version
        py_version = f"{sys.version_info.major}.{sys.version_info.minor}"
        py_ok = sys.version_info >= (3, 8)
        self._log_status(f"Python {py_version}", py_ok, critical=True)
        
        print()
    
    def _check_prestige_modules(self):
        """Vérification modules MODE PRESTIGE"""
        print("[MODE PRESTIGE] - Modules")
        print("-" * 70)
        
        # Drone Virtual Engine
        status = self._check_import("drone_virtual_engine", 
                                    ["generer_mission_drone_virtuelle", "MissionDroneVirtuelle"])
        self._log_status("Drone Virtual Engine", status)
        
        # World Engine 3D
        status = self._check_import("drone_world_engine", ["generate_3d_preview"])
        self._log_status("World Engine 3D", status)
        
        # Vision AI
        status = self._check_import("drone_vision_ai", ["generer_video_drone_ai"])
        self._log_status("Vision AI", status)
        
        # Interactive Pilot
        status = self._check_import("drone_interactive_pilot", ["run_prestige_drone_interactif"])
        self._log_status("Interactive Pilot", status)
        
        # Cinematic Engine
        status = self._check_import("cinematic_engine", 
                                    ["CinematicEngine", "create_cinematic_from_session"])
        self._log_status("Cinematic Engine", status)
        
        # Cinema Rig
        status = self._check_import("cinema_rig", ["CinemaRig"])
        self._log_status("Cinema Rig", status)
        
        # Video Export 4K
        status = self._check_import("video_export_4k", 
                                    ["export_video_4k", "export_prestige_4k"])
        self._log_status("Video Export 4K", status)
        
        # Map Renderer
        status = self._check_import("maptiles_renderer", ["MapTilesRenderer"])
        self._log_status("Map Tiles Renderer", status)
        
        # Stabilization Gyro
        status = self._check_import("gyro_stabilization", ["GyroStabilizer"])
        self._log_status("Gyro Stabilization", status)
        
        # LUT Cinema
        status = self._check_import("lut_cinema", ["LUTProcessor"])
        self._log_status("LUT Cinema", status)
        
        # Depth of Field
        status = self._check_import("depth_of_field", ["DepthOfFieldProcessor"])
        self._log_status("Depth of Field", status)
        
        # Motion Blur
        status = self._check_import("motion_blur", ["MotionBlurProcessor"])
        self._log_status("Motion Blur", status)
        
        # Night Mode
        status = self._check_import("night_mode", ["NightModeProcessor"])
        self._log_status("Night Mode", status)
        
        # HDR Weather
        status = self._check_import("hdr_weather", ["HDRWeatherProcessor"])
        self._log_status("HDR Weather", status)
        
        # Golden Hour
        status = self._check_import("golden_hour", ["GoldenHourProcessor"])
        self._log_status("Golden Hour", status)
        
        print()
    
    def _check_superieur_modules(self):
        """Vérification modules MODE SUPÉRIEUR"""
        print("[MODE SUPERIEUR] - Modules")
        print("-" * 70)
        
        # Music AI
        status = self._check_import("music_ai", 
                                    ["suggest_music_for_video", "apply_music_to_video"])
        self._log_status("Music AI", status)
        
        # Text AI
        status = self._check_import("text_ai", 
                                    ["generate_hooks", "generate_hashtags", "generate_slogan"])
        self._log_status("Text AI (Hooks/Hashtags)", status)
        
        # Text AI Integrator
        status = self._check_import("text_ai_integrator", 
                                    ["inject_text_to_story", "inject_text_to_prestige"])
        self._log_status("Text AI Integrator", status)
        
        print()
    
    def _check_common_modules(self):
        """Vérification modules communs"""
        print("[MODULES COMMUNS]")
        print("-" * 70)
        
        # Performance Optimizer
        status = self._check_import("core.performance_optimizer", 
                                    ["fast_rotation_detector", "get_cache_stats"])
        self._log_status("Performance Optimizer V4", status)
        
        # Film Grain
        status = self._check_import("film_grain", ["FilmGrainProcessor"])
        self._log_status("Film Grain", status)
        
        print()
    
    def _check_client_profiles(self):
        """Vérification système de profils client"""
        print("[PROFILS CLIENT]")
        print("-" * 70)
        
        # Client Profiles Module
        status = self._check_import("client_profiles", 
                                    ["ClientProfileManager", "load_profile", "create_profile"])
        self._log_status("Client Profiles Manager", status)
        
        # ISM Profiles JSON
        ism_file = "ism_profiles.json"
        ism_exists = os.path.exists(ism_file)
        self._log_status("ISM Profiles Database", ism_exists)
        
        if ism_exists:
            try:
                import json
                with open(ism_file, 'r', encoding='utf-8') as f:
                    profiles = json.load(f)
                    count = len(profiles.get('clients', []))
                    print(f"    [INFO] {count} profils charges")
            except Exception as e:
                self.warnings.append(f"Erreur lecture ISM profiles: {e}")
        
        print()
    
    def _check_configuration(self):
        """Vérification fichiers de configuration"""
        print("[CONFIGURATION]")
        print("-" * 70)
        
        # config_IA.json
        config_ia = os.path.join("IA", "config_IA.json")
        config_exists = os.path.exists(config_ia)
        self._log_status("Config IA", config_exists)
        
        # Output directories
        dirs = ["output", "output/stories", "output/prestige"]
        for d in dirs:
            exists = os.path.exists(d)
            if not exists:
                try:
                    os.makedirs(d, exist_ok=True)
                    self._log_status(f"Dossier {d}", True, created=True)
                except:
                    self._log_status(f"Dossier {d}", False)
            else:
                self._log_status(f"Dossier {d}", True)
        
        print()
    
    def _check_import(self, module_name: str, required_items: List[str] = None) -> bool:
        """Vérifie qu'un module peut être importé avec ses éléments requis"""
        try:
            module = __import__(module_name, fromlist=required_items or [])
            
            # Vérifier items requis
            if required_items:
                for item in required_items:
                    if not hasattr(module, item):
                        self.warnings.append(f"{module_name} manque: {item}")
                        return False
            
            self.modules_status[module_name] = True
            return True
            
        except ImportError as e:
            self.modules_status[module_name] = False
            self.warnings.append(f"{module_name}: {str(e)}")
            return False
        except Exception as e:
            self.modules_status[module_name] = False
            self.errors.append(f"{module_name}: {str(e)}")
            return False
    
    def _log_status(self, name: str, status: bool, critical: bool = False, created: bool = False):
        """Affiche le statut d'un élément"""
        if status:
            icon = "[OK]" if not created else "[CREE]"
            suffix = " (cree)" if created else ""
            print(f"  {icon} {name}{suffix}")
        else:
            icon = "[ERREUR]" if critical else "[WARN]"
            print(f"  {icon} {name}")
            if critical:
                self.critical_missing.append(name)
    
    def _print_summary(self) -> bool:
        """Affiche le résumé et retourne True si système stable"""
        print("="*70)
        print("[RESUME]")
        print("="*70)
        
        # Statistiques
        total = len(self.modules_status)
        active = sum(1 for v in self.modules_status.values() if v)
        inactive = total - active
        
        print(f"\n[MODULES] {active}/{total} actifs")
        
        if self.critical_missing:
            print(f"\n[ERREUR] CRITIQUES MANQUANTS: {len(self.critical_missing)}")
            for item in self.critical_missing:
                print(f"   - {item}")
        
        if self.errors:
            print(f"\n[ERREUR] ERREURS: {len(self.errors)}")
            for err in self.errors[:5]:  # Limit to 5
                print(f"   - {err}")
        
        if self.warnings:
            print(f"\n[WARN] AVERTISSEMENTS: {len(self.warnings)}")
            for warn in self.warnings[:5]:  # Limit to 5
                print(f"   - {warn}")
        
        # Verdict
        print("\n" + "="*70)
        
        if self.critical_missing:
            print("[ERREUR] SYSTEME NON STABLE - Elements critiques manquants")
            print("="*70 + "\n")
            return False
        
        elif inactive > 0:
            print(f"[WARN] SYSTEME PARTIELLEMENT STABLE - {inactive} modules optionnels inactifs")
            print("   Le programme peut fonctionner avec fallback")
            print("="*70 + "\n")
            return True
        
        else:
            print("[OK] SYSTEME 100% STABLE - Tous les modules sont actifs")
            print("="*70 + "\n")
            return True


def run_system_check() -> bool:
    """Point d'entrée principal - lance la vérification complète"""
    checker = SystemChecker()
    return checker.check_all()


if __name__ == "__main__":
    # Test standalone
    stable = run_system_check()
    sys.exit(0 if stable else 1)
