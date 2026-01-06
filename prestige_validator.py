"""
PRESTIGE MODE VALIDATOR - Validation complète du MODE PRESTIGE
Vérifie que tous les composants critiques fonctionnent correctement
"""
import os
import sys
from typing import Tuple, Dict, Optional

class PrestigeValidator:
    """Validateur pour le MODE PRESTIGE"""
    
    def __init__(self):
        self.validation_results = {}
        self.errors = []
        self.warnings = []
    
    def validate_all(self, address: str = None) -> bool:
        """Validation complète du MODE PRESTIGE"""
        print("\n" + "="*70)
        print("[PRESTIGE] VALIDATION MODE PRESTIGE")
        print("="*70 + "\n")
        
        # 1. Modules requis
        modules_ok = self._validate_modules()
        
        # 2. Cartographie
        map_ok = self._validate_cartography()
        
        # 3. Drone Controller
        drone_ok = self._validate_drone_controller()
        
        # 4. World Renderer
        world_ok = self._validate_world_renderer()
        
        # 5. Effets cinématiques
        effects_ok = self._validate_cinematic_effects()
        
        # 6. Export 4K
        export_ok = self._validate_export_4k()
        
        # 7. Test adresse (si fournie)
        address_ok = True
        if address:
            address_ok = self._validate_address_geocoding(address)
        
        # Résumé
        all_ok = modules_ok and map_ok and drone_ok and world_ok and effects_ok and export_ok and address_ok
        
        self._print_summary(all_ok)
        
        return all_ok
    
    def _validate_modules(self) -> bool:
        """Valide que les modules critiques sont chargés"""
        print("[MODULES] MODULES CRITIQUES")
        print("-" * 70)
        
        critical_modules = [
            "drone_virtual_engine",
            "drone_world_engine",
            "cinematic_engine",
            "video_export_4k"
        ]
        
        all_ok = True
        for module_name in critical_modules:
            try:
                module = __import__(module_name)
                self._log_ok(f"Module {module_name}")
            except ImportError:
                self._log_fail(f"Module {module_name}")
                self.errors.append(f"Module critique manquant: {module_name}")
                all_ok = False
        
        print()
        return all_ok
    
    def _validate_cartography(self) -> bool:
        """Valide le système de cartographie"""
        print("[MAP]  CARTOGRAPHIE")
        print("-" * 70)
        
        try:
            # Test import MapTilesRenderer
            from maptiles_renderer import MapTilesRenderer
            self._log_ok("MapTilesRenderer importé")
            
            # Vérifier fichiers de tuiles
            tile_dirs = [
                "map_tiles",
                "map_tiles_cache"
            ]
            
            for tile_dir in tile_dirs:
                if os.path.exists(tile_dir):
                    self._log_ok(f"Dossier {tile_dir} trouvé")
                else:
                    self._log_warning(f"Dossier {tile_dir} absent (sera créé)")
            
            print()
            return True
            
        except ImportError as e:
            self._log_fail("MapTilesRenderer non disponible")
            self.warnings.append(f"Cartographie: {e}")
            print()
            return False
    
    def _validate_drone_controller(self) -> bool:
        """Valide le contrôleur de drone"""
        print("[DRONE] DRONE CONTROLLER")
        print("-" * 70)
        
        try:
            from drone_virtual_engine import MissionDroneVirtuelle, generer_mission_drone_virtuelle
            self._log_ok("MissionDroneVirtuelle chargée")
            
            # Test création mission basique
            try:
                test_mission = MissionDroneVirtuelle(
                    lat=48.8566,
                    lon=2.3522,
                    altitude_base=50
                )
                self._log_ok("Création mission test réussie")
                
                # Test génération de waypoints
                if hasattr(test_mission, 'waypoints'):
                    self._log_ok("Structure waypoints présente")
                
            except Exception as e:
                self._log_warning(f"Erreur création mission: {e}")
            
            print()
            return True
            
        except ImportError as e:
            self._log_fail("Drone Controller non disponible")
            self.errors.append(f"Drone: {e}")
            print()
            return False
    
    def _validate_world_renderer(self) -> bool:
        """Valide le moteur de rendu 3D"""
        print("[WORLD] WORLD RENDERER 3D")
        print("-" * 70)
        
        try:
            from drone_world_engine import generate_3d_preview
            self._log_ok("generate_3d_preview chargé")
            
            # Vérifier dépendances 3D
            try:
                import pyvista
                self._log_ok("PyVista disponible")
            except ImportError:
                self._log_warning("PyVista non disponible (fallback 2D)")
            
            print()
            return True
            
        except ImportError as e:
            self._log_fail("World Renderer non disponible")
            self.errors.append(f"World Renderer: {e}")
            print()
            return False
    
    def _validate_cinematic_effects(self) -> bool:
        """Valide les effets cinématiques"""
        print("[VIDEO] EFFETS CINÉMATIQUES")
        print("-" * 70)
        
        effects_modules = {
            "gyro_stabilization": "Gyro Stabilization",
            "lut_cinema": "LUT Cinema",
            "depth_of_field": "Depth of Field",
            "motion_blur": "Motion Blur",
            "night_mode": "Night Mode",
            "hdr_weather": "HDR Weather",
            "golden_hour": "Golden Hour",
            "cinema_rig": "Cinema Rig",
            "film_grain": "Film Grain"
        }
        
        available = 0
        for module_name, display_name in effects_modules.items():
            try:
                __import__(module_name)
                self._log_ok(display_name)
                available += 1
            except ImportError:
                self._log_warning(f"{display_name} (optionnel)")
        
        print(f"\n  [INFO]  {available}/{len(effects_modules)} effets disponibles\n")
        
        # Au moins 3 effets requis pour MODE PRESTIGE
        if available >= 3:
            return True
        else:
            self.warnings.append(f"Seulement {available} effets disponibles (3 recommandés)")
            return False
    
    def _validate_export_4k(self) -> bool:
        """Valide l'export vidéo 4K"""
        print("[EXPORT] EXPORT 4K/8K")
        print("-" * 70)
        
        try:
            from video_export_4k import verify_ffmpeg, export_prestige_4k
            self._log_ok("Module export_4k chargé")
            
            # Vérifier ffmpeg
            if verify_ffmpeg():
                self._log_ok("ffmpeg détecté")
                print()
                return True
            else:
                self._log_warning("ffmpeg non trouvé (export limité)")
                self.warnings.append("ffmpeg manquant - export 4K/8K désactivé")
                print()
                return False
                
        except ImportError as e:
            self._log_fail("Module export_4k non disponible")
            self.errors.append(f"Export 4K: {e}")
            print()
            return False
    
    def _validate_address_geocoding(self, address: str) -> bool:
        """Valide qu'une adresse peut être géocodée"""
        print("📍 GÉOCODAGE ADRESSE")
        print("-" * 70)
        print(f"  Adresse: {address}")
        
        try:
            # Test géocodage
            try:
                import geocoder
            except ImportError:
                print("[WARNING] geocoder non installé - validation GPS désactivée")
                geocoder = None
            result = geocoder.osm(address)
            
            if result.ok and result.latlng:
                lat, lon = result.latlng
                self._log_ok(f"Coordonnées: {lat:.4f}, {lon:.4f}")
                
                # Vérifier que les coordonnées sont valides
                if -90 <= lat <= 90 and -180 <= lon <= 180:
                    self._log_ok("Coordonnées valides")
                    print()
                    return True
                else:
                    self._log_fail("Coordonnées hors limites")
                    self.errors.append(f"Coordonnées invalides: {lat}, {lon}")
                    print()
                    return False
            else:
                self._log_warning("Géocodage échoué (test avec adresse réelle)")
                print()
                return True  # Non bloquant pour test
                
        except ImportError:
            self._log_warning("Module geocoder non disponible")
            self.warnings.append("Géocodage: installer geocoder")
            print()
            return True  # Non bloquant
        except Exception as e:
            self._log_warning(f"Erreur géocodage: {e}")
            print()
            return True  # Non bloquant
    
    def _log_ok(self, message: str):
        """Log succès"""
        print(f"  [OK] {message}")
    
    def _log_fail(self, message: str):
        """Log échec"""
        print(f"  [ERREUR] {message}")
    
    def _log_warning(self, message: str):
        """Log avertissement"""
        print(f"  [WARN]  {message}")
    
    def _print_summary(self, all_ok: bool):
        """Affiche le résumé de validation"""
        print("="*70)
        print("[RESUME] RÉSUMÉ VALIDATION")
        print("="*70)
        
        if self.errors:
            print(f"\n[ERREUR] ERREURS CRITIQUES: {len(self.errors)}")
            for err in self.errors:
                print(f"   - {err}")
        
        if self.warnings:
            print(f"\n[WARN]  AVERTISSEMENTS: {len(self.warnings)}")
            for warn in self.warnings[:5]:
                print(f"   - {warn}")
        
        print("\n" + "="*70)
        if all_ok and not self.errors:
            print("[OK] MODE PRESTIGE PRÊT")
        elif not self.errors:
            print("[WARN]  MODE PRESTIGE PARTIELLEMENT PRÊT (avec fallback)")
        else:
            print("[ERREUR] MODE PRESTIGE NON OPÉRATIONNEL")
        print("="*70 + "\n")


def validate_prestige_mode(address: str = None) -> bool:
    """Point d'entrée - valide le MODE PRESTIGE"""
    validator = PrestigeValidator()
    return validator.validate_all(address)


if __name__ == "__main__":
    # Test standalone
    test_address = "Tour Eiffel, Paris" if len(sys.argv) < 2 else sys.argv[1]
    ready = validate_prestige_mode(test_address)
    sys.exit(0 if ready else 1)
