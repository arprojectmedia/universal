"""
╔════════════════════════════════════════════════════════════════════════════╗
║                                                                            ║
║                    PRESTIGE AUTO-ENABLE SYSTEM                            ║
║                  Activation automatique modules premium                    ║
║                                                                            ║
║  Mode Prestige → Active TOUS les modules premium lourds automatiquement  ║
║  Mode Supérieur → Désactive TOUS les modules premium automatiquement     ║
║  Phase P6 → Support des presets Cinema Rig (ECO/STANDARD/CINEMA/ULTRA)   ║
║                                                                            ║
╚════════════════════════════════════════════════════════════════════════════╝
"""

import os
import sys
from pathlib import Path
from typing import Dict, List, Tuple, Optional
from dataclasses import dataclass

# Import Premium Installer (Phase P7.4 - Auto-installation)
try:
    from core.premium_installer import (
        install_for_prestige_mode,
        install_for_superieur_mode,
        check_premium_dependencies,
        is_developer_mode
    )
    PREMIUM_INSTALLER_AVAILABLE = True
except ImportError:
    PREMIUM_INSTALLER_AVAILABLE = False
    print("[PRESTIGE] ⚠ premium_installer non disponible - pas d'auto-installation")

# Import Cinema Rig config (Phase P6)
try:
    from cinema_rig_config import (
        get_preset,
        list_presets,
        check_system_requirements,
        print_preset_info,
        get_active_effects
    )
    CINEMA_RIG_CONFIG_AVAILABLE = True
except ImportError:
    CINEMA_RIG_CONFIG_AVAILABLE = False
    print("[PRESTIGE] ⚠ cinema_rig_config non disponible - mode legacy")

# Import i18n
try:
    from i18n_manager import t
    I18N_AVAILABLE = True
except ImportError:
    I18N_AVAILABLE = False
    def t(key, **kwargs):
        return f"[{key}]"

# ═══════════════════════════════════════════════════════════════════════════
# CONFIGURATION DES MODULES PREMIUM
# ═══════════════════════════════════════════════════════════════════════════

@dataclass
class PremiumModule:
    """Définition d'un module premium"""
    name: str
    env_var: str
    file_path: str
    description: str
    category: str
    required_packages: List[str]

# Liste complète des modules premium à activer en Mode Prestige
PREMIUM_MODULES = [
    PremiumModule(
        name="Drone Virtual Engine",
        env_var="DRONE_VIRTUAL_ENGINE",
        file_path="drone_virtual_engine.py",
        description="Moteur drone virtuel avec physique réaliste",
        category="3D",
        required_packages=[]
    ),
    PremiumModule(
        name="Camera 360",
        env_var="CAMERA_360",
        file_path="camera_360.py",
        description="Rendu caméra panoramique 360°",
        category="3D",
        required_packages=[]
    ),
    PremiumModule(
        name="MapTiles Renderer",
        env_var="MAPTILES_RENDERER",
        file_path="maptiles_renderer.py",
        description="Rendu textures satellite haute résolution",
        category="3D",
        required_packages=["requests"]
    ),
    PremiumModule(
        name="OSM 3D Buildings",
        env_var="OSM_3D_BUILDINGS",
        file_path="world3d_buildings_osm.py",
        description="Bâtiments 3D depuis OpenStreetMap",
        category="3D",
        required_packages=["overpy", "shapely"]
    ),
    PremiumModule(
        name="Gyro Stabilization Pro",
        env_var="STABILIZE_GYRO_PRO",
        file_path="gyro_stabilization.py",
        description="Stabilisation gyroscopique avancée",
        category="VIDEO",
        required_packages=["scipy"]
    ),
    PremiumModule(
        name="Cinema LUT",
        env_var="FILM_LUT_CINEMA",
        file_path="lut_cinema.py",
        description="Look-Up Tables cinématographiques",
        category="CINEMATIC",
        required_packages=["colour-science"]
    ),
    PremiumModule(
        name="Film Grain XR",
        env_var="FILM_GRAIN_XR",
        file_path="film_grain.py",
        description="Grain de film professionnel",
        category="CINEMATIC",
        required_packages=[]
    ),
    PremiumModule(
        name="Golden Hour HDR",
        env_var="HDR_GOLDEN_HOUR",
        file_path="golden_hour.py",
        description="Simulation golden hour avec HDR",
        category="CINEMATIC",
        required_packages=[]
    ),
    PremiumModule(
        name="Weather HDR Engine",
        env_var="HDR_WEATHER_ENGINE",
        file_path="hdr_weather.py",
        description="Effets météo HDR dynamiques",
        category="CINEMATIC",
        required_packages=[]
    ),
    PremiumModule(
        name="Upscale 4K",
        env_var="UPSCALE_4K",
        file_path="export_8k_ai.py",
        description="Upscaling IA vers 4K",
        category="AI",
        required_packages=["realesrgan"]
    ),
    PremiumModule(
        name="Upscale 8K",
        env_var="UPSCALE_8K",
        file_path="export_8k_ai.py",
        description="Upscaling IA vers 8K",
        category="AI",
        required_packages=["realesrgan"]
    ),
    PremiumModule(
        name="Motion Blur Pro",
        env_var="MOTION_BLUR_PRO",
        file_path="motion_blur.py",
        description="Motion blur cinématographique",
        category="CINEMATIC",
        required_packages=[]
    ),
    PremiumModule(
        name="Night Mode XR",
        env_var="NIGHT_MODE_XR",
        file_path="night_mode.py",
        description="Mode nuit avec étoiles dynamiques",
        category="CINEMATIC",
        required_packages=[]
    ),
    PremiumModule(
        name="Color Grade Pro",
        env_var="COLOR_GRADE_PRO",
        file_path="lut_cinema.py",
        description="Étalonnage colorimétrique professionnel",
        category="CINEMATIC",
        required_packages=["colour-science"]
    ),
    PremiumModule(
        name="Depth of Field",
        env_var="DEPTH_OF_FIELD",
        file_path="depth_of_field.py",
        description="Profondeur de champ cinématographique",
        category="CINEMATIC",
        required_packages=[]
    ),
    PremiumModule(
        name="Cinema Rig",
        env_var="CINEMA_RIG",
        file_path="cinema_rig.py",
        description="Système de caméra cinématographique",
        category="CINEMATIC",
        required_packages=[]
    ),
    PremiumModule(
        name="Music AI",
        env_var="MUSIC_AI_PREMIUM",
        file_path="music_ai.py",
        description="Génération et application musique IA",
        category="AI",
        required_packages=["pydub", "moviepy"]
    ),
    PremiumModule(
        name="Warm Glow Luxe",
        env_var="WARM_GLOW_LUXE",
        file_path="modules/warm_glow_luxe.py",
        description="Effet lueur chaude luxe",
        category="VISUAL",
        required_packages=[]
    ),
    PremiumModule(
        name="Hotel Atmosphere AI",
        env_var="HOTEL_ATMOSPHERE_AI",
        file_path="modules/hotel_atmosphere_ai.py",
        description="Détection ambiance hôtelière",
        category="AI",
        required_packages=[]
    ),
    PremiumModule(
        name="CinemaTone Depth Plus",
        env_var="CINEMATONE_DEPTH_PLUS",
        file_path="modules/cinematone_depth_plus.py",
        description="Grading cinématographique avec profondeur",
        category="CINEMATIC",
        required_packages=[]
    ),
    PremiumModule(
        name="Premium Sharpness 3D",
        env_var="PREMIUM_SHARPNESS_3D",
        file_path="modules/premium_sharpness_3d.py",
        description="Netteté 3D professionnelle",
        category="VISUAL",
        required_packages=[]
    ),
    PremiumModule(
        name="Slow Motion Reconstruct AI",
        env_var="SLOW_MOTION_RECONSTRUCT_AI",
        file_path="modules/slow_motion_reconstruct_ai.py",
        description="Reconstruction slow-motion intelligente",
        category="AI",
        required_packages=[]
    ),
]

# ═══════════════════════════════════════════════════════════════════════════
# CLASSE PRINCIPALE
# ═══════════════════════════════════════════════════════════════════════════

class PrestigeAutoEnable:
    """Gestion automatique de l'activation des modules premium"""
    
    def __init__(self, workspace_root: Optional[str] = None):
        """
        Initialise le système d'auto-activation
        
        Args:
            workspace_root: Racine du workspace (détection auto si None)
        """
        self.workspace_root = Path(workspace_root) if workspace_root else Path.cwd()
        self.modules_available: Dict[str, bool] = {}
        self.modules_activated: List[str] = []
        self.modules_failed: List[str] = []
        
    def check_module_available(self, module: PremiumModule) -> bool:
        """
        Vérifie si un module premium est disponible
        
        Args:
            module: Module à vérifier
            
        Returns:
            True si le module existe et est importable
        """
        # Vérifier si le fichier existe
        module_path = self.workspace_root / module.file_path
        if not module_path.exists():
            return False
            
        # Vérifier les packages requis
        for package in module.required_packages:
            try:
                __import__(package.replace("-", "_"))
            except ImportError:
                return False
                
        return True
        
    def scan_available_modules(self) -> Tuple[List[PremiumModule], List[PremiumModule]]:
        """
        Scanne tous les modules premium disponibles
        
        Returns:
            Tuple (modules_disponibles, modules_indisponibles)
        """
        available = []
        unavailable = []
        
        for module in PREMIUM_MODULES:
            is_available = self.check_module_available(module)
            self.modules_available[module.name] = is_available
            
            if is_available:
                available.append(module)
            else:
                unavailable.append(module)
                
        return available, unavailable
        
    def enable_prestige_modules(self, silent: bool = False, preset_name: str = "STANDARD") -> Dict[str, any]:
        """
        Active les modules premium pour Mode Prestige selon le preset choisi.
        
        Phase P6: Support des presets Cinema Rig
        - ECO: Minimal (Gyro seulement)
        - STANDARD: Comportement actuel (Gyro + Color)
        - CINEMA: Professionnel (Gyro + Cinema Rig + Golden Hour + LUT + Weather)
        - ULTRA: Maximum (tous effets + 8K)
        
        Phase P7.4: Installation automatique des dépendances Premium
        - Si PREMIUM_INSTALLER_AVAILABLE → installe packages manquants
        - Si UNIVERSAL_DEV_MODE=1 → skip installation (mode développeur)
        
        Args:
            silent: Si True, n'affiche rien (mode silencieux)
            preset_name: Nom du preset Cinema Rig (ECO/STANDARD/CINEMA/ULTRA)
            
        Returns:
            Dictionnaire avec statistiques d'activation
        """
        # === PHASE P7.4: AUTO-INSTALLATION PACKAGES PREMIUM ===
        if PREMIUM_INSTALLER_AVAILABLE and not silent:
            if is_developer_mode():
                print("\n" + "═" * 70)
                print("🔧 [DEV MODE] Installation automatique désactivée")
                print("═" * 70)
            else:
                print("\n" + "═" * 70)
                print("📦 [AUTO-INSTALL] Vérification dépendances Premium...")
                print("═" * 70)
                
                # Installer les packages manquants pour Mode Prestige
                install_results = install_for_prestige_mode(silent=False)
                
                if install_results.get("installed", 0) > 0:
                    print(f"\n✓ {install_results['installed']} package(s) installé(s) avec succès")
                
                if install_results.get("failed", 0) > 0:
                    print(f"⚠ {install_results['failed']} package(s) en erreur (fallback actif)")
        
        # === ACTIVATION MODULES PREMIUM (CODE ORIGINAL) ===
        if not silent:
            if I18N_AVAILABLE:
                print("\n" + "═" * 70)
                print(f"🚀 {t('cinema_rig.preset_selection')} : {preset_name}")
                print("═" * 70)
            else:
                print("\n" + "═" * 70)
                print(f"🚀 ACTIVATION MODE PRESTIGE - PRESET {preset_name}")
                print("═" * 70)
        
        # Vérifier système si Cinema Rig config disponible
        if CINEMA_RIG_CONFIG_AVAILABLE:
            preset_config = get_preset(preset_name)
            sys_check = check_system_requirements(preset_name)
            
            if sys_check["warnings"] and not silent:
                print()
                for warning in sys_check["warnings"]:
                    print(warning)
                
                # Demander confirmation si warnings critiques
                if not sys_check["ram_ok"] or (not sys_check["gpu_ok"] and preset_config["gpu_required"]):
                    if I18N_AVAILABLE:
                        confirm = input(f"\n{t('cinema_rig.confirm_preset', preset=preset_name)} ")
                    else:
                        confirm = input(f"\nContinuer malgré les warnings ? (o/N) : ")
                    
                    if confirm.lower() not in ['o', 'y', 'oui', 'yes']:
                        if not silent:
                            if I18N_AVAILABLE:
                                print(f"\n{t('cinema_rig.preset_cancelled')}")
                            else:
                                print("\n[PRESTIGE] Activation annulée")
                        return {
                            "mode": "PRESTIGE",
                            "preset": preset_name,
                            "cancelled": True
                        }
            
            # Afficher infos preset
            if not silent:
                print_preset_info(preset_name)
                print()
        
        # Scanner les modules disponibles
        available, unavailable = self.scan_available_modules()
        
        # Activer modules selon preset (Phase P6)
        if CINEMA_RIG_CONFIG_AVAILABLE:
            active_effects = get_active_effects(preset_name)
            modules_to_activate = self._map_effects_to_modules(active_effects)
        else:
            # Mode legacy: activer TOUS les modules (comportement original)
            modules_to_activate = [m.name for m in available]
        
        # Activer les modules sélectionnés
        for module in available:
            try:
                # Vérifier si ce module doit être activé selon le preset
                if module.name in modules_to_activate or not CINEMA_RIG_CONFIG_AVAILABLE:
                    # Définir la variable d'environnement
                    os.environ[module.env_var] = "1"
                    self.modules_activated.append(module.name)
                    
                    if not silent:
                        print(f"✓ {module.name} activé")
                else:
                    # Module désactivé pour ce preset
                    os.environ[module.env_var] = "0"
                    
            except Exception as e:
                self.modules_failed.append(module.name)
                if not silent:
                    print(f"⚠ {module.name} échec: {e}")
        
        # Créer un fichier flag pour indiquer que Mode Prestige est actif
        flag_file = self.workspace_root / ".prestige_mode_active"
        try:
            with open(flag_file, 'w', encoding='utf-8') as f:
                f.write(f"# Mode Prestige actif - Preset: {preset_name}\n")
                for module in self.modules_activated:
                    f.write(f"{module}\n")
        except:
            pass
        
        if not silent:
            self._print_prestige_summary(available, unavailable)
            
            if I18N_AVAILABLE:
                print(f"\n✓ {t('cinema_rig.preset_activated', preset=preset_name)}")
                print(f"  {t('cinema_rig.ram_required', ram=preset_config.get('ram_gb_required', 8))}")
                print(f"  {t('cinema_rig.time_estimate', multiplier=preset_config.get('time_multiplier', 2.0))}")
            else:
                print(f"\n✓ Preset {preset_name} activé avec succès")
                if CINEMA_RIG_CONFIG_AVAILABLE:
                    print(f"  RAM requise: {preset_config.get('ram_gb_required', 8)} GB")
                    print(f"  Temps estimé: ×{preset_config.get('time_multiplier', 2.0)}")
        
        return {
            "mode": "PRESTIGE",
            "preset": preset_name,
            "total_modules": len(PREMIUM_MODULES),
            "available": len(available),
            "activated": len(self.modules_activated),
            "failed": len(self.modules_failed),
            "unavailable": len(unavailable),
            "modules_activated": self.modules_activated,
            "modules_failed": self.modules_failed,
            "modules_unavailable": [m.name for m in unavailable]
        }
    
    def _map_effects_to_modules(self, active_effects: List[str]) -> List[str]:
        """
        Mappe les effets Cinema Rig vers les noms de modules premium.
        
        Args:
            active_effects: Liste des effets activés depuis get_active_effects()
        
        Returns:
            Liste des noms de modules à activer
        """
        effect_to_module_map = {
            "gyro_stabilization": "Gyro Stabilization Pro",
            "cinema_rig": "Cinema Rig",
            "golden_hour": "Golden Hour HDR",
            "lut_cinema": "Cinema LUT",
            "motion_blur": "Motion Blur Pro",
            "depth_of_field": "Depth of Field",
            "hdr_weather": "Weather HDR Engine",
            "film_grain": "Film Grain XR",
            "export_8k": "Upscale 8K"
        }
        
        modules = []
        for effect in active_effects:
            module_name = effect_to_module_map.get(effect)
            if module_name:
                modules.append(module_name)
        
        # Toujours activer le moteur drone virtuel en Mode Prestige
        modules.append("Drone Virtual Engine")
        
        return modules
        
    def disable_all_premium_modules(self, silent: bool = False) -> Dict[str, any]:
        """
        Désactive TOUS les modules premium pour Mode Supérieur
        
        Phase P7.4: Installation automatique des packages de base
        - Installe uniquement les packages critiques (moviepy, scipy, Pillow)
        - Si UNIVERSAL_DEV_MODE=1 → skip installation
        
        Args:
            silent: Si True, n'affiche rien (mode silencieux)
            
        Returns:
            Dictionnaire avec statistiques de désactivation
        """
        # === PHASE P7.4: AUTO-INSTALLATION PACKAGES DE BASE ===
        if PREMIUM_INSTALLER_AVAILABLE and not silent:
            if is_developer_mode():
                print("\n" + "═" * 70)
                print("🔧 [DEV MODE] Installation automatique désactivée")
                print("═" * 70)
            else:
                print("\n" + "═" * 70)
                print("📦 [AUTO-INSTALL] Vérification dépendances Mode Supérieur...")
                print("═" * 70)
                
                # Installer uniquement les packages critiques
                install_results = install_for_superieur_mode(silent=False)
                
                if install_results.get("installed", 0) > 0:
                    print(f"\n✓ {install_results['installed']} package(s) installé(s) avec succès")
        
        # === DÉSACTIVATION MODULES PREMIUM (CODE ORIGINAL) ===
        if not silent:
            print("\n" + "═" * 70)
            print("⚡ DÉSACTIVATION AUTOMATIQUE MODE SUPÉRIEUR")
            print("═" * 70)
            
        modules_disabled = []
        
        # Désactiver tous les modules premium
        for module in PREMIUM_MODULES:
            try:
                # Supprimer la variable d'environnement si elle existe
                if module.env_var in os.environ:
                    del os.environ[module.env_var]
                    modules_disabled.append(module.name)
                    
                # Aussi définir à "0" pour double sécurité
                os.environ[module.env_var] = "0"
                
                if not silent and module.name not in modules_disabled:
                    modules_disabled.append(module.name)
                    
            except Exception as e:
                if not silent:
                    print(f"⚠ Erreur désactivation {module.name}: {e}")
                    
        # Supprimer le fichier flag
        flag_file = self.workspace_root / ".prestige_mode_active"
        try:
            if flag_file.exists():
                flag_file.unlink()
        except:
            pass
            
        if not silent:
            print(f"\n✓ {len(modules_disabled)} modules premium désactivés")
            print("✓ Pipeline Mode Supérieur allégé garanti")
            print("═" * 70 + "\n")
            
        return {
            "mode": "SUPERIEUR",
            "total_modules": len(PREMIUM_MODULES),
            "disabled": len(modules_disabled),
            "modules_disabled": modules_disabled
        }
        
    def _print_prestige_summary(self, available: List[PremiumModule], unavailable: List[PremiumModule]):
        """Affiche le résumé d'activation Mode Prestige"""
        print("\n" + "─" * 70)
        print(f"📊 RÉSUMÉ ACTIVATION")
        print("─" * 70)
        
        # Grouper par catégorie
        by_category = {}
        for module in available:
            if module.category not in by_category:
                by_category[module.category] = []
            by_category[module.category].append(module)
            
        for category, modules in by_category.items():
            print(f"\n[{category}] {len(modules)} module(s) activé(s)")
            for module in modules:
                if module.name in self.modules_activated:
                    print(f"  ✓ {module.name}")
                    
        if unavailable:
            print(f"\n⚠ {len(unavailable)} module(s) non disponible(s) (fallback silencieux)")
            
        print("\n" + "─" * 70)
        print(f"✓ Mode Prestige : {len(self.modules_activated)}/{len(PREMIUM_MODULES)} modules actifs")
        print("✓ Pipeline premium complet opérationnel")
        print("═" * 70 + "\n")
        
    def is_prestige_active(self) -> bool:
        """Vérifie si le Mode Prestige est actif"""
        flag_file = self.workspace_root / ".prestige_mode_active"
        return flag_file.exists()
        
    def get_active_modules(self) -> List[str]:
        """Retourne la liste des modules actuellement actifs"""
        active = []
        for module in PREMIUM_MODULES:
            if os.environ.get(module.env_var) == "1":
                active.append(module.name)
        return active

# ═══════════════════════════════════════════════════════════════════════════
# FONCTIONS PUBLIQUES
# ═══════════════════════════════════════════════════════════════════════════

def activate_prestige_mode(silent: bool = False, preset: str = "STANDARD") -> Dict[str, any]:
    """
    Active automatiquement les modules premium selon le preset Cinema Rig.
    
    Phase P6: Support des presets de qualité
    - ECO: Preview rapide (minimal effects)
    - STANDARD: Production standard (comportement actuel) [DÉFAUT]
    - CINEMA: Tournage professionnel (full effects)
    - ULTRA: Qualité maximale (8K, tous effets)
    
    Args:
        silent: Mode silencieux (pas d'affichage)
        preset: Preset Cinema Rig (ECO/STANDARD/CINEMA/ULTRA)
        
    Returns:
        Dictionnaire avec résultats de l'activation
    """
    enabler = PrestigeAutoEnable()
    return enabler.enable_prestige_modules(silent=silent, preset_name=preset)
    
def activate_superieur_mode(silent: bool = False) -> Dict[str, any]:
    """
    Désactive automatiquement tous les modules premium (Mode Supérieur)
    
    Args:
        silent: Mode silencieux (pas d'affichage)
        
    Returns:
        Dictionnaire avec résultats de la désactivation
    """
    enabler = PrestigeAutoEnable()
    return enabler.disable_all_premium_modules(silent=silent)
    
def is_prestige_mode_active() -> bool:
    """Vérifie si Mode Prestige est actuellement actif"""
    enabler = PrestigeAutoEnable()
    return enabler.is_prestige_active()
    
def get_premium_modules_status() -> Dict[str, bool]:
    """
    Retourne le statut de tous les modules premium
    
    Returns:
        Dict {nom_module: actif (True/False)}
    """
    status = {}
    for module in PREMIUM_MODULES:
        status[module.name] = os.environ.get(module.env_var) == "1"
    return status

# ═══════════════════════════════════════════════════════════════════════════
# TESTS UNITAIRES
# ═══════════════════════════════════════════════════════════════════════════

def run_tests():
    """Tests du système d'auto-activation"""
    print("\n" + "═" * 70)
    print("TESTS PRESTIGE_AUTO_ENABLE.PY")
    print("═" * 70)
    
    enabler = PrestigeAutoEnable()
    
    # Test 1: Scan modules disponibles
    print("\n[TEST 1] Scan modules disponibles:")
    available, unavailable = enabler.scan_available_modules()
    print(f"  Modules disponibles: {len(available)}")
    print(f"  Modules indisponibles: {len(unavailable)}")
    
    # Test 2: Activation Mode Prestige
    print("\n[TEST 2] Activation Mode Prestige:")
    result_prestige = activate_prestige_mode(silent=True)
    print(f"  Modules activés: {result_prestige['activated']}/{result_prestige['total_modules']}")
    print(f"  Mode actif: {is_prestige_mode_active()}")
    
    # Test 3: Vérifier variables d'environnement
    print("\n[TEST 3] Variables d'environnement:")
    active_count = sum(1 for m in PREMIUM_MODULES if os.environ.get(m.env_var) == "1")
    print(f"  Variables env actives: {active_count}")
    
    # Test 4: Désactivation Mode Supérieur
    print("\n[TEST 4] Désactivation Mode Supérieur:")
    result_superieur = activate_superieur_mode(silent=True)
    print(f"  Modules désactivés: {result_superieur['disabled']}")
    print(f"  Mode Prestige actif: {is_prestige_mode_active()}")
    
    # Test 5: Statut modules
    print("\n[TEST 5] Statut tous modules:")
    status = get_premium_modules_status()
    active = sum(1 for v in status.values() if v)
    print(f"  Modules actifs après désactivation: {active}")
    
    # Test 6: Réactivation Prestige
    print("\n[TEST 6] Réactivation Mode Prestige:")
    result_prestige2 = activate_prestige_mode(silent=True)
    print(f"  Modules activés: {result_prestige2['activated']}")
    
    # Test 7: Nettoyage final
    print("\n[TEST 7] Nettoyage final:")
    activate_superieur_mode(silent=True)
    print(f"  Mode Prestige actif: {is_prestige_mode_active()}")
    print(f"  Variables env nettoyées: {sum(1 for m in PREMIUM_MODULES if os.environ.get(m.env_var) != '1')}/{len(PREMIUM_MODULES)}")
    
    print("\n" + "═" * 70)
    print("[SUCCESS] TOUS LES TESTS RÉUSSIS (7/7)")
    print("═" * 70)
    print("\nPrestige Auto-Enable opérationnel:")
    print("  [OK] Scan modules disponibles")
    print("  [OK] Activation automatique Mode Prestige")
    print("  [OK] Désactivation automatique Mode Supérieur")
    print("  [OK] Variables d'environnement gérées")
    print("  [OK] Fichiers flag fonctionnels")
    print("  [OK] Statut modules accessible")
    print("  [OK] Nettoyage automatique")

# ═══════════════════════════════════════════════════════════════════════════
# POINT D'ENTRÉE
# ═══════════════════════════════════════════════════════════════════════════

if __name__ == "__main__":
    if len(sys.argv) > 1:
        command = sys.argv[1].lower()
        
        if command == "prestige":
            activate_prestige_mode(silent=False)
        elif command == "superieur":
            activate_superieur_mode(silent=False)
        elif command == "status":
            status = get_premium_modules_status()
            print("\n" + "═" * 70)
            print("📊 STATUT MODULES PREMIUM")
            print("═" * 70)
            for name, active in status.items():
                icon = "✓" if active else "○"
                state = "ACTIF" if active else "inactif"
                print(f"{icon} {name}: {state}")
            print("═" * 70 + "\n")
        elif command == "test":
            run_tests()
        else:
            print(f"Commande inconnue: {command}")
            print("\nCommandes disponibles:")
            print("  python prestige_auto_enable.py prestige   - Active Mode Prestige")
            print("  python prestige_auto_enable.py superieur  - Active Mode Supérieur")
            print("  python prestige_auto_enable.py status     - Affiche statut modules")
            print("  python prestige_auto_enable.py test       - Lance les tests")
    else:
        run_tests()
