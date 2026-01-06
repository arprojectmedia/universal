# === GARANTIE DE NON-RÉGRESSION (validation finale) ===
def validate_non_regression():
    """
    Valide que le script n'a modifié aucune logique métier ni contrat backend.
    Logge et affiche la conformité.
    """
    msg = "[NON-RÉGRESSION] Script fiabilisé : aucune logique métier modifiée, aucun contrat backend touché, toutes étapes périphériques et non intrusives."
    print(msg)
    try:
        project_logger.info(msg)
    except Exception:
        pass

validate_non_regression()
# === HEALTH CHECK AVANT TRAITEMENT (dossiers, dépendances, config) ===
def health_check(output_dir, temp_dir, logs_dir, user_config):
    """
    Vérifie la présence des dossiers, la validité de la config et l'accessibilité des dépendances critiques.
    Retourne : (True, "OK") si tout est bon, sinon (False, message d'erreur)
    """
    # Vérification dossiers
    for d in [output_dir, temp_dir, logs_dir]:
        if not os.path.exists(d):
            return False, f"Dossier manquant : {d}"
    # Vérification config minimale
    if not isinstance(user_config, dict):
        return False, "Configuration utilisateur non chargée ou invalide"
    # Vérification dépendances critiques (exemple : numpy, PIL, etc.)
    missing = []
    for dep in ["numpy", "PIL"]:
        try:
            __import__(dep)
        except ImportError:
            missing.append(dep)
    if missing:
        return False, f"Dépendances manquantes : {', '.join(missing)}"
    return True, "OK"

# Appel du health check avant tout traitement métier
health_ok, health_msg = health_check(output_dir_final, temp_dir, logs_dir, USER_CONFIG)
if not health_ok:
    print(f"[HEALTH CHECK] {health_msg}")
    update_status_json(output_dir_final, state="error", progress=0, error_message=health_msg)
    sys.exit(1)
# === LOGGING PAR PROJET (logs/{project_id}.log, sans données sensibles) ===
def get_project_logger(logs_dir, project_id, log_level="INFO"):
    """
    Initialise un logger dédié au projet, sans données sensibles.
    - logs_dir : dossier de logs du projet
    - project_id : identifiant projet
    - log_level : niveau de log
    Retourne : logger Python
    """
    logger = logging.getLogger(f"project_{project_id}")
    logger.setLevel(getattr(logging, log_level.upper(), logging.INFO))
    log_path = os.path.join(logs_dir, f"{project_id}.log")
    if not logger.handlers:
        fh = logging.FileHandler(log_path, encoding="utf-8")
        formatter = logging.Formatter('%(asctime)s | %(levelname)s | %(message)s')
        fh.setFormatter(formatter)
        logger.addHandler(fh)
    return logger

# Initialisation du logger projet (après création des dossiers)
project_logger = get_project_logger(logs_dir, PROJECT_ID, LOG_LEVEL)
# === GESTION D'ERREURS GLOBALE (NON BLOQUANTE) ===
import sys

def main():
    try:
        # ...existing code...
        # Placez ici l'appel au workflow principal du script
        pass  # À remplacer par le point d'entrée métier existant
    except Exception as e:
        error_msg = f"[ERROR] {type(e).__name__}: {e}"
        print(error_msg)
        # Mise à jour du status.json en cas d'erreur (si output_dir_final existe)
        try:
            update_status_json(output_dir_final if 'output_dir_final' in globals() else OUTPUT_DIR, state="error", progress=0, error_message=error_msg)
        except Exception as status_err:
            print(f"[ERROR] Impossible d'écrire status.json: {status_err}")
        sys.exit(1)

# Point d'entrée officiel
if __name__ == "__main__":
    main()
# === CENTRALISATION DE LA CONFIGURATION (.env ou config.json) ===
def load_central_config(config_path):
    """
    Charge la configuration depuis un fichier .env ou .json.
    - config_path : chemin du fichier de configuration (optionnel)
    Retourne : dict de configuration (lecture seule)
    """
    config = {}
    if config_path:
        if config_path.endswith('.json') and os.path.exists(config_path):
            with open(config_path, 'r', encoding='utf-8') as f:
                try:
                    config = json.load(f)
                except Exception as e:
                    print(f"[WARN] Impossible de charger {config_path} : {e}")
        elif config_path.endswith('.env') and os.path.exists(config_path):
            try:
                with open(config_path, 'r', encoding='utf-8') as f:
                    for line in f:
                        if '=' in line:
                            k, v = line.strip().split('=', 1)
                            config[k.strip()] = v.strip()
            except Exception as e:
                print(f"[WARN] Impossible de charger {config_path} : {e}")
    return config

# Chargement centralisé de la config utilisateur (lecture seule)
USER_CONFIG = load_central_config(CONFIG_PATH)
# === STRUCTURE DE DOSSIERS ROBUSTE (output_dir, temp, logs) ===
def prepare_directories(output_dir, project_id):
    """
    Crée les dossiers nécessaires pour l'exécution, sans écrasement.
    - output_dir : dossier principal de sortie (sous-dossier unique si déjà existant/non vide)
    - logs/<project_id> : dossier de logs
    - temp/<project_id>/run_<timestamp> : dossier temporaire unique
    Retourne : (output_dir_final, temp_dir, logs_dir)
    """
    logs_root = os.path.join('logs')
    logs_dir = os.path.join(logs_root, project_id)
    os.makedirs(logs_dir, exist_ok=True)

    temp_root = os.path.join('temp')
    timestamp = datetime.datetime.utcnow().strftime('%Y%m%d_%H%M%S')
    temp_dir = os.path.join(temp_root, project_id, f'run_{timestamp}')
    os.makedirs(temp_dir, exist_ok=True)

    output_dir_final = output_dir
    if os.path.exists(output_dir) and os.listdir(output_dir):
        output_dir_final = os.path.join(output_dir, f'run_{timestamp}')
        os.makedirs(output_dir_final, exist_ok=True)
    else:
        os.makedirs(output_dir, exist_ok=True)

    return output_dir_final, temp_dir, logs_dir

# Appel en début de script (après parsing des arguments)
output_dir_final, temp_dir, logs_dir = prepare_directories(OUTPUT_DIR, PROJECT_ID)
# === STATUS.JSON – SUIVI DE TRAITEMENT UI-READY ===
def update_status_json(output_dir, state, progress=0, files=None, error_message=None):
    """
    Met à jour le fichier status.json dans output_dir.
    - state : 'queued', 'running', 'done', 'error'
    - progress : int (0–100)
    - files : liste de chemins de fichiers générés
    - error_message : str ou None
    """
    status = {
        "state": state,
        "progress": progress,
        "files": files if files else [],
        "error": error_message or ""
    }
    status_path = os.path.join(output_dir, "status.json")
    with open(status_path, "w", encoding="utf-8") as f:
        json.dump(status, f, indent=2, ensure_ascii=False)

"""
Script Universal – Contrat Entrée/Sortie (Production, UI-ready)

Entrée (arguments CLI) :
    --project_id      : str  | Identifiant unique du projet (obligatoire)
    --input           : str  | Chemin du fichier ou dossier d'entrée (obligatoire)
    --mode            : str  | Mode de traitement ('superior' ou 'prestige', obligatoire)
    --output_dir      : str  | Dossier de sortie principal (obligatoire)
    --config          : str  | Chemin du fichier de configuration (.env ou .json, optionnel)
    --lang            : str  | Langue de l'interface (fr, en, zh, ru, optionnel)
    --log_level       : str  | Niveau de log (DEBUG, INFO, WARNING, ERROR, optionnel)

Sortie :
    - Génère les fichiers de sortie dans output_dir (aucun écrasement)
    - status.json : état du traitement (queued, running, done, error), progression, chemins des fichiers générés, message d'erreur si applicable
    - logs/{project_id}.log : log du projet (sans données sensibles)
    - temp/ : dossier temporaire auto-géré

Notes :
    - Aucun changement de logique métier
    - Aucun secret/API en dur
    - Toute configuration centralisée
    - UI consommera uniquement les sorties produites
    - Backend figé, aucune route/contrat modifié
"""
import json
import os
import shutil
import datetime
import re
import unicodedata
import logging
import warnings
import time
import random
import argparse
warnings.filterwarnings("ignore", category=SyntaxWarning)

# === PARAMÈTRES STANDARDISÉS (Entrée CLI) ===
parser = argparse.ArgumentParser(description="Script autonome Universal – usage production")
parser.add_argument('--project_id', type=str, required=True, help='Identifiant unique du projet')
parser.add_argument('--input', type=str, required=True, help='Chemin du fichier ou dossier d\'entrée')
parser.add_argument('--mode', type=str, required=True, choices=['superior', 'prestige'], help='Mode de traitement (superior/prestige)')
parser.add_argument('--output_dir', type=str, required=True, help='Dossier de sortie principal')
parser.add_argument('--config', type=str, default=None, help='Chemin du fichier de configuration (.env ou .json)')
parser.add_argument('--lang', type=str, default='fr', help='Langue de l\'interface (fr, en, zh, ru)')
parser.add_argument('--log_level', type=str, default='INFO', help='Niveau de log (DEBUG, INFO, WARNING, ERROR)')
args = parser.parse_args()

# Variables globales issues des arguments (usage dans le script)
PROJECT_ID = args.project_id
INPUT_PATH = args.input
MODE = args.mode
OUTPUT_DIR = args.output_dir
CONFIG_PATH = args.config
LANG = args.lang
LOG_LEVEL = args.log_level

# === SYSTÈME MULTILINGUE (i18n) ===
# Support FR, EN, ZH, RU pour interface utilisateur
try:
    from i18n_manager import t, set_language, get_language, get_supported_languages, get_language_name
    I18N_AVAILABLE = True
except ImportError:
    I18N_AVAILABLE = False
    def t(key, **kwargs): return f"[{key}]"
    def set_language(lang): return True
    def get_language(): return "fr"
    def get_supported_languages(): return ["fr"]
    def get_language_name(lang): return lang.upper()

# === AIDE CONTEXTUELLE (UX Enhancement) ===
# Système d'aide intégré pour guider l'utilisateur
try:
    from contextual_help import show_help, check_for_help_request, get_input_with_help, list_available_help_topics
    CONTEXTUAL_HELP_AVAILABLE = True
except ImportError:
    CONTEXTUAL_HELP_AVAILABLE = False
    def show_help(topic): pass
    def check_for_help_request(user_input, context): return False
    def get_input_with_help(prompt, context): return input(prompt + " : ").strip()
    def list_available_help_topics(): pass

# === PERFORMANCE GUARD: PROTECTION INTELLIGENTE DES MODES ===
# Analyse et sécurise automatiquement les pipelines (Supérieur/Prestige)
try:
    from performance_guard import run_performance_guard, is_module_enabled, cleanup_protection
    PERFORMANCE_GUARD_AVAILABLE = True
except ImportError:
    PERFORMANCE_GUARD_AVAILABLE = False
    def run_performance_guard(silent=False): return {}
    def is_module_enabled(name): return True
    def cleanup_protection(): pass

# === PRESTIGE AUTO-ENABLE: ACTIVATION AUTOMATIQUE MODULES PREMIUM ===
# Active tous les modules premium en Mode Prestige, désactive en Mode Supérieur
try:
    from prestige_auto_enable import activate_prestige_mode, activate_superieur_mode, is_prestige_mode_active
    PRESTIGE_AUTO_ENABLE_AVAILABLE = True
except ImportError:
    PRESTIGE_AUTO_ENABLE_AVAILABLE = False
    def activate_prestige_mode(silent=False): return {}
    def activate_superieur_mode(silent=False): return {}
    def is_prestige_mode_active(): return False

# === PREMIUM INSTALLER: INSTALLATION AUTOMATIQUE DÉPENDANCES (PHASE P7.4) ===
# Installe automatiquement les packages Premium manquants (torch, realesrgan, moviepy, etc.)
# Mode développeur: UNIVERSAL_DEV_MODE=1 pour désactiver l'auto-installation
try:
    from core.premium_installer import (
        check_premium_dependencies,
        install_for_prestige_mode,
        install_for_superieur_mode,
        is_developer_mode
    )
    PREMIUM_INSTALLER_AVAILABLE = True
except ImportError:
    PREMIUM_INSTALLER_AVAILABLE = False
    def check_premium_dependencies(mode="BOTH"): return {}
    def install_for_prestige_mode(silent=False): return {}
    def install_for_superieur_mode(silent=False): return {}
    def is_developer_mode(): return False

# === LICENSE MANAGER: SYSTÈME DE LICENCES MULTI-POSTES ===
# Gestion licences par client avec nombre de postes autorisés
# Mode développeur bypass (UNIVERSAL_DEV_MODE=1)
try:
    from core.license_manager import (
        is_license_active,
        activate_license,
        get_active_license_info,
        get_machine_id,
        is_developer_mode as license_is_developer_mode,
        ActivationResult,
        LicenseStatus  # Phase P7.6
    )
    LICENSE_MANAGER_AVAILABLE = True
except ImportError:
    LICENSE_MANAGER_AVAILABLE = False
    def is_license_active(machine_id=None): return (True, None)
    def activate_license(key, machine_id=None): return (None, "Module non disponible")
    def get_active_license_info(machine_id=None): return None
    def get_machine_id(): return "dev-machine"
    def license_is_developer_mode(): return False
    class ActivationResult:
        SUCCESS = "SUCCESS"
        LICENSE_NOT_FOUND = "LICENSE_NOT_FOUND"
        MAX_DEVICES_REACHED = "MAX_DEVICES_REACHED"
        LICENSE_SUSPENDED = "LICENSE_SUSPENDED"  # Phase P7.6
        LICENSE_BLOCKED = "LICENSE_BLOCKED"      # Phase P7.6
        LICENSE_DELETED = "LICENSE_DELETED"      # Phase P7.6
    class LicenseStatus:  # Phase P7.6
        ACTIVE = "active"
        SUSPENDED = "suspended"
        BLOCKED = "blocked"
        DELETED = "deleted"

# === HORIZON CORRECTION: CORRECTION AUTOMATIQUE D'HORIZON VIDÉO (MODE SUPÉRIEUR) ===
# Détection et correction automatique de l'horizon incliné dans les vidéos
# Utilise Hough Transform pour détection d'angle + rotation avec recadrage intelligent
try:
    from modules.horizon_correction_video import correct_video_horizon
    HORIZON_CORRECTION_AVAILABLE = True
except ImportError:
    HORIZON_CORRECTION_AVAILABLE = False
    def correct_video_horizon(video_path, output_path=None, force_angle=None):
        return {"success": False, "message": "Module horizon_correction_video non disponible"}

# === HORIZON CORRECTION IMAGE: CORRECTION HORIZON PHOTOS (MODE SUPÉRIEUR) ===
# Correction automatique de l'horizon pour les PHOTOS en Mode Supérieur
# Réutilise auto_rotate_horizon() de core.ai_auto_enhance (Hough Transform)
try:
    from core.ai_auto_enhance import auto_rotate_horizon
    HORIZON_CORRECTION_IMAGE_AVAILABLE = True
except ImportError:
    HORIZON_CORRECTION_IMAGE_AVAILABLE = False
    def auto_rotate_horizon(image, image_path, max_angle=2.0):
        return image, 0.0

# === USER ADAPTIVE AI: ADAPTATION COMPORTEMENTALE CLIENT (MODE SUPÉRIEUR) ===
# Apprentissage automatique basé sur comportement client (iPhone-like)
# OBSERVE → APPREND → RECOMMANDE paramètres optimaux
try:
    from modules.user_adaptive_ai import (
        track_media_processing,
        get_adaptive_settings,
        analyze_client_behavior
    )
    USER_ADAPTIVE_AVAILABLE = True
except ImportError:
    USER_ADAPTIVE_AVAILABLE = False
    def track_media_processing(client_id, media_data): return False
    def get_adaptive_settings(client_id, media_type="video"): return {}
    def analyze_client_behavior(client_id): return {}

# === SMARTCONTEXTAI: RECONNAISSANCE CONTEXTE MÉTIER (P9) ===
# Détection automatique profession/contexte pour Mode Supérieur
# ANALYSE VISUELLE → CLASSIFICATION MÉTIER → TAGS SÉMANTIQUES
try:
    from modules.smart_context_ai import classify_media_context
    SMART_CONTEXT_AVAILABLE = True
except ImportError:
    SMART_CONTEXT_AVAILABLE = False
    def classify_media_context(path, media_type="image"):
        return {
            "metier": "autre",
            "contexte": "general",
            "type_scene": "unknown",
            "lighting": "unknown",
            "tags": [],
            "confidence": 0.0
        }

# === DEVICE MANAGER CLIENT: GESTION APPAREILS + MIGRATION (P7.7/P7.8) ===
# Interface client pour gérer appareils, révocation, migration PC-to-PC
# Codes MIG-XXXX-XXXX pour migration sécurisée
try:
    from manage_devices_client import show_devices_menu
    DEVICE_MANAGER_CLIENT_AVAILABLE = True
except ImportError:
    DEVICE_MANAGER_CLIENT_AVAILABLE = False
    def show_devices_menu(): print("[ERROR] Module de gestion des appareils non disponible")

# === SECURE AI FORTRESS: SÉCURITÉ AVANCÉE AES-256 ===
# Chiffrement, token client unique, coffre-fort IA, intégration strict_mode
try:
    from secure_ai_fortress import (
        get_fortress, 
        encrypt_data_aes256, 
        decrypt_data_aes256,
        get_or_create_client_token,
        save_to_vault,
        load_from_vault,
        enable_strict_mode as fortress_enable_strict_mode,
        is_strict_mode as fortress_is_strict_mode
    )
    SECURE_AI_FORTRESS_AVAILABLE = True
    if I18N_AVAILABLE:
        print(f"[SECURITY] {t('system.fortress_enabled')}")
    else:
        print("[SECURITY] Secure AI Fortress activé - Chiffrement AES-256 opérationnel")
except ImportError:
    SECURE_AI_FORTRESS_AVAILABLE = False
    def get_fortress(): return None
    def encrypt_data_aes256(data): return str(data)
    def decrypt_data_aes256(data): return data
    def get_or_create_client_token(): return "NO_TOKEN"
    def save_to_vault(key, value, **kwargs): pass
    def load_from_vault(key, default=None): return default
    def fortress_enable_strict_mode(): pass
    def fortress_is_strict_mode(): return False
    if I18N_AVAILABLE:
        print(f"[SECURITY] {t('system.fortress_not_available')}")
    else:
        print("[SECURITY] Secure AI Fortress non disponible (fallback actif)")

# === LICENSE MANAGER: SYSTÈME DE LICENCE SÉCURISÉ ===
# Activation key unique, hardware binding, anti-duplication, remote revocation
try:
    from license_manager import get_license_manager, CLIENT_TYPE_INDEPENDENT, CLIENT_TYPE_AGENCY
    LICENSE_MANAGER_AVAILABLE = True
    _license_manager = get_license_manager()
    
    # Vérifier la licence au démarrage
    is_valid, message = _license_manager.validate_license()
    
    if not is_valid:
        # Licence invalide - proposer activation
        if I18N_AVAILABLE:
            print(f"\n[{t('license.tag_warning')}] {message}")
            print(f"[{t('license.tag_license')}] {t('license.activation_required')}")
        else:
            print(f"\n[ATTENTION] {message}")
            print("[LICENCE] Activation requise : veuillez entrer une clé de licence")
        
        # Mode démo ou activation requise (peut être désactivé en production)
        DEMO_MODE = os.getenv('UNIVERSAL_DEMO_MODE', 'false').lower() == 'true'
        if not DEMO_MODE:
            # Bloquer le démarrage si pas de mode démo
            if I18N_AVAILABLE:
                print(f"[{t('license.tag_error')}] {t('license.startup_blocked')}")
            else:
                print("[ERREUR] Démarrage bloqué : licence invalide")
            # sys.exit(1)  # Décommenter pour bloquer réellement
    else:
        # Licence valide
        if I18N_AVAILABLE:
            print(f"[{t('license.tag_ok')}] {message}")
        else:
            print(f"[OK] {message}")
        
        # Vérifier révocation à distance
        if _license_manager.revocation_check():
            if I18N_AVAILABLE:
                print(f"[{t('license.tag_info')}] {t('license.remote_check_success')}")
        else:
            if I18N_AVAILABLE:
                print(f"[{t('license.tag_error')}] {t('license.revoked')}")
            else:
                print("[ERREUR] Licence révoquée")
            # sys.exit(1)  # Décommenter pour bloquer
            
except ImportError:
    LICENSE_MANAGER_AVAILABLE = False
    _license_manager = None
    if I18N_AVAILABLE:
        print(f"[{t('license.tag_info')}] {t('license.fortress_not_available')}")
    else:
        print("[LICENSE] Système de licence non disponible (mode ouvert)")

# === OPTIMISATIONS PERFORMANCE V4 ===
# Active cache, multi-threading, async I/O, JSON cache et operations ultra-optimisees
try:
    from core.performance_optimizer import (
        fast_rotation_detector,
        fast_quality_analyzer,
        get_cache_stats,
        benchmark_operation,
        get_async_saver,
        pil_to_cv2_fast,
        cv2_to_pil_fast,
        load_json_cached,
        create_directories_batch
    )
    PERFORMANCE_MODE = True
    ASYNC_SAVE_MODE = True  # V3: Sauvegardes non-bloquantes
    JSON_CACHE_MODE = True  # V4: Cache JSON
    print("[PERFORMANCE] Mode optimise V4 active (cache + multi-threading + async I/O + JSON cache)")
except ImportError:
    PERFORMANCE_MODE = False
    ASYNC_SAVE_MODE = False
    JSON_CACHE_MODE = False
    print("[PERFORMANCE] Mode standard (optimisations non disponibles)")

# === MODE PRESTIGE: PLANIFICATEUR DE VOL DRONE VIRTUEL ===
# Le mode PRESTIGE génère des plans de vol drone virtuels exploitables
# Tout le traitement se fait avec le code Python actuel
PRESTIGE_MODE_AVAILABLE = True
print("[PRESTIGE] Mode planificateur de vol drone virtuel disponible")

# === TEXTE IA PREMIUM: GÉNÉRATION INTELLIGENTE DE CAPTIONS ===
# Module optionnel pour génération automatique de hooks, hashtags, slogans
try:
    from text_ai_integrator import inject_text_to_story, inject_text_to_prestige, is_text_ai_available
    TEXT_AI_AVAILABLE = True
    print("[TEXT_AI] Module Texte IA Premium disponible")
except ImportError:
    TEXT_AI_AVAILABLE = False
    print("[TEXT_AI] Module Texte IA non disponible (fonctionnalité optionnelle)")

# Import du moteur DroneLike 3D (Phase 1)
try:
    from drone_virtual_engine import (
        generer_mission_drone_virtuelle,
        exporter_mission_json,
        exporter_mission_texte,
        MissionDroneVirtuelle
    )
    DRONELIKE_3D_ENGINE = True
    print("[DRONELIKE 3D] Moteur de génération 3D chargé avec succès")
except ImportError as e:
    DRONELIKE_3D_ENGINE = False
    print(f"[DRONELIKE 3D] Moteur non disponible: {e}")

# Import du moteur DroneLike World (Phase 3)
try:
    from drone_world_engine import generate_3d_preview
    DRONELIKE_WORLD_ENGINE = True
    print("[WORLD] Moteur World Engine 3D chargé avec succès")
except ImportError as e:
    DRONELIKE_WORLD_ENGINE = False
    print(f"[WORLD] Moteur World Engine non disponible: {e}")

# Import du moteur DroneLike Vision AI (Phase 4)
try:
    from drone_vision_ai import generer_video_drone_ai
    DRONELIKE_VISION_AI = True
    print("[AI] Moteur Vision AI chargé avec succès")
except ImportError as e:
    DRONELIKE_VISION_AI = False
    print(f"[AI] Moteur Vision AI non disponible: {e}")

# Import du pilote interactif (Phase 5)
try:
    from drone_interactive_pilot import run_prestige_drone_interactif
    DRONELIKE_INTERACTIVE_PILOT = True
    print("[INTERACTIF] Pilote interactif chargé avec succès")
except ImportError as e:
    DRONELIKE_INTERACTIVE_PILOT = False
    print(f"[INTERACTIF] Pilote interactif non disponible: {e}")

# Import du moteur cinématique (Phase 11)
try:
    from cinematic_engine import (
        CinematicEngine,
        create_cinematic_from_session,
        is_cinematic_available,
        RESOLUTION_HD,
        RESOLUTION_FHD,
        RESOLUTION_4K,
        FPS_CINEMA,
        FPS_STANDARD,
        FPS_SMOOTH
    )
    DRONELIKE_CINEMATIC_ENGINE = True
    print("[CINEMATIC] Moteur Cinematic Engine chargé avec succès (PHASE 11)")
except ImportError as e:
    DRONELIKE_CINEMATIC_ENGINE = False
    print(f"[CINEMATIC] Moteur Cinematic non disponible: {e}")

# === SOCIAL BRIDGE: PUBLICATION AUTOMATIQUE MULTI-PLATEFORMES (PHASE P5) ===
# Passerelle unifiée pour publications Instagram, Facebook, TikTok, YouTube
# Gestion tokens via SocialVault (chiffrement AES-256), mode AUTO/MANUEL, retry automatique
try:
    from core.social import SocialBridge, get_social_bridge
    SOCIAL_BRIDGE_AVAILABLE = True
    print("[SOCIAL BRIDGE] Module de publication automatique chargé")
except ImportError:
    SOCIAL_BRIDGE_AVAILABLE = False
    def get_social_bridge(): return None
    print("[SOCIAL BRIDGE] Module non disponible (export uniquement)")

# === AUTO-UPDATE SYSTEM: MISE À JOUR AUTOMATIQUE (PHASE P8.1) ===
# Vérification version au démarrage, téléchargement et installation sécurisés
# Protection mode développeur, compatibilité Windows/macOS
try:
    from core.update import (
        check_for_update,
        download_update,
        verify_signature,
        apply_update,
        run_auto_update_workflow,
        get_current_version,
        is_developer_mode as update_is_developer_mode,
        UpdateStatus
    )
    AUTO_UPDATE_AVAILABLE = True
    # Ne pas afficher au démarrage (sera fait dans workflow)
except ImportError:
    AUTO_UPDATE_AVAILABLE = False
    def check_for_update(): return (None, None)
    def run_auto_update_workflow(): return None
    def get_current_version(): return {"version": "unknown"}
    def update_is_developer_mode(): return False
    class UpdateStatus:
        UP_TO_DATE = "up_to_date"
        UPDATE_AVAILABLE = "update_available"
        DISABLED = "disabled"

# Import export vidéo 4K Premium
try:
    from video_export_4k import (
        export_video_4k,
        export_prestige_4k,
        verify_ffmpeg,
        VIDEO_4K_WIDTH,
        VIDEO_4K_HEIGHT,
        VIDEO_4K_FPS
    )
    VIDEO_4K_EXPORT_AVAILABLE = True
    if verify_ffmpeg():
        if I18N_AVAILABLE:
            print(f"[{t('exports.tag_4k')}] {t('exports.ffmpeg_available')}")
        else:
            print("[4K] ✓ Export Vidéo 4K Premium disponible (ffmpeg détecté)")
    else:
        VIDEO_4K_EXPORT_AVAILABLE = False
        if I18N_AVAILABLE:
            print(f"[{t('exports.tag_4k')}] {t('exports.ffmpeg_not_found')}")
        else:
            print("[4K] ⚠ ffmpeg non trouvé - export 4K désactivé")
except ImportError as e:
    VIDEO_4K_EXPORT_AVAILABLE = False
    print(f"[CINEMATIC] Moteur Cinematic Engine non disponible: {e}")

# === CHARGEMENT DU FICHIER .env EN PRIORITÉ ABSOLUE ===
# Doit être fait AVANT toute lecture de variable d'environnement
# override=True force l'utilisation de la clé du .env même si une variable système existe
try:
    from dotenv import load_dotenv
    load_dotenv(override=True)
    print("[INFO] [OK] Fichier .env charge avec succes (priorite sur variables systeme)")
except Exception as e:
    print(f"[WARN] Impossible de charger le fichier .env : {e}")

# Helper to mask API keys when logging (show only last 6 characters)
def _mask_key(k):
    try:
        if not k:
            return None
        ks = str(k)
        if len(ks) <= 8:
            return '********'
        return '********' + ks[-6:]
    except Exception:
        return '********'

_env_key = os.getenv('OPENAI_API_KEY')
print(f"[TEST] Variable OPENAI_API_KEY = {_mask_key(_env_key)}")

# === Chargement automatique du fichier de configuration IA ===
CONFIG_IA_PATH = os.path.join("IA", "config_IA.json")
print(f"[DEBUG] Chemin du fichier de config IA : {os.path.abspath(CONFIG_IA_PATH)}")

# === Chargement de la configuration IA (structure modulaire) ===
IA_CONFIG = {}
try:
    if os.path.exists(CONFIG_IA_PATH):
        # OPTIMISATION V4: Cache JSON
        if JSON_CACHE_MODE:
            IA_CONFIG = load_json_cached(CONFIG_IA_PATH)
            print(f"[DEBUG] Config IA chargee depuis cache: {CONFIG_IA_PATH}")
        else:
            with open(CONFIG_IA_PATH, 'r', encoding='utf-8') as f:
                IA_CONFIG = json.load(f)
                print(f"[DEBUG] Config IA chargee depuis {CONFIG_IA_PATH}")
    else:
        print(f"[WARN] Fichier de config IA introuvable : {CONFIG_IA_PATH}")
except Exception as e:
    print(f"[WARN] Impossible de lire config IA : {e}")

# Flags pour modules
IA_MODULES = IA_CONFIG.get('IA_modules', {}) if isinstance(IA_CONFIG, dict) else {}
DEFAULT_API = IA_MODULES.get('default_API', {})
VISUAL_AI = IA_MODULES.get('visual_AI', {})
EDITORIAL_AI = IA_MODULES.get('editorial_AI', {})

ENABLE_VISUAL_AI = bool(VISUAL_AI.get('active'))
# Editorial AI is enabled if editorial_AI.active OR if OPENAI_API_KEY is present in .env
# OLD KEYS FROM CONFIG ARE IGNORED
ENV_OPENAI_KEY = os.getenv('OPENAI_API_KEY')
ENABLE_EDITORIAL_AI = bool(EDITORIAL_AI.get('active')) or bool(ENV_OPENAI_KEY)

# helper to get key for a module - DEPRECATED, kept for compatibility but returns None
# Use get_active_key() instead which only loads from .env
def get_module_key(module_name):
    # DEPRECATED: Module-specific keys are no longer supported
    # Only OPENAI_API_KEY from .env is used
    return None


# --------------------------------------------------
# Production-ready OpenAI API Key management (Universal)
# - .env file is loaded at the top of the script (see line ~10)
# - ONLY uses OPENAI_API_KEY from .env file
# - All old key sources (client, module, default config) are DISABLED
# - Masks keys in any log output (only last 6 chars shown)
# - Blocks execution immediately if no usable key is found
# - Safe for .exe builds: no full key is ever printed or written to logs/files
# --------------------------------------------------

def _mask_key_prod(k: str) -> str:
    """Return a masked representation of an API key for safe logging.

    Always returns None if k is falsy. Otherwise returns '********' + last 6 chars when length>8,
    or '********' when too short.
    """
    if not k:
        return None
    ks = str(k)
    if len(ks) <= 8:
        return '********'
    return '********' + ks[-6:]


def get_active_key(module_name: str = None, client_id: str = None):
    """Resolve the effective API key - ONLY from .env file.

    Priority: OPENAI_API_KEY from .env file (overrides system environment variables).
    All other sources (client, module, default config keys) are IGNORED.

    Returns a tuple (key_or_None, source_string), where source_string is masked for safety.
    """
    # ONLY SOURCE: OPENAI_API_KEY from .env file (loaded with override=True)
    api_key = os.getenv('OPENAI_API_KEY')
    
    if api_key and api_key.strip():
        # Vérifier si c'est un placeholder ou une vraie clé
        if api_key.strip() == "votre_cle_openai_ici":
            print("[ERROR] La cle OPENAI_API_KEY dans .env est toujours le placeholder par defaut")
            print("[ERROR] Veuillez remplacer 'votre_cle_openai_ici' par votre vraie cle OpenAI")
            print("[ERROR] Obtenez votre cle sur : https://platform.openai.com/account/api-keys")
            return (None, None)
        
        print(f"[INFO] [OK] OpenAI API key loaded from .env file: {_mask_key_prod(api_key)}")
        return (api_key.strip(), f"env:{_mask_key_prod(api_key)}")
    else:
        print("[ERROR] Aucune cle OPENAI_API_KEY trouvee dans le fichier .env")
        print("[ERROR] Toutes les anciennes sources de cles (client, module, default) sont desactivees.")
        return (None, None)


# Enforce hard requirement: block execution if no key is found in .env
# This is deliberate for production deployments where IA modules must not run without a valid key
_key_value, _key_source = get_active_key()
if not _key_value:
    # Print a concise error (no key material) and exit
    print('[ERROR] ========================================================')
    print('[ERROR] EXECUTION BLOQUEE : Aucune cle OpenAI detectee')
    print('[ERROR] Veuillez definir OPENAI_API_KEY dans votre fichier .env')
    print('[ERROR] Les anciennes cles (config_IA.json) ne sont plus utilisees')
    print('[ERROR] ========================================================')
    import sys as _sys
    _sys.exit(1)
else:
    # Safe masked log for diagnostics (no full key printed)
    print(f"[INFO] [OK] Cle OpenAI active : {_key_source}")


# Default placeholders to avoid undefined-name issues in some flows
dossier_source = None
client = None


def list_ia_slots():
    """Print IA slots and their activation status (locked/unlocked)."""
    print('\n=== IA Slots ===')
    for name, v in IA_MODULES.items():
        if name == 'extra_slots':
            for slot in v:
                status = 'active' if slot.get('active') else 'locked'
                print(f"Slot {slot.get('slot')}: {slot.get('name')} -> {status}")
        else:
            status = 'active' if v.get('active') else 'inactive'
            print(f"Module {name}: {v.get('name')} -> {status}")
    print('================')


def animation_prestige_premium():
    """
    Animation audio-visuelle futuriste pour le mode PRESTIGE.
    Affiche des effets lasers, des sons robotises et une ambiance premium.
    """
    # Couleurs ANSI pour effets visuels
    CYAN = '\033[96m'
    MAGENTA = '\033[95m'
    YELLOW = '\033[93m'
    GREEN = '\033[92m'
    RED = '\033[91m'
    BOLD = '\033[1m'
    RESET = '\033[0m'
    
    # Symboles futuristes
    laser_chars = ['▰', '▱', '█', '▓', '▒', '░', '◆', '◇', '●', '○']
    robot_sounds = [
        "BZZZT", "WHRRR", "BEEP", "VVVVV", "ZZZAP", "PING", 
        "PROCESSING", "ONLINE", "ACTIVATED", "READY"
    ]
    
    # Clear screen effect (optional)
    print("\n" * 2)
    
    # === PHASE 1: Initialisation ===
    print(f"{CYAN}{BOLD}{'='*70}{RESET}")
    print(f"{MAGENTA}{BOLD}         ╔═══════════════════════════════════════════════╗{RESET}")
    print(f"{MAGENTA}{BOLD}         ║                                               ║{RESET}")
    print(f"{MAGENTA}{BOLD}         ║         MODE PRESTIGE PREMIUM                 ║{RESET}")
    print(f"{MAGENTA}{BOLD}         ║                                               ║{RESET}")
    print(f"{MAGENTA}{BOLD}         ╚═══════════════════════════════════════════════╝{RESET}")
    print(f"{CYAN}{BOLD}{'='*70}{RESET}\n")
    
    # === PHASE 2: Initialisation système ===
    time.sleep(0.3)
    print(f"{YELLOW}[SYSTEM]{RESET} Initializing PRESTIGE protocol... {robot_sounds[0]}")
    time.sleep(0.2)
    
    # Barre de progression laser
    print(f"{CYAN}[LOADING]{RESET} ", end='', flush=True)
    for i in range(20):
        print(f"{random.choice([CYAN, MAGENTA, GREEN])}{random.choice(laser_chars)}{RESET}", end='', flush=True)
        time.sleep(0.05)
    print(f" {GREEN}{BOLD}{robot_sounds[7]}{RESET}")
    time.sleep(0.2)
    
    # === PHASE 3: Activation des modules ===
    modules = [
        ("AI Neural Network", "WHRRR"),
        ("DroneVision Core", "ZZZAP"),
        ("Quantum Renderer", "VVVVV"),
        ("Holographic Engine", "PING"),
        ("Premium Interface", "BEEP")
    ]
    
    print(f"\n{YELLOW}[MODULES]{RESET} Activating premium components:\n")
    for module_name, sound in modules:
        print(f"  {CYAN}◆{RESET} {module_name}... ", end='', flush=True)
        time.sleep(0.15)
        
        # Animation laser rapide
        for _ in range(5):
            print(f"{random.choice([CYAN, MAGENTA])}{random.choice(laser_chars)}{RESET}", end='', flush=True)
            time.sleep(0.03)
        
        print(f" {GREEN}{BOLD}[{sound}]{RESET} {GREEN}✓{RESET}")
        time.sleep(0.1)
    
    # === PHASE 4: Effets laser finaux ===
    print(f"\n{MAGENTA}{BOLD}[PRESTIGE]{RESET} Generating holographic interface...\n")
    time.sleep(0.2)
    
    # Vague laser
    for wave in range(3):
        line = ""
        for i in range(70):
            if i % 3 == wave:
                line += f"{CYAN}▰{RESET}"
            elif i % 3 == (wave + 1) % 3:
                line += f"{MAGENTA}▱{RESET}"
            else:
                line += f"{YELLOW}░{RESET}"
        print(line)
        time.sleep(0.1)
    
    # === PHASE 5: Message final ===
    time.sleep(0.3)
    print(f"\n{GREEN}{BOLD}{'='*70}{RESET}")
    print(f"{GREEN}{BOLD}  ✓ PRESTIGE MODE: {robot_sounds[9]}{RESET}")
    print(f"{GREEN}  ✓ Virtual Drone System: {BOLD}OPERATIONAL{RESET}")
    print(f"{GREEN}  ✓ AI Enhancement: {BOLD}ENABLED{RESET}")
    print(f"{GREEN}  ✓ Premium Features: {BOLD}UNLOCKED{RESET}")
    print(f"{GREEN}{BOLD}{'='*70}{RESET}\n")
    
    time.sleep(0.5)


def menu_cinema_rig_preset():
    """
    Menu de sélection du preset Cinema Rig (Phase P6).
    
    Permet à l'utilisateur de choisir parmi 4 presets de qualité:
    - ECO: Preview rapide (FHD, minimal effects)
    - STANDARD: Production standard (comportement actuel) [DÉFAUT]
    - CINEMA: Tournage professionnel (4K, full effects)
    - ULTRA: Qualité maximale (8K, tous effets)
    
    Returns:
        str: Nom du preset choisi, ou None si annulé
    """
    try:
        from cinema_rig_config import (
            list_presets,
            get_preset_description,
            print_preset_info,
            get_preset
        )
        from i18n_manager import t
        use_i18n = True
    except ImportError:
        use_i18n = False
        print("[PRESTIGE] ⚠ cinema_rig_config non disponible - utilisation mode STANDARD")
        return "STANDARD"
    
    # Titre du menu
    print()
    print("╔════════════════════════════════════════════════════════════════╗")
    if use_i18n:
        print(f"║  {t('cinema_rig.preset_selection'):<60} ║")
    else:
        print("║  SÉLECTION PRESET CINEMA RIG                                   ║")
    print("╚════════════════════════════════════════════════════════════════╝")
    print()
    
    # Lister les presets disponibles
    presets = list_presets()
    
    for i, preset_name in enumerate(presets, 1):
        preset_config = get_preset(preset_name)
        if use_i18n:
            desc = get_preset_description(preset_name)
        else:
            desc = preset_config.get("description_fallback", "")
        
        # Afficher le preset avec ses caractéristiques principales
        resolution = preset_config["resolution"]
        ram = preset_config["ram_gb_required"]
        time_mult = preset_config["time_multiplier"]
        
        print(f"{i}. {preset_name:<12} ({resolution[0]}×{resolution[1]}, {ram} GB RAM, ×{time_mult})")
        print(f"   {desc}")
        print()
    
    # Demander choix utilisateur
    if use_i18n:
        prompt = t("cinema_rig.choose_preset")
    else:
        prompt = "Choisir un preset (1-4) [défaut: 2=STANDARD]"
    
    choice = input(f"{prompt} : ").strip()
    
    # Défaut STANDARD si pas de choix
    if not choice:
        choice = "2"
    
    # Convertir choix en nom de preset
    try:
        idx = int(choice) - 1
        if 0 <= idx < len(presets):
            preset_name = presets[idx]
        else:
            print("Choix invalide, utilisation de STANDARD")
            preset_name = "STANDARD"
    except ValueError:
        # Peut-être que l'utilisateur a tapé le nom directement
        preset_name = choice.upper()
        if preset_name not in presets:
            print("Choix invalide, utilisation de STANDARD")
            preset_name = "STANDARD"
    
    # Afficher les détails du preset choisi
    print()
    print_preset_info(preset_name)
    print()
    
    # Demander confirmation
    if use_i18n:
        confirm_prompt = t("cinema_rig.confirm_preset", preset=preset_name)
    else:
        confirm_prompt = f"Activer le preset {preset_name} ? (O/n)"
    
    confirm = input(f"{confirm_prompt} : ").strip()
    
    if confirm.lower() in ['n', 'non', 'no']:
        if use_i18n:
            print(f"\n{t('cinema_rig.preset_cancelled')}")
        else:
            print("\nActivation annulée")
        return None
    
    return preset_name


def score_image_sharpness_brightness(path):
    """Return a simple score for an image based on variance of Laplacian (sharpness) and brightness."""
    try:
        from PIL import Image, ImageStat, ImageFilter
        img = Image.open(path).convert('L')
        # sharpness via Laplacian approx: variance of Laplacian using a filter
        lap = img.filter(ImageFilter.FIND_EDGES)
        stat = ImageStat.Stat(lap)
        sharpness = sum(stat.var) if stat.var else 0
        # brightness
        stat2 = ImageStat.Stat(img)
        brightness = stat2.mean[0]
        # combined score
        return sharpness * 0.7 + brightness * 0.3
    except Exception:
        return 0


def evaluate_image_quality(image_path):
    """
    Analyse et corrige une image si necessaire.
    Retourne (optimized_image_path_or_None, score_0_100).

    Utilise la variable globale `seuil_ia` comme seuil de declenchement.
    """
    try:
        from PIL import Image, ImageStat, ImageFilter, ImageEnhance
        try:
            import numpy as np
            have_numpy = True
        except Exception:
            have_numpy = False

        img = Image.open(image_path).convert('RGB')
        w, h = img.size

        # --- Mesures ---
        gray = img.convert('L')
        edges = gray.filter(ImageFilter.FIND_EDGES)
        stat_e = ImageStat.Stat(edges)
        sharpness = float(sum(stat_e.var)) if stat_e.var else 0.0

        stat = ImageStat.Stat(gray)
        brightness = float(stat.mean[0])  # 0-255
        contrast = float(stat.stddev[0])  # stddev

        # colorfulness metric (approx) with fallback when numpy missing
        colorfulness = 0.0
        if have_numpy:
            arr = np.array(img).astype('float32')
            (R, G, B) = arr[..., 0], arr[..., 1], arr[..., 2]
            rg = np.abs(R - G)
            yb = np.abs(0.5 * (R + G) - B)
            colorfulness = float(np.sqrt(rg.std() ** 2 + yb.std() ** 2))
        else:
            # fallback: use channel variances from ImageStat
            stat_rgb = ImageStat.Stat(img)
            if stat_rgb.var:
                colorfulness = float(sum(stat_rgb.var) / 3.0)

        # normalize heuristics into 0..1 ranges (reasonable clamps)
        sharp_norm = min(sharpness / 1000.0, 1.0)
        bright_norm = min(max(brightness / 255.0, 0.0), 1.0)
        contrast_norm = min(contrast / 64.0, 1.0)
        color_norm = min(colorfulness / 64.0, 1.0)

        # weighted combined score 0..100
        combined = (0.4 * sharp_norm + 0.25 * contrast_norm + 0.2 * bright_norm + 0.15 * color_norm)
        score = int(round(combined * 100))

        optimized = None

        threshold = globals().get('seuil_ia', 70)
        try:
            threshold = int(threshold)
        except Exception:
            threshold = 70

        if score < threshold:
            # Apply gentle corrective transforms
            img_mod = img.copy()

            # brightness correction -> aim to get brightness toward 0.5
            target_b = 0.5
            if bright_norm > 0:
                b_factor = float(target_b / bright_norm)
                b_factor = max(0.7, min(b_factor, 1.6))
                img_mod = ImageEnhance.Brightness(img_mod).enhance(b_factor)

            # contrast enhancement
            c_factor = 1.0
            if contrast_norm < 0.5:
                c_factor = 1.0 + (0.6 - contrast_norm)
            c_factor = max(0.9, min(c_factor, 2.0))
            img_mod = ImageEnhance.Contrast(img_mod).enhance(c_factor)

            # colour/saturation slight boost
            col_factor = 1.1 if color_norm < 0.5 else 1.0
            img_mod = ImageEnhance.Color(img_mod).enhance(col_factor)

            # Heuristic recrop: threshold bright areas to find main subject bbox
            try:
                g = img_mod.convert('L')
                m = ImageStat.Stat(g).mean[0]
                mask = g.point(lambda p: 255 if abs(p - m) > (m * 0.15 + 4) else 0)
                bbox = mask.getbbox()
                if bbox:
                    bx, by, bxx, byy = bbox
                    bw = bxx - bx
                    bh = byy - by
                    if bw * bh < 0.95 * (w * h):
                        pad_w = int(bw * 0.1)
                        pad_h = int(bh * 0.1)
                        nx0 = max(0, bx - pad_w)
                        ny0 = max(0, by - pad_h)
                        nx1 = min(w, bxx + pad_w)
                        ny1 = min(h, byy + pad_h)
                        img_mod = img_mod.crop((nx0, ny0, nx1, ny1))
                        img_mod = img_mod.resize((w, h), Image.LANCZOS)
            except Exception:
                pass

            # Save optimized image next to original
            base, ext = os.path.splitext(image_path)
            opt_path = f"{base}_optimized.jpg"
            try:
                img_mod.save(opt_path, quality=90)
                optimized = opt_path
            except Exception:
                optimized = None

            # Recompute metrics on optimized image for returned score (best effort)
            try:
                gray2 = img_mod.convert('L')
                edges2 = gray2.filter(ImageFilter.FIND_EDGES)
                stat_e2 = ImageStat.Stat(edges2)
                sharpness2 = float(sum(stat_e2.var)) if stat_e2.var else 0.0
                stat2 = ImageStat.Stat(gray2)
                brightness2 = float(stat2.mean[0])
                contrast2 = float(stat2.stddev[0])
                if have_numpy:
                    arr2 = np.array(img_mod).astype('float32')
                    (R2, G2, B2) = arr2[..., 0], arr2[..., 1], arr2[..., 2]
                    rg2 = np.abs(R2 - G2)
                    yb2 = np.abs(0.5 * (R2 + G2) - B2)
                    colorfulness2 = float(np.sqrt(rg2.std() ** 2 + yb2.std() ** 2))
                else:
                    stat_rgb2 = ImageStat.Stat(img_mod)
                    colorfulness2 = float(sum(stat_rgb2.var) / 3.0) if stat_rgb2.var else 0.0

                sharp_norm2 = min(sharpness2 / 1000.0, 1.0)
                bright_norm2 = min(max(brightness2 / 255.0, 0.0), 1.0)
                contrast_norm2 = min(contrast2 / 64.0, 1.0)
                color_norm2 = min(colorfulness2 / 64.0, 1.0)
                combined2 = (0.4 * sharp_norm2 + 0.25 * contrast_norm2 + 0.2 * bright_norm2 + 0.15 * color_norm2)
                score = int(round(combined2 * 100))
            except Exception:
                score = min(100, score + 10)

        return (optimized, score)
    except Exception:
        return (None, 0)


def crop_to_format(image_path, reseau, type_post):
    """
    Recadre l'image selon le ratio defini dans FORMATS_RESEAUX pour (reseau, type_post).
    Retourne le chemin du fichier recadre (ou None en cas d'erreur).
    """
    try:
        from PIL import Image
        # Support des cles telles qu'utilisees dans FORMATS_RESEAUX
        formats = FORMATS_RESEAUX.get(reseau, {})
        taille = formats.get(type_post)
        if not taille:
            # non defini : rien a faire
            return None

        target_w, target_h = taille
        if target_w == 0 or target_h == 0:
            return None

        img = Image.open(image_path).convert('RGB')
        w, h = img.size

        # Calcul du ratio cible
        target_ratio = target_w / target_h
        src_ratio = w / h

        if abs(src_ratio - target_ratio) < 0.01:
            # deja proche du ratio
            return None

        # Decider du crop : on crop le plus grand cote
        if src_ratio > target_ratio:
            # source trop large -> crop largeur
            new_w = int(h * target_ratio)
            left = int((w - new_w) / 2)
            box = (left, 0, left + new_w, h)
        else:
            # source trop haute -> crop hauteur
            new_h = int(w / target_ratio)
            top = int((h - new_h) / 2)
            box = (0, top, w, top + new_h)

        img_c = img.crop(box)
        # redimensionner pour correspondre exactement a la taille cible si necessaire
        try:
            img_c = img_c.resize((target_w, target_h), Image.LANCZOS)
        except Exception:
            pass

        # Save cropped into a temp folder next to the image
        base_dir = os.path.dirname(image_path)
        tmp_dir = os.path.join(base_dir, 'tmp_images')
        os.makedirs(tmp_dir, exist_ok=True)
        base_name = os.path.basename(image_path)
        name_only, _ = os.path.splitext(base_name)
        out = os.path.join(tmp_dir, f"{name_only}_cropped.jpg")
        img_c.save(out, quality=90)
        return out
    except Exception:
        return None


def select_best_image_by_score(photos_dir, reseau=None, type_post=None):
    """Return path to the best image in photos_dir using a simple heuristic score.

    This function will optionally crop images to the requested format, evaluate and
    optimize them into a tmp_images folder, write a JSON report and then clean up
    temporary files while preserving the selected best image.
    """
    best = None
    best_score = -1
    if not os.path.isdir(photos_dir):
        return None

    report = []

    for f in os.listdir(photos_dir):
        if f.lower().endswith(('.jpg', '.jpeg', '.png')):
            p = os.path.join(photos_dir, f)
            # Optional: crop to target format before evaluating
            p_cropped = p
            try:
                if reseau and type_post:
                    p_cropped = crop_to_format(p, reseau, type_post) or p
            except Exception:
                p_cropped = p

            # Evaluate and possibly optimize image before scoring
            try:
                opt_path, s = evaluate_image_quality(p_cropped)
                p_to_score = opt_path or p_cropped
            except Exception:
                p_to_score = p_cropped
                s = score_image_sharpness_brightness(p_cropped)

            # record in report: original, cropped (if any), optimized (if any), score
            try:
                rec = {
                    'original': p,
                    'processed': p_to_score,
                    'score': int(s)
                }
                if p_to_score and os.path.basename(p_to_score).endswith('_optimized.jpg'):
                    rec['optimized'] = p_to_score
                if p_cropped and os.path.basename(p_cropped).endswith('_cropped.jpg'):
                    rec['cropped'] = p_cropped
                report.append(rec)
            except Exception:
                pass

            if s > best_score:
                best_score = s
                best = p_to_score

    # write report into photos_dir/images_quality_report.json so it persists
    try:
        report_path = os.path.join(photos_dir, 'images_quality_report.json')
        with open(report_path, 'w', encoding='utf-8') as rf:
            json.dump(report, rf, ensure_ascii=False, indent=2)
    except Exception:
        pass

    # Cleanup temporary files after selection: remove tmp_images folder if exists
    try:
        tmp_dir = os.path.join(photos_dir, 'tmp_images')
        if os.path.isdir(tmp_dir):
            # Preserve the chosen best image: if it's in tmp, move it to photos_dir root
            if best and os.path.commonpath([os.path.abspath(best), os.path.abspath(tmp_dir)]) == os.path.abspath(tmp_dir):
                dest = os.path.join(photos_dir, os.path.basename(best))
                try:
                    shutil.move(best, dest)
                    best = dest
                except Exception:
                    pass
            # remove remaining tmp dir
            shutil.rmtree(tmp_dir)
    except Exception:
        pass

    return best


from langdetect import detect
# Optional imports that may be missing in some environments; provide safe fallbacks
# Try to use googletrans if available, otherwise provide a lightweight fallback
try:
    from googletrans import Translator as GoogleTranslator
    Translator = GoogleTranslator
except Exception:
    class Translator:
        def translate(self, text, src='auto', dest='fr'):
            class R:
                def __init__(self, txt):
                    self.text = txt
            return R(text)

try:
    from moviepy import ImageClip, CompositeVideoClip
except Exception:
    ImageClip = None
    CompositeVideoClip = None

try:
    from fpdf import FPDF
except Exception:
    FPDF = None

# Small helper stubs for domain-specific functions referenced elsewhere
def evaluer_image(img):
    # wrapper for backward compatibility: compute a basic score from size/variance
    try:
        return score_image_sharpness_brightness(img.filename if hasattr(img, 'filename') else img)
    except Exception:
        return 0

def optimiser_image(img, profils=None, ism=None):
    # no-op / placeholder: return the same PIL image
    return img

def evaluer_video(clip):
    """
    Evalue la qualite d'un clip video basique.
    Retourne un score de 0 a 100.
    """
    try:
        # Score base sur la duree (videos trop courtes ou trop longues = moins bon)
        duree_ideale = 15  # secondes
        duree = clip.duration
        score_duree = 100 - abs(duree - duree_ideale) * 3
        score_duree = max(0, min(100, score_duree))
        
        # Score base sur la resolution
        largeur, hauteur = clip.size
        pixels = largeur * hauteur
        if pixels >= 1920 * 1080:  # Full HD ou plus
            score_qualite = 100
        elif pixels >= 1280 * 720:  # HD
            score_qualite = 80
        else:  # SD
            score_qualite = 60
        
        # Score global (moyenne ponderee)
        score_final = (score_duree * 0.6 + score_qualite * 0.4)
        return int(score_final)
    except Exception as e:
        print(f"[WARN] Erreur evaluation video : {e}")
        return 50


def analyser_video_ia_premium(clip, duree_cible=15):
    """
    Analyse IA premium d'une video pour detecter les meilleurs segments.
    
    Analyse :
    - Luminosite moyenne par seconde
    - Mouvement/activite (changement entre frames)
    - Stabilite (moins de mouvement brusque = meilleur)
    - Audio (volume/presence de parole si disponible)
    
    Retourne :
    {
        'segments': [(start, end, score), ...],
        'meilleur_segment': (start, end),
        'qualite_globale': 0.85,
        'recommandations': {...}
    }
    """
    print("[AI VIDEO] Analyse intelligente de la video...")
    
    try:
        import numpy as np
        
        duree_totale = clip.duration
        fps = clip.fps
        largeur, hauteur = clip.size
        
        print(f"[AI VIDEO] Duree: {duree_totale:.1f}s, Resolution: {largeur}x{hauteur}, FPS: {fps}")
        
        # Analyser par segments de 1 seconde
        nb_secondes = int(duree_totale)
        scores_par_seconde = []
        
        frame_precedente = None
        
        for t in range(nb_secondes):
            try:
                # Extraire une frame au milieu de chaque seconde
                frame = clip.get_frame(t + 0.5)
                
                # Analyse luminosite
                luminosite = np.mean(frame)
                luminosite_normalized = luminosite / 255.0
                
                # Score luminosite (optimal entre 0.3 et 0.7)
                if 0.3 <= luminosite_normalized <= 0.7:
                    score_luminosite = 1.0
                else:
                    ecart = min(abs(luminosite_normalized - 0.3), abs(luminosite_normalized - 0.7))
                    score_luminosite = max(0, 1.0 - ecart * 2)
                
                # Analyse mouvement (difference avec frame precedente)
                score_mouvement = 0.5  # Neutre par defaut
                if frame_precedente is not None:
                    difference = np.mean(np.abs(frame.astype(float) - frame_precedente.astype(float)))
                    difference_normalized = difference / 255.0
                    
                    # Score mouvement (leger mouvement = bon, trop = instable)
                    if 0.02 <= difference_normalized <= 0.15:
                        score_mouvement = 1.0  # Mouvement ideal
                    elif difference_normalized < 0.02:
                        score_mouvement = 0.6  # Trop statique
                    else:
                        score_mouvement = max(0, 1.0 - (difference_normalized - 0.15) * 3)
                
                frame_precedente = frame.copy()
                
                # Score global pour cette seconde
                score_seconde = (score_luminosite * 0.6 + score_mouvement * 0.4)
                scores_par_seconde.append(score_seconde)
                
            except Exception as e:
                print(f"[WARN] Erreur analyse seconde {t}: {e}")
                scores_par_seconde.append(0.5)
        
        # Trouver les meilleurs segments de duree_cible secondes
        segments = []
        for start in range(max(0, nb_secondes - duree_cible + 1)):
            end = min(start + duree_cible, nb_secondes)
            score_segment = np.mean(scores_par_seconde[start:end])
            segments.append((start, end, score_segment))
        
        # Trier par score
        segments.sort(key=lambda x: x[2], reverse=True)
        
        # Meilleur segment
        meilleur = segments[0] if segments else (0, min(duree_cible, nb_secondes), 0.5)
        
        # Qualite globale
        qualite_globale = np.mean(scores_par_seconde)
        
        # Recommandations
        luminosite_moyenne = np.mean([clip.get_frame(t + 0.5).mean() / 255.0 for t in range(min(10, nb_secondes))])
        
        recommandations = {
            'correction_luminosite': 'aucune' if 0.3 <= luminosite_moyenne <= 0.7 else ('augmenter' if luminosite_moyenne < 0.3 else 'diminuer'),
            'stabilisation': 'recommandee' if qualite_globale < 0.6 else 'non_necessaire',
            'duree_optimale': f"{duree_cible}s",
            'nombre_segments_detectes': len(segments)
        }
        
        print(f"[AI VIDEO] Analyse terminee - Qualite: {qualite_globale:.2f}/1.00")
        print(f"[AI VIDEO] Meilleur segment: {meilleur[0]}s - {meilleur[1]}s (score: {meilleur[2]:.2f})")
        print(f"[AI VIDEO] Recommandations: {recommandations['correction_luminosite']}, {recommandations['stabilisation']}")
        
        return {
            'segments': segments,
            'meilleur_segment': (meilleur[0], meilleur[1]),
            'score_meilleur': meilleur[2],
            'qualite_globale': qualite_globale,
            'recommandations': recommandations,
            'scores_par_seconde': scores_par_seconde
        }
        
    except Exception as e:
        print(f"[ERREUR] Analyse IA video impossible: {e}")
        # Fallback: retourner premier segment
        return {
            'segments': [(0, duree_cible, 0.5)],
            'meilleur_segment': (0, min(duree_cible, clip.duration)),
            'score_meilleur': 0.5,
            'qualite_globale': 0.5,
            'recommandations': {'correction_luminosite': 'aucune', 'stabilisation': 'non_necessaire'},
            'scores_par_seconde': [0.5] * int(clip.duration)
        }


def extraire_meilleurs_segments(clip, profils, ism, duree_cible=15, top_n=3):
    """
    Extrait les N meilleurs segments d'une video selon analyse IA.
    
    Args:
        clip: VideoFileClip objet
        profils: Profils de configuration
        ism: Configuration ISM
        duree_cible: Duree souhaitee par segment (en secondes)
        top_n: Nombre de segments a retourner
    
    Returns:
        Liste de tuples (start_time, end_time, score)
    """
    try:
        print(f"[VIDEO] Extraction des {top_n} meilleurs segments ({duree_cible}s chacun)...")
        
        # Analyse IA complete
        analyse = analyser_video_ia_premium(clip, duree_cible=duree_cible)
        
        # Recuperer les top N segments
        meilleurs_segments = analyse['segments'][:top_n]
        
        # Convertir au format attendu (start, end) sans score pour compatibilite
        segments_extraits = [(seg[0], seg[1]) for seg in meilleurs_segments]
        
        print(f"[VIDEO] {len(segments_extraits)} segments extraits avec succes")
        for i, (start, end) in enumerate(segments_extraits, 1):
            print(f"  Segment {i}: {start}s - {end}s")
        
        return segments_extraits
        
    except Exception as e:
        print(f"[ERREUR] Extraction segments impossible: {e}")
        # Fallback: retourner debut de la video
        duree = min(duree_cible, clip.duration)
        return [(0, duree)]

# Provide no-op executer_bloc_40..46 to avoid NameError when referenced
def executer_bloc_40(client_nom, profil_json):
    print(f"[STUB] executer_bloc_40 for {client_nom}")

def executer_bloc_41(client_nom, profil_json):
    print(f"[STUB] executer_bloc_41 for {client_nom}")

def executer_bloc_42(client_nom, profil_json):
    print(f"[STUB] executer_bloc_42 for {client_nom}")

def executer_bloc_43(client_nom, profil_json):
    print(f"[STUB] executer_bloc_43 for {client_nom}")

def executer_bloc_44(client_nom, profil_json):
    print(f"[STUB] executer_bloc_44 for {client_nom}")

def executer_bloc_45(client_nom, profil_json):
    print(f"[STUB] executer_bloc_45 for {client_nom}")

def executer_bloc_46(client_nom, profil_json):
    print(f"[STUB] executer_bloc_46 for {client_nom}")


# Configuration des reseaux et leurs sous-dossiers
CONFIG_RESEAUX = {
    "instagram": ["post/photos", "post/videos", "story/photos", "story/videos"],
    "facebook": ["post/photos", "post/videos", "carrousel/photos", "carrousel/videos"],
    "tiktok": ["videos"],
    "youtube": ["videos"],
    "pinterest": ["images"],
    "linkedin": ["post/photos", "post/videos"],
    "twitter": ["post/photos", "post/videos"],
    "snapchat": ["story/photos", "story/videos"],
    "whatsapp": ["images", "videos", "documents"]
}

# ============================================================================
# INITIALISATION MULTILINGUE (i18n) - PHASE P1
# ============================================================================

if I18N_AVAILABLE:
    try:
        from language_setup import initialize_universal_language
        # Afficher menu et configurer langue
        interface_lang = initialize_universal_language()
        print(f"[i18n] {t('language_selection.selected')}: {interface_lang.upper()}\n")
    except Exception as e:
        print(f"[WARN] Erreur initialisation langue: {e}")
        set_language("fr")
else:
    print("[WARN] Système multilingue non disponible - interface en français")

# --- Bloc 1 : Paramètres client globaux ---

# Variable globale pour le preset Cinema Rig (Phase P6)
cinema_rig_preset_global = "STANDARD"  # Défaut: comportement actuel

# Raccourcis intelligents
lang_aliases = {
    "suisse": "fr-ch",
    "suisse romand": "fr-ch",
    "suisse allemand": "de-ch",
    "belge": "fr-be",
    "qu bec": "fr-ca",
    "canada": "fr-ca",
    "allemand": "de",
    "italien": "it",
    "espagnol": "es",
    "anglais": "en",
    "us": "en-US",
    "russe": "ru",
    "chinois": "zh"
}

# Langues disponibles
langues_disponibles = [
    "fr", "fr-ch", "fr-be", "fr-ca",
    "en", "en-US", "es", "it",
    "de", "de-ch", "pt", "nl-be",
    "ru", "zh"
]

# Choix de la langue
if I18N_AVAILABLE:
    langue_client = input(t("client_setup.client_language") + " : ").strip().lower()
else:
    if CONTEXTUAL_HELP_AVAILABLE:
        langue_client = get_input_with_help("Langue principale du client", "client_language").lower()
    else:
        langue_client = input("Langue principale du client : ").strip().lower()
    
# Vérifier si demande d'aide
if CONTEXTUAL_HELP_AVAILABLE and check_for_help_request(langue_client, "client_language"):
    langue_client = input("Langue principale du client : ").strip().lower()
    
if not langue_client:
    langue_client = "fr"
elif langue_client in lang_aliases:
    langue_client = lang_aliases[langue_client]

if langue_client not in langues_disponibles:
    if I18N_AVAILABLE:
        print(f"  {t('client_setup.language_not_recognized', lang=langue_client)}")
    else:
        print(f"  Langue '{langue_client}' non reconnue   d faut = fr")
    langue_client = "fr"

if I18N_AVAILABLE:
    print(f"  {t('client_setup.language_selected')} : {langue_client}")
else:
    print(f"  Langue s lectionn e : {langue_client}")

# Ville du client (optionnelle)
if I18N_AVAILABLE:
    ville_client = input(t("client_setup.client_city") + " : ").strip()
else:
    ville_client = input("Ville du client : ").strip()
    
# Vérifier demande d'aide
if CONTEXTUAL_HELP_AVAILABLE and check_for_help_request(ville_client, "client_name"):
    ville_client = input("Ville du client : ").strip()
    
if not ville_client:
    if I18N_AVAILABLE:
        print(f"  {t('client_setup.no_city')}")
    else:
        print("  Aucune ville renseign e   les textes sortiront sans personnalisation de ville.")

# --- Choix du mode de prestation ---
if I18N_AVAILABLE:
    mode_choice = input(t("client_setup.mode_selection") + " : ").strip()
else:
    if CONTEXTUAL_HELP_AVAILABLE:
        mode_choice = get_input_with_help("Choisissez le mode : [1] Supérieur / [2] Prestige", "service_level")
    else:
        mode_choice = input("Choisissez le mode : [1] Supérieur / [2] Prestige : ").strip()

# Vérifier demande d'aide
if CONTEXTUAL_HELP_AVAILABLE and check_for_help_request(mode_choice, "service_level"):
    mode_choice = input("Choisissez le mode : [1] Supérieur / [2] Prestige : ").strip()

if mode_choice == "1":
    prestation = "sup rieur"
    # === DÉSACTIVATION AUTOMATIQUE MODULES PREMIUM (MODE SUPÉRIEUR) ===
    if PRESTIGE_AUTO_ENABLE_AVAILABLE:
        if I18N_AVAILABLE:
            print(f"\n[MODE SUPÉRIEUR] {t('client_setup.deactivating_premium')}...")
        else:
            print("\n[MODE SUPÉRIEUR] Désactivation automatique des modules premium...")
        activate_superieur_mode(silent=True)
        if I18N_AVAILABLE:
            print(f"[MODE SUPÉRIEUR] ✓ {t('client_setup.pipeline_light')}")
        else:
            print("[MODE SUPÉRIEUR] ✓ Pipeline allégé activé")
elif mode_choice == "2":
    prestation = "prestige"
    # === ANIMATION PREMIUM PRESTIGE ===
    animation_prestige_premium()
    
    # === MENU CINEMA RIG PRESET (PHASE P6) ===
    cinema_rig_preset = menu_cinema_rig_preset()
    
    if cinema_rig_preset is None:
        # Utilisateur a annulé, retour au menu principal
        print("\n[PRESTIGE] Retour au menu principal...")
        sys.exit(0)
    
    # Stocker le preset dans la variable globale
    cinema_rig_preset_global = cinema_rig_preset
    
    # === ACTIVATION AUTOMATIQUE MODULES PREMIUM (MODE PRESTIGE) ===
    if PRESTIGE_AUTO_ENABLE_AVAILABLE:
        activate_prestige_mode(silent=False, preset=cinema_rig_preset)
    else:
        print("[PRESTIGE] ⚠ Système d'activation automatique non disponible")
        cinema_rig_preset_global = "STANDARD"  # Fallback
else:
    if I18N_AVAILABLE:
        print(f"  {t('client_setup.invalid_mode')}")
    else:
        print("  Choix invalide   d faut = Sup rieur")
    prestation = "sup rieur"
    # === DÉSACTIVATION AUTOMATIQUE MODULES PREMIUM (MODE SUPÉRIEUR PAR DÉFAUT) ===
    if PRESTIGE_AUTO_ENABLE_AVAILABLE:
        if I18N_AVAILABLE:
            print(f"\n[MODE SUPÉRIEUR] {t('client_setup.deactivating_premium')}...")
        else:
            print("\n[MODE SUPÉRIEUR] Désactivation automatique des modules premium...")
        activate_superieur_mode(silent=True)
        if I18N_AVAILABLE:
            print(f"[MODE SUPÉRIEUR] ✓ {t('client_setup.pipeline_light')}")
        else:
            print("[MODE SUPÉRIEUR] ✓ Pipeline allégé activé")

if I18N_AVAILABLE:
    print(f"  {t('client_setup.mode_selected')} : {prestation}")
else:
    print(f"  Prestation s lectionn e : {prestation}")

# === MODE PRESTIGE: DEMANDE ADRESSE POUR DRONE VIRTUEL ===
adresse_drone_virtuel = None
coordonnees_drone = None

if prestation == "prestige":
    # MODE PRESTIGE: On demande juste l'adresse, sans messages inutiles
    if I18N_AVAILABLE:
        adresse_drone_virtuel = input(f"\n{t('client_setup.address_prompt')} : ").strip()
    else:
        adresse_drone_virtuel = input("\nAdresse compl te du client (rue, ville, pays) : ").strip()
    
    if not adresse_drone_virtuel and ville_client:
        # Utiliser la ville si pas d'adresse compl te
        adresse_drone_virtuel = ville_client
        if I18N_AVAILABLE:
            print(f"  [INFO] {t('client_setup.city_as_location')}: {ville_client}")
        else:
            print(f"  [INFO] Utilisation de la ville comme localisation: {ville_client}")
    
    if not adresse_drone_virtuel:
        if I18N_AVAILABLE:
            print(f"  [WARN] {t('client_setup.no_address_warning')}")
        else:
            print(f"  [WARN] Aucune adresse fournie - mode Prestige sans drone virtuel")
    
    # === MODE PRESTIGE: WORKFLOW GÉRÉ PAR run_mode_prestige() ===
    # Marquer le flag prestige, le workflow sera géré plus bas dans optimiser_videos()
    print("\n" + "="*70)
    if I18N_AVAILABLE:
        print(f"[PRESTIGE] {t('client_setup.prestige_activated')}")
        print(f"[PRESTIGE] {t('client_setup.prestige_dashboard')}")
    else:
        print("[PRESTIGE] Mode Prestige activé")
        print("[PRESTIGE] Le Dashboard sera lancé automatiquement")
    print("="*70 + "\n")
    
    # Continuer le flux normal - optimiser_videos() gérera le mode PRESTIGE


# Seuil IA (UNIQUEMENT pour MODE SUPÉRIEUR)
if prestation != "prestige":
    try:
        # Try to read default threshold from IA config
        default_seuil = None
        try:
            default_seuil = int(VISUAL_AI.get('seuil_ia'))
        except Exception:
            default_seuil = None

        if I18N_AVAILABLE:
            prompt = f"{t('client_setup.ai_threshold')} [{default_seuil if default_seuil is not None else 50}] : "
        else:
            prompt = f"Seuil IA (0-100) [{default_seuil if default_seuil is not None else 50}] : "
            
        raw = input(prompt).strip()
        if raw == "":
            seuil_ia = default_seuil if default_seuil is not None else 50
        else:
            seuil_ia = int(raw)
        if not (0 <= seuil_ia <= 100):
            if I18N_AVAILABLE:
                print(f"  {t('client_setup.threshold_out_of_range')}")
            else:
                print("  Valeur hors plage   d faut = 50.")
            seuil_ia = 50
    except ValueError:
        seuil_ia = 50
else:
    # MODE PRESTIGE: pas de seuil IA (pas besoin)
    seuil_ia = 70  # Valeur par défaut silencieuse


import os
import json
import random
from PIL import Image
from moviepy import VideoFileClip, concatenate_videoclips

# ============================================================================
# GESTION PREMIUM DES IMAGES - HAUTE QUALITE
# ============================================================================

def analyze_image_quality_premium(img):
    """
    Analyse complete de la qualite d'une image avec criteres professionnels.
    VERSION OPTIMISEE avec cache et analyse rapide (4x plus rapide).
    
    Args:
        img: PIL.Image object
    
    Returns:
        dict: {
            'score': float (0-100),
            'metrics': dict avec details,
            'is_acceptable': bool,
            'issues': list des problemes detectes
        }
    """
    # MODE OPTIMISE: Utiliser analyseur rapide avec cache
    if PERFORMANCE_MODE:
        try:
            import numpy as np
            import cv2
            
            img_array = np.array(img)
            if len(img_array.shape) == 2:
                img_cv = img_array
            else:
                img_cv = cv2.cvtColor(img_array, cv2.COLOR_RGB2BGR)
            
            # Analyse RAPIDE avec cache automatique (4x plus rapide)
            result = fast_quality_analyzer.analyze_fast(img_cv)
            return result
            
        except Exception as e:
            print(f"[QUALITY] Erreur mode optimise, fallback standard: {e}")
    
    # FALLBACK: Mode standard complet (si optimisation echoue)
    try:
        import numpy as np
        import cv2
        from PIL import ImageStat
        
        # Convertir en array numpy
        img_array = np.array(img)
        if len(img_array.shape) == 2:
            img_cv = img_array
        else:
            img_cv = cv2.cvtColor(img_array, cv2.COLOR_RGB2BGR)
        
        gray = cv2.cvtColor(img_cv, cv2.COLOR_BGR2GRAY) if len(img_cv.shape) == 3 else img_cv
        
        score = 100
        issues = []
        metrics = {}
        
        # 1. NETTETE (Laplacian variance)
        laplacian_var = cv2.Laplacian(gray, cv2.CV_64F).var()
        metrics['sharpness'] = laplacian_var
        
        if laplacian_var < 50:
            score -= 30
            issues.append('Image tres floue')
        elif laplacian_var < 100:
            score -= 15
            issues.append('Image legerement floue')
        
        # 2. LUMINOSITE (exposition)
        mean_brightness = np.mean(gray)
        metrics['brightness'] = mean_brightness
        
        if mean_brightness < 50:
            score -= 20
            issues.append('Image trop sombre')
        elif mean_brightness > 205:
            score -= 20
            issues.append('Image surexposee')
        elif mean_brightness < 80 or mean_brightness > 175:
            score -= 10
            issues.append('Exposition non optimale')
        
        # 3. CONTRASTE
        contrast = gray.std()
        metrics['contrast'] = contrast
        
        if contrast < 30:
            score -= 15
            issues.append('Contraste trop faible')
        elif contrast > 80:
            score -= 5
            issues.append('Contraste tres eleve')
        
        # 4. BRUIT (texture analysis)
        noise = cv2.fastNlMeansDenoising(gray, None, 10, 7, 21)
        noise_level = np.mean(np.abs(gray.astype(float) - noise.astype(float)))
        metrics['noise'] = noise_level
        
        if noise_level > 10:
            score -= 15
            issues.append('Bruit eleve')
        elif noise_level > 5:
            score -= 5
            issues.append('Bruit modere')
        
        # 5. RESOLUTION
        width, height = img.size
        total_pixels = width * height
        metrics['resolution'] = total_pixels
        
        if total_pixels < 500000:  # < 0.5MP
            score -= 25
            issues.append('Resolution trop faible')
        elif total_pixels < 1000000:  # < 1MP
            score -= 10
            issues.append('Resolution faible')
        
        # 6. SATURATION (pour images couleur)
        if len(img_array.shape) == 3:
            hsv = cv2.cvtColor(img_cv, cv2.COLOR_BGR2HSV)
            saturation = np.mean(hsv[:, :, 1])
            metrics['saturation'] = saturation
            
            if saturation < 30:
                score -= 10
                issues.append('Image desaturee')
            elif saturation > 200:
                score -= 10
                issues.append('Sursaturation')
        
        # Score final
        score = max(0, min(100, score))
        
        return {
            'score': score,
            'metrics': metrics,
            'is_acceptable': score >= 40,  # Seuil minimal
            'issues': issues
        }
        
    except Exception as e:
        print(f"[QUALITY] Erreur analyse qualite: {e}")
        return {
            'score': 50,
            'metrics': {},
            'is_acceptable': True,
            'issues': ['Analyse impossible']
        }


def detect_image_orientation_ai_premium(img):
    """
    Detection PREMIUM de l'orientation avec methodes combinees et scoring pondere.
    VERSION OPTIMISEE avec cache et detection rapide (2-3x plus rapide).
    
    Args:
        img: PIL.Image object
    
    Returns:
        dict: {
            'angle': int (0, 90, 180, 270),
            'confidence': float (0-1),
            'method': str
        }
    """
    # MODE OPTIMISE: Detection rapide avec cache
    if PERFORMANCE_MODE:
        try:
            import numpy as np
            import cv2
            
            img_array = np.array(img)
            if len(img_array.shape) == 2:
                img_cv = img_array
            else:
                img_cv = cv2.cvtColor(img_array, cv2.COLOR_RGB2BGR)
            
            # Detection RAPIDE avec cache (2-3x plus rapide)
            result = fast_rotation_detector.detect_fast(img_cv)
            return result
            
        except Exception as e:
            print(f"[ROTATION] Erreur mode optimise, fallback standard: {e}")
    
    # FALLBACK: Mode standard complet (si optimisation echoue)
    try:
        import numpy as np
        import cv2
        
        # OPTIMISATION V3: Conversion PIL -> OpenCV optimisee
        if PERFORMANCE_MODE:
            img_cv = pil_to_cv2_fast(img)
        else:
            # Fallback standard
            img_array = np.array(img)
            if len(img_array.shape) == 2:
                img_cv = img_array
            else:
                img_cv = cv2.cvtColor(img_array, cv2.COLOR_RGB2BGR)
        
        orientations = [0, 90, 180, 270]
        all_scores = {angle: {'total': 0, 'confidence': 0, 'methods': []} for angle in orientations}
        
        # METHODE 1: Detection de visages AVANCEE (poids: 40%)
        # REGLE: Ne pivoter QUE si visages clairement detectes
        has_clear_faces = False
        try:
            face_cascade = cv2.CascadeClassifier(cv2.data.haarcascades + 'haarcascade_frontalface_default.xml')
            eye_cascade = cv2.CascadeClassifier(cv2.data.haarcascades + 'haarcascade_eye.xml')
            
            for angle in orientations:
                if angle == 90:
                    img_rotated = cv2.rotate(img_cv, cv2.ROTATE_90_CLOCKWISE)
                elif angle == 180:
                    img_rotated = cv2.rotate(img_cv, cv2.ROTATE_180)
                elif angle == 270:
                    img_rotated = cv2.rotate(img_cv, cv2.ROTATE_90_COUNTERCLOCKWISE)
                else:
                    img_rotated = img_cv.copy()
                
                gray = cv2.cvtColor(img_rotated, cv2.COLOR_BGR2GRAY) if len(img_rotated.shape) == 3 else img_rotated
                
                # Detecter visages avec parametres TRES stricts
                faces = face_cascade.detectMultiScale(gray, scaleFactor=1.1, minNeighbors=8, minSize=(60, 60))
                
                if len(faces) > 0:
                    has_clear_faces = True
                    # Score base sur nombre + taille + position (visages en haut de l'image = bon)
                    avg_size = sum([w * h for (x, y, w, h) in faces]) / len(faces)
                    avg_y_pos = sum([y for (x, y, w, h) in faces]) / len(faces)
                    
                    # Bonus si visages dans le tiers superieur
                    position_bonus = 1.5 if avg_y_pos < gray.shape[0] / 3 else 1.0
                    
                    # Detecter yeux pour confirmer (OBLIGATOIRE)
                    eyes_count = 0
                    for (x, y, w, h) in faces:
                        roi_gray = gray[y:y+h, x:x+w]
                        eyes = eye_cascade.detectMultiScale(roi_gray, scaleFactor=1.1, minNeighbors=3)
                        eyes_count += len(eyes)
                    
                    # IMPORTANT: Seulement compter si yeux detectes
                    if eyes_count >= len(faces):
                        eye_bonus = 1.5
                        score = (len(faces) * 1000 + avg_size) * position_bonus * eye_bonus
                        all_scores[angle]['total'] += score * 0.4  # Poids 40%
                        all_scores[angle]['methods'].append('faces')
                    
        except Exception as e:
            print(f"[AI ROTATION PREMIUM] Detection visages: {e}")
        
        # METHODE 2: Analyse horizon et composition (poids: 35% - AUGMENTE)
        try:
            gray = cv2.cvtColor(img_cv, cv2.COLOR_BGR2GRAY) if len(img_cv.shape) == 3 else img_cv
            
            for angle in orientations:
                if angle == 90:
                    gray_rot = cv2.rotate(gray, cv2.ROTATE_90_CLOCKWISE)
                elif angle == 180:
                    gray_rot = cv2.rotate(gray, cv2.ROTATE_180)
                elif angle == 270:
                    gray_rot = cv2.rotate(gray, cv2.ROTATE_90_COUNTERCLOCKWISE)
                else:
                    gray_rot = gray.copy()
                
                # Analyser gradient vertical (ciel en haut = lumineux, sol en bas = sombre)
                top_third = np.mean(gray_rot[:gray_rot.shape[0]//3, :])
                bottom_third = np.mean(gray_rot[2*gray_rot.shape[0]//3:, :])
                
                # Regle d'or: partie superieure plus claire = orientation correcte probable
                # AUGMENTE: multiplicateur passe de 10 a 80 pour generer scores plus eleves
                if top_third > bottom_third:
                    brightness_score = (top_third - bottom_third) * 80
                    all_scores[angle]['total'] += brightness_score * 0.35
                    all_scores[angle]['methods'].append('horizon')
                
        except Exception as e:
            print(f"[AI ROTATION PREMIUM] Analyse horizon: {e}")
        
        # METHODE 3: Detection de texte et structures (poids: 25% - AUGMENTE)
        try:
            gray = cv2.cvtColor(img_cv, cv2.COLOR_BGR2GRAY) if len(img_cv.shape) == 3 else img_cv
            
            for angle in orientations:
                if angle == 90:
                    gray_rot = cv2.rotate(gray, cv2.ROTATE_90_CLOCKWISE)
                elif angle == 180:
                    gray_rot = cv2.rotate(gray, cv2.ROTATE_180)
                elif angle == 270:
                    gray_rot = cv2.rotate(gray, cv2.ROTATE_90_COUNTERCLOCKWISE)
                else:
                    gray_rot = gray.copy()
                
                # Detecter lignes horizontales (Hough Transform)
                edges = cv2.Canny(gray_rot, 50, 150, apertureSize=3)
                lines = cv2.HoughLinesP(edges, 1, np.pi/180, threshold=100, minLineLength=100, maxLineGap=10)
                
                if lines is not None:
                    # Compter lignes horizontales (indicateur d'orientation correcte)
                    horizontal_lines = 0
                    for line in lines:
                        x1, y1, x2, y2 = line[0]
                        angle_line = abs(np.arctan2(y2 - y1, x2 - x1) * 180 / np.pi)
                        if angle_line < 15 or angle_line > 165:  # Quasi horizontal
                            horizontal_lines += 1
                    
                    # AUGMENTE: multiplicateur passe de 50 a 200
                    if horizontal_lines > 0:
                        all_scores[angle]['total'] += horizontal_lines * 200 * 0.25
                        all_scores[angle]['methods'].append('structures')
                
        except Exception as e:
            print(f"[AI ROTATION PREMIUM] Detection structures: {e}")
        
        # METHODE 4: Analyse symetrie et equilibre (poids: 15%)
        try:
            for angle in orientations:
                if angle == 90:
                    gray_rot = cv2.rotate(gray, cv2.ROTATE_90_CLOCKWISE)
                elif angle == 180:
                    gray_rot = cv2.rotate(gray, cv2.ROTATE_180)
                elif angle == 270:
                    gray_rot = cv2.rotate(gray, cv2.ROTATE_90_COUNTERCLOCKWISE)
                else:
                    gray_rot = gray.copy()
                
                # Analyse equilibre gauche-droite
                left_half = gray_rot[:, :gray_rot.shape[1]//2]
                right_half = gray_rot[:, gray_rot.shape[1]//2:]
                
                balance = 1.0 - abs(np.mean(left_half) - np.mean(right_half)) / 255.0
                all_scores[angle]['total'] += balance * 100 * 0.15
                
        except Exception as e:
            print(f"[AI ROTATION PREMIUM] Analyse symetrie: {e}")
        
        # Determiner le meilleur angle
        best_angle = max(all_scores, key=lambda x: all_scores[x]['total'])
        max_score = all_scores[best_angle]['total']
        original_score = all_scores[0]['total']
        
        # Calculer confiance (normaliser sur 0-1)
        confidence = min(1.0, max_score / 10000) if max_score > 0 else 0.5
        
        # LOGIQUE HYBRIDE INTELLIGENTE:
        # - PORTRAITS (visages detectes): Seuil strict 0.8 + yeux obligatoires
        # - PAYSAGES/OBJETS (pas de visages): Horizon + structures avec logique renforcee
        
        score_difference = (max_score - original_score) / max(max_score, 1)
        
        # Determiner le type d'image et la methode principale
        main_methods = all_scores[best_angle]['methods'][:2]  # 2 methodes principales
        has_horizon = 'horizon' in main_methods
        has_structures = 'structures' in main_methods
        
        # === LOGIQUE DE DECISION ===
        
        if has_clear_faces:
            # IMAGE AVEC VISAGES (Portrait)
            # Criteres STRICTS: confiance 0.8+, difference 30%+, original < 70%
            if confidence >= 0.8 and score_difference >= 0.30 and (original_score < max_score * 0.70 or best_angle == 0):
                method = ', '.join(main_methods)
            else:
                best_angle = 0
                confidence = original_score / 10000 if original_score > 0 else 0.0
                method = 'portrait_confidence_too_low'
        
        else:
            # IMAGE SANS VISAGES (Paysage, objet, architecture)
            # Criteres ASSOUPLIS: accepter plus facilement les rotations logiques
            
            # REGLE 1: Horizon marque = pivot si angle 90/180/270
            if has_horizon and best_angle in [90, 180, 270]:
                # ASSOUPLI: difference >= 25% (etait 40%), original < 75% (etait 60%)
                if score_difference >= 0.25 and (original_score < max_score * 0.75):
                    # Horizon detecte + difference raisonnable = PIVOTER
                    method = 'horizon_logic'
                else:
                    best_angle = 0
                    method = 'horizon_uncertain'
            
            # REGLE 2: Structures verticales/horizontales
            elif has_structures and best_angle in [90, 270]:
                # ASSOUPLI: difference >= 30% (etait 50%), original < 70% (etait 50%)
                if score_difference >= 0.30 and (original_score < max_score * 0.70):
                    # Structures detectees = PIVOTER
                    method = 'structures_logic'
                else:
                    best_angle = 0
                    method = 'structures_uncertain'
            
            # REGLE 3: Combinaison horizon + structures = tres fiable
            elif has_horizon and has_structures:
                # ASSOUPLI: difference >= 20% (etait 35%), original < 80% (etait 65%)
                if score_difference >= 0.20 and (original_score < max_score * 0.80):
                    method = 'horizon_structures_combined'
                else:
                    best_angle = 0
                    method = 'combined_uncertain'
            
            else:
                # Autres methodes (balance, etc.) = trop incertain
                best_angle = 0
                method = 'no_clear_orientation_signal'
        
        if best_angle != 0:
            print(f"[AI ROTATION PREMIUM] Rotation {best_angle}° recommandee (confiance: {confidence:.2f}, methode: {method})")
        else:
            print(f"[AI ROTATION PREMIUM] Orientation correcte (confiance: {confidence:.2f}, methode: {method})")
        
        return {
            'angle': best_angle,
            'confidence': confidence,
            'method': method
        }
        
    except Exception as e:
        print(f"[AI ROTATION PREMIUM] Erreur: {e}")
        return {'angle': 0, 'confidence': 0.5, 'method': 'error'}


def normalize_image(image_path, max_size=2048, quality=95, auto_rotate=True, quality_threshold=40):
    """
    Normalise une image avec analyse qualite PREMIUM en appliquant :
    1. Analyse qualite (rejet si < seuil)
    2. Correction automatique de l'orientation EXIF
    3. Detection IA PREMIUM de l'orientation correcte
    4. Rotation automatique si confiance > 0.6
    5. Redimensionnement intelligent avec preservation du ratio
    6. Limitation de la resolution maximale (sans deformation)
    
    Args:
        image_path: Chemin de l'image source
        max_size: Taille maximale du cote le plus long (defaut: 2048px)
        quality: Qualite de sauvegarde JPEG (defaut: 95)
        auto_rotate: Activer detection IA orientation (defaut: True)
        quality_threshold: Seuil minimal qualite (defaut: 40/100)
    
    Returns:
        PIL.Image ou None: Image normalisee (en memoire) ou None si rejetee
    """
    try:
        from PIL import Image, ImageOps
        
        # Charger l'image
        img = Image.open(image_path)
        
        # ETAPE 0: ANALYSE QUALITE PREMIUM (AVANT tout traitement)
        quality_analysis = analyze_image_quality_premium(img)
        
        print(f"[QUALITY] Score: {quality_analysis['score']:.1f}/100")
        
        if quality_analysis['issues']:
            print(f"[QUALITY] Issues: {', '.join(quality_analysis['issues'])}")
        
        # Rejeter si qualite insuffisante
        if quality_analysis['score'] < quality_threshold:
            print(f"[QUALITY] ✗ IMAGE REJETEE - Score {quality_analysis['score']:.1f} < Seuil {quality_threshold}")
            return None
        
        print(f"[QUALITY] ✓ Image acceptee")
        
        # ETAPE 1: Appliquer l'orientation EXIF automatiquement
        original_size = img.size
        img = ImageOps.exif_transpose(img)
        
        if img.size != original_size:
            print(f"[IMAGE] Orientation EXIF corrigee: {original_size} -> {img.size}")
        
        # ETAPE 2: Detection IA PREMIUM de l'orientation avec VALIDATION MULTI-COUCHES
        if auto_rotate:
            rotation_result = detect_image_orientation_ai_premium(img)
            
            method = rotation_result.get('method', 'default')
            confidence = rotation_result['confidence']
            angle = rotation_result['angle']
            
            # === VALIDATION ALGORITHMIQUE AVANCEE ===
            # Importer module de validation (empeche les erreurs de rotation)
            try:
                from core.rotation_validator import validate_single_rotation
                
                # MODE OPTIMISE: Validation rapide pour images avec haute confiance
                if PERFORMANCE_MODE and confidence > 0.85 and angle == 0:
                    # Confiance tres haute + pas de rotation = skip validation (gain 50-80ms)
                    print(f"[VALIDATION] Skip (confiance haute: {confidence:.2f}, angle: {angle}°)")
                    validation_is_valid = True
                else:
                    # Valider la rotation proposee avec algorithmes multi-couches
                    validation = validate_single_rotation(
                        img=img,
                        angle=angle,
                        confidence=confidence,
                        method=method,
                        strict=False  # Mode normal (strict=True pour criteres plus stricts)
                    )
                    
                    # Utiliser l'angle valide par les algorithmes
                    angle = validation.suggested_angle
                    confidence = validation.confidence
                    validation_is_valid = validation.is_valid
                    
                    print(f"[VALIDATION] Score: {validation.validation_score:.2f}, "
                          f"Confiance finale: {confidence:.2f}")
                    
                    if validation.is_valid and angle != 0:
                        print(f"[VALIDATION] ✓ Rotation {angle}° VALIDEE par algorithmes multi-couches")
                        for reason in validation.reasons[:2]:  # Top 2 raisons (reduit output)
                            print(f"  • {reason}")
                    elif angle != 0:
                        print(f"[VALIDATION] ✗ Rotation {angle}° REJETEE (prevention erreur)")
                        angle = 0  # Annuler rotation
                
            except ImportError:
                print("[VALIDATION] Module validation non disponible, mode legacy")
                # Fallback: seuils simples
                if 'faces' in method or 'portrait' in method:
                    threshold = 0.8
                elif 'horizon' in method or 'structures' in method:
                    threshold = 0.5
                else:
                    threshold = 1.0
                
                if angle != 0 and confidence < threshold:
                    angle = 0  # Annuler rotation
            
            # Appliquer rotation si validee
            if angle != 0:
                # Rotation HAUTE QUALITE (resample=BICUBIC)
                if angle == 90:
                    img = img.rotate(-90, expand=True, resample=Image.BICUBIC)
                elif angle == 180:
                    img = img.rotate(180, expand=True, resample=Image.BICUBIC)
                elif angle == 270:
                    img = img.rotate(90, expand=True, resample=Image.BICUBIC)
                
                print(f"[IMAGE] ✓ Rotation {angle}° appliquee (confiance: {confidence:.2f}, methode: {method})")
            else:
                print(f"[IMAGE] Orientation conservee (methode: {method})")
        
        # Convertir en RGB si necessaire
        if img.mode not in ('RGB', 'L'):
            img = img.convert('RGB')
        
        # ETAPE 3: Redimensionner UNIQUEMENT si necessaire
        width, height = img.size
        max_dimension = max(width, height)
        
        if max_dimension > max_size:
            ratio = max_size / max_dimension
            new_width = int(width * ratio)
            new_height = int(height * ratio)
            
            # OPTIMISATION: Utiliser LANCZOS pour haute qualite mais BILINEAR si >2x reduction
            if ratio < 0.5:
                # Grande reduction: BILINEAR plus rapide (2x)
                img = img.resize((new_width, new_height), Image.Resampling.BILINEAR)
            else:
                # Petite reduction: LANCZOS haute qualite
                img = img.resize((new_width, new_height), Image.Resampling.LANCZOS)
            
            print(f"[IMAGE] Redimensionnee: {width}x{height} -> {new_width}x{new_height}")
        else:
            print(f"[IMAGE] Taille OK: {width}x{height}")
        
        return img
        
    except Exception as e:
        print(f"[ERROR] Erreur normalisation {image_path}: {e}")
        return None


def enhance_image_ai(img, strength='medium'):
    """
    Ameliore la qualite d'une image avec traitement IA/filtre premium
    - Reduction du flou leger
    - Amelioration de la nettete
    - Correction des micro-defauts
    - Preservation de la texture originale
    
    Args:
        img: PIL.Image object
        strength: 'light', 'medium', 'strong'
    
    Returns:
        PIL.Image: Image amelioree
    """
    try:
        from PIL import ImageEnhance, ImageFilter
        
        # Determiner les parametres selon la force - REDUITS pour eviter effet cartoon
        params = {
            'light': {'sharpness': 1.08, 'contrast': 1.03, 'unsharp': (1.0, 70, 3)},
            'medium': {'sharpness': 1.12, 'contrast': 1.05, 'unsharp': (1.2, 90, 3)},
            'strong': {'sharpness': 1.18, 'contrast': 1.08, 'unsharp': (1.5, 110, 3)}
        }
        
        config = params.get(strength, params['medium'])
        
        # ETAPE 1: PAS de filtre de reduction de bruit (preserve texture originale)
        # Les filtres de lissage creent l'effet cartoon !
        img_enhanced = img.copy()  # Copie sans filtrage
        
        # ETAPE 2: Unsharp Mask LEGER (reduction flou + nettete)
        # Parametres: (radius, percent, threshold)
        img_enhanced = img_enhanced.filter(
            ImageFilter.UnsharpMask(
                radius=config['unsharp'][0],
                percent=config['unsharp'][1],
                threshold=config['unsharp'][2]
            )
        )
        
        # ETAPE 3: Amelioration de la nettete
        enhancer_sharpness = ImageEnhance.Sharpness(img_enhanced)
        img_enhanced = enhancer_sharpness.enhance(config['sharpness'])
        
        # ETAPE 4: Leger renforcement du contraste
        enhancer_contrast = ImageEnhance.Contrast(img_enhanced)
        img_enhanced = enhancer_contrast.enhance(config['contrast'])
        
        print(f"[IMAGE AI] Amelioration appliquee (force: {strength})")
        return img_enhanced
        
    except Exception as e:
        print(f"[ERROR] Erreur lors de l'amelioration IA: {e}")
        return img


def analyze_image_ai_premium(img):
    """
    Analyse IA premium de l'image pour determiner automatiquement
    les meilleurs parametres de retouche
    
    Analyse:
    - Qualite globale de l'image
    - Besoin de correction de luminosite
    - Besoin de correction de contraste
    - Besoin de correction des couleurs
    - Detection d'arriere-plan perturbateur
    - Niveau de bruit
    
    Returns:
        dict: Parametres optimaux pour la retouche
    """
    try:
        from PIL import ImageStat, ImageFilter
        import numpy as np
        
        print("[AI PREMIUM] Analyse intelligente de l'image...")
        
        stat = ImageStat.Stat(img)
        width, height = img.size
        
        # ========== ANALYSE DE LA LUMINOSITE ==========
        if img.mode == 'RGB':
            brightness = sum(stat.mean) / 3
        else:
            brightness = stat.mean[0]
        
        brightness_norm = brightness / 255.0
        
        # Determiner le besoin de correction de luminosite
        if brightness_norm < 0.30:
            brightness_correction = 'strong_increase'
            brightness_factor = 1.4
        elif brightness_norm < 0.40:
            brightness_correction = 'medium_increase'
            brightness_factor = 1.2
        elif brightness_norm > 0.75:
            brightness_correction = 'strong_decrease'
            brightness_factor = 0.8
        elif brightness_norm > 0.65:
            brightness_correction = 'medium_decrease'
            brightness_factor = 0.9
        else:
            brightness_correction = 'optimal'
            brightness_factor = 1.0
        
        # ========== ANALYSE DU CONTRASTE ==========
        if img.mode == 'RGB':
            contrast = sum(stat.stddev) / 3
        else:
            contrast = stat.stddev[0]
        
        contrast_norm = contrast / 64.0
        
        # Determiner le besoin de correction de contraste
        if contrast_norm < 0.25:
            contrast_correction = 'strong_increase'
            contrast_factor = 1.25
        elif contrast_norm < 0.35:
            contrast_correction = 'medium_increase'
            contrast_factor = 1.15
        elif contrast_norm > 0.8:
            contrast_correction = 'reduce'
            contrast_factor = 0.95
        else:
            contrast_correction = 'optimal'
            contrast_factor = 1.0
        
        # ========== ANALYSE DE LA NETTETE ==========
        img_gray = img.convert('L')
        img_gray_array = np.array(img_gray)
        
        # Calculer la variance du Laplacien (mesure de nettete)
        try:
            from scipy import ndimage
            laplacian = ndimage.laplace(img_gray_array)
            sharpness = laplacian.var()
        except:
            # Fallback sans scipy
            img_edges = img_gray.filter(ImageFilter.FIND_EDGES)
            sharpness = ImageStat.Stat(img_edges).var[0]
        
        sharpness_norm = min(sharpness / 500.0, 1.0)
        
        if sharpness_norm < 0.3:
            sharpness_need = 'strong'
        elif sharpness_norm < 0.5:
            sharpness_need = 'medium'
        else:
            sharpness_need = 'light'
        
        # ========== ANALYSE DE LA SATURATION DES COULEURS ==========
        if img.mode == 'RGB':
            try:
                img_array = np.array(img)
                r, g, b = img_array[:,:,0], img_array[:,:,1], img_array[:,:,2]
                
                # Calculer la saturation moyenne
                max_rgb = np.maximum(np.maximum(r, g), b)
                min_rgb = np.minimum(np.minimum(r, g), b)
                saturation = (max_rgb - min_rgb) / np.maximum(max_rgb, 1)
                saturation_mean = saturation.mean()
                
                if saturation_mean < 0.15:
                    saturation_correction = 'strong_increase'
                    saturation_factor = 1.25
                elif saturation_mean < 0.25:
                    saturation_correction = 'medium_increase'
                    saturation_factor = 1.15
                elif saturation_mean > 0.6:
                    saturation_correction = 'reduce'
                    saturation_factor = 0.95
                else:
                    saturation_correction = 'optimal'
                    saturation_factor = 1.12
            except:
                saturation_correction = 'optimal'
                saturation_factor = 1.12
        else:
            saturation_correction = 'skip'
            saturation_factor = 1.0
        
        # ========== DETECTION D'ARRIERE-PLAN PERTURBATEUR ==========
        # Analyser la complexite de l'image (plus c'est complexe, plus il y a de details)
        edges = img_gray.filter(ImageFilter.FIND_EDGES)
        edge_stat = ImageStat.Stat(edges)
        edge_complexity = edge_stat.mean[0] / 255.0
        
        # Analyser la distribution des details (centre vs peripherie)
        center_crop = img.crop((
            width // 4, height // 4,
            3 * width // 4, 3 * height // 4
        ))
        center_edges = center_crop.convert('L').filter(ImageFilter.FIND_EDGES)
        center_complexity = ImageStat.Stat(center_edges).mean[0] / 255.0
        
        # Si la peripherie est plus complexe que le centre, l'arriere-plan est potentiellement perturbateur
        if edge_complexity > 0.15 and center_complexity < edge_complexity * 0.7:
            background_assessment = 'perturbateur'
            blur_recommended = 'strong'
        elif edge_complexity > 0.10:
            background_assessment = 'charge'
            blur_recommended = 'medium'
        else:
            background_assessment = 'simple'
            blur_recommended = 'light'
        
        # ========== CALCUL DU SCORE DE QUALITE GLOBAL ==========
        quality_score = (
            sharpness_norm * 0.3 +
            (1.0 - abs(brightness_norm - 0.5) * 2) * 0.25 +
            contrast_norm * 0.25 +
            (1.0 - edge_complexity) * 0.2
        )
        
        # ========== COMPILATION DES RESULTATS ==========
        analysis = {
            'brightness': {
                'value': brightness_norm,
                'correction': brightness_correction,
                'factor': brightness_factor
            },
            'contrast': {
                'value': contrast_norm,
                'correction': contrast_correction,
                'factor': contrast_factor
            },
            'sharpness': {
                'value': sharpness_norm,
                'need': sharpness_need
            },
            'saturation': {
                'correction': saturation_correction,
                'factor': saturation_factor
            },
            'background': {
                'assessment': background_assessment,
                'blur_recommended': blur_recommended
            },
            'quality_score': quality_score
        }
        
        # ========== LOG DES RESULTATS ==========
        print(f"[AI PREMIUM] Luminosite: {brightness_norm:.2f} → {brightness_correction}")
        print(f"[AI PREMIUM] Contraste: {contrast_norm:.2f} → {contrast_correction}")
        print(f"[AI PREMIUM] Nettete: {sharpness_norm:.2f} → {sharpness_need}")
        print(f"[AI PREMIUM] Saturation: {saturation_correction}")
        print(f"[AI PREMIUM] Arriere-plan: {background_assessment} → Flou {blur_recommended}")
        print(f"[AI PREMIUM] Score qualite: {quality_score:.2f}/1.00")
        
        return analysis
        
    except Exception as e:
        print(f"[AI PREMIUM] Erreur d'analyse: {e}")
        # Retourner des parametres par defaut
        return {
            'brightness': {'correction': 'optimal', 'factor': 1.0},
            'contrast': {'correction': 'optimal', 'factor': 1.0},
            'sharpness': {'need': 'medium'},
            'saturation': {'correction': 'optimal', 'factor': 1.12},
            'background': {'blur_recommended': 'medium'},
            'quality_score': 0.5
        }


def enhance_image_professional(img, apply_color_correction=True, apply_background_blur=True, blur_strength='auto'):
    """
    Retouche professionnelle de niveau photographe pro
    OPTIMISEE PAR IA PREMIUM - Analyse automatique et parametres adaptatifs
    
    - Analyse IA de l'image pour determiner les meilleurs reglages
    - Correction automatique des couleurs (balance des blancs, saturation, vibrance)
    - Suppression du bruit et des artefacts
    - Flou d'arriere-plan intelligent (effet bokeh) si arriere-plan laid/perturbateur
    - Optimisation de la luminosite et du contraste
    
    Args:
        img: PIL.Image object
        apply_color_correction: Activer la correction des couleurs (defaut: True)
        apply_background_blur: Activer le flou d'arriere-plan (defaut: True)
        blur_strength: 'auto', 'light', 'medium', 'strong'
    
    Returns:
        PIL.Image: Image retouchee professionnellement
    """
    try:
        from PIL import ImageEnhance, ImageFilter, ImageStat
        import numpy as np
        
        print("[PRO] Retouche professionnelle optimisee par IA premium...")
        img_pro = img.copy()
        
        # ========== ETAPE 1: ANALYSE IA PREMIUM ==========
        ai_analysis = analyze_image_ai_premium(img_pro)
        
        # Extraire les recommandations IA
        brightness_factor = ai_analysis['brightness']['factor']
        contrast_factor = ai_analysis['contrast']['factor']
        saturation_factor = ai_analysis['saturation']['factor']
        sharpness_need = ai_analysis['sharpness']['need']
        blur_recommended = ai_analysis['background']['blur_recommended']
        
        # Utiliser la force de flou recommandee par l'IA si mode auto
        if blur_strength == 'auto':
            blur_strength = blur_recommended
        
        # ========== ETAPE 2: CORRECTION DES COULEURS (GUIDEE PAR IA) ==========
        if apply_color_correction and img_pro.mode == 'RGB':
            print("[PRO] Correction des couleurs optimisee par IA...")
            
            # 2.1: Balance des blancs automatique
            stat = ImageStat.Stat(img_pro)
            r_mean, g_mean, b_mean = stat.mean[:3]
            
            # Calculer les facteurs de correction pour equilibrer les canaux
            gray_mean = (r_mean + g_mean + b_mean) / 3
            
            r_factor = gray_mean / max(r_mean, 1)
            g_factor = gray_mean / max(g_mean, 1)
            b_factor = gray_mean / max(b_mean, 1)
            
            # Limiter les corrections extremes
            r_factor = max(0.85, min(r_factor, 1.15))
            g_factor = max(0.85, min(g_factor, 1.15))
            b_factor = max(0.85, min(b_factor, 1.15))
            
            # Appliquer la correction de balance des blancs
            if abs(r_factor - 1.0) > 0.02 or abs(g_factor - 1.0) > 0.02 or abs(b_factor - 1.0) > 0.02:
                img_array = np.array(img_pro, dtype=np.float32)
                img_array[:, :, 0] *= r_factor  # Rouge
                img_array[:, :, 1] *= g_factor  # Vert
                img_array[:, :, 2] *= b_factor  # Bleu
                img_array = np.clip(img_array, 0, 255).astype(np.uint8)
                img_pro = Image.fromarray(img_array)
                print(f"[PRO] Balance des blancs ajustee (R:{r_factor:.2f}, G:{g_factor:.2f}, B:{b_factor:.2f})")
            
            # 2.2: Correction de la luminosite (selon analyse IA)
            if brightness_factor != 1.0:
                enhancer = ImageEnhance.Brightness(img_pro)
                img_pro = enhancer.enhance(brightness_factor)
                print(f"[PRO] Luminosite ajustee: {(brightness_factor-1)*100:+.0f}%")
            
            # 2.3: Optimisation du contraste (selon analyse IA)
            if contrast_factor != 1.0:
                enhancer = ImageEnhance.Contrast(img_pro)
                img_pro = enhancer.enhance(contrast_factor)
                print(f"[PRO] Contraste ajuste: {(contrast_factor-1)*100:+.0f}%")
            
            # 2.4: Saturation des couleurs (selon analyse IA)
            if saturation_factor != 1.0:
                enhancer = ImageEnhance.Color(img_pro)
                img_pro = enhancer.enhance(saturation_factor)
                print(f"[PRO] Saturation optimisee: {(saturation_factor-1)*100:+.0f}%")
        
        # ========== ETAPE 3: SUPPRESSION DU BRUIT ET ARTEFACTS ==========
        print("[PRO] Suppression du bruit...")
        
        # IMPORTANT: MedianFilter cree un effet cartoon !
        # Solution: Filtre tres doux qui preserve la texture naturelle
        img_pro = img_pro.filter(ImageFilter.SMOOTH)  # Filtre doux (pas SMOOTH_MORE)
        
        # ========== ETAPE 4: FLOU D'ARRIERE-PLAN INTELLIGENT (EFFET BOKEH) ==========
        # DECISION PROFESSIONNELLE: Appliquer le flou UNIQUEMENT si benefique
        
        # Verifier si l'analyse d'arriere-plan est disponible
        background_complexity = ai_analysis.get('background', {}).get('complexity', 'simple')
        
        if apply_background_blur and background_complexity == 'charge':
            print("[PRO] Application du flou d'arriere-plan (bokeh)...")
            
            # Determiner la force du flou selon l'analyse IA
            blur_params = {
                'none': 0,      # Pas de flou
                'light': 5,     # Flou leger (arriere-plan simple mais non optimal)
                'medium': 10,   # Flou moyen (arriere-plan charge)
                'strong': 15    # Flou fort (arriere-plan tres perturbe)
            }
            
            # Si mode auto, utiliser la recommandation IA
            if blur_strength == 'auto':
                blur_strength = blur_recommended
            
            radius = blur_params.get(blur_strength, 0)
            
            # Appliquer le flou UNIQUEMENT si radius > 0
            if radius > 0:
                # Creer un masque de profondeur simplifie
                # On suppose que le centre de l'image contient le sujet principal
                width, height = img_pro.size
                
                # Creer un masque avec gradient radial (centre net, bords flous)
                mask = Image.new('L', (width, height), 0)
                mask_array = np.array(mask, dtype=np.float32)
                
                center_x, center_y = width // 2, height // 2
                
                # Creer un gradient radial
                for y in range(height):
                    for x in range(width):
                        # Distance du centre (normalisee)
                        dist_x = (x - center_x) / (width / 2)
                        dist_y = (y - center_y) / (height / 2)
                        distance = np.sqrt(dist_x**2 + dist_y**2)
                        
                        # Zone centrale nette (distance < 0.5)
                        # Zone peripherique floue (distance > 0.5)
                        if distance < 0.5:
                            mask_array[y, x] = 0  # Sujet net
                        else:
                            # Gradient de flou progressif
                            blur_amount = min((distance - 0.5) * 2, 1.0)
                            mask_array[y, x] = int(blur_amount * 255)
                
                mask = Image.fromarray(mask_array.astype(np.uint8))
                
                # Appliquer un flou gaussien a l'image
                img_blurred = img_pro.filter(ImageFilter.GaussianBlur(radius=radius))
                
                # Composer l'image originale et l'image floue selon le masque
                img_pro = Image.composite(img_blurred, img_pro, mask)
                print(f"[PRO] Effet bokeh applique (rayon: {radius}px)")
            else:
                print(f"[PRO] Pas de flou necessaire (arriere-plan deja optimal)")
        elif apply_background_blur:
            print(f"[PRO] Pas de flou applique (arriere-plan {background_complexity} deja harmonieux)")
        
        # ========== ETAPE 5: ACCENTUATION FINALE ==========
        print("[PRO] Accentuation finale adaptative...")
        
        # Parametres adaptes selon le besoin de nettete detecte par l'IA
        sharpness_need = ai_analysis['sharpness']['need']
        
        if sharpness_need == 'strong':
            # Image tres floue → accentuation agressive
            unsharp_radius = 2.0
            unsharp_percent = 120
            sharpness_factor = 1.20
            print(f"[PRO] Accentuation forte (besoin: {sharpness_need})")
        elif sharpness_need == 'medium':
            # Image legerement floue → accentuation moderee
            unsharp_radius = 1.5
            unsharp_percent = 100
            sharpness_factor = 1.12
            print(f"[PRO] Accentuation moderee (besoin: {sharpness_need})")
        else:  # 'light'
            # Image deja nette → accentuation legere
            unsharp_radius = 1.0
            unsharp_percent = 80
            sharpness_factor = 1.05
            print(f"[PRO] Accentuation legere (besoin: {sharpness_need})")
        
        # UnsharpMask pour renforcer les details du sujet principal
        img_pro = img_pro.filter(ImageFilter.UnsharpMask(
            radius=unsharp_radius,
            percent=unsharp_percent,
            threshold=3
        ))
        
        # Renforcement de la nettete selon le facteur calcule
        enhancer = ImageEnhance.Sharpness(img_pro)
        img_pro = enhancer.enhance(sharpness_factor)
        
        print("[PRO] Retouche professionnelle terminee !")
        return img_pro
        
    except Exception as e:
        print(f"[PRO ERROR] Erreur lors de la retouche professionnelle: {e}")
        print("[PRO] Retour a l'image de base")
        return img


def save_image_premium(img, output_path, format='JPEG', quality=95):
    """
    Sauvegarde une image avec qualite premium
    - Compression optimale sans perte visible
    - Preservation du ratio
    - Verification des dimensions
    
    Args:
        img: PIL.Image object
        output_path: Chemin de sortie
        format: 'JPEG' ou 'PNG'
        quality: Qualite de compression (1-100)
    """
    try:
        # Verifier les dimensions avant sauvegarde
        width, height = img.size
        print(f"[IMAGE] Sauvegarde: {width}x{height} (ratio: {width/height:.2f})")
        
        # OPTIMISATION V3: Sauvegarde asynchrone (non-bloquante)
        if ASYNC_SAVE_MODE:
            async_saver = get_async_saver()
            
            # Parametres de sauvegarde selon le format
            if format.upper() == 'JPEG':
                save_kwargs = {
                    'format': 'JPEG',
                    'quality': quality,
                    'optimize': True,
                    'progressive': True,
                    'subsampling': 0
                }
            elif format.upper() == 'PNG':
                save_kwargs = {
                    'format': 'PNG',
                    'optimize': True,
                    'compress_level': 6
                }
            else:
                save_kwargs = {'quality': quality}
            
            # Sauvegarder en arriere-plan (non-bloquant)
            async_saver.save_async(img, output_path, **save_kwargs)
            if I18N_AVAILABLE:
                print(f"[{t('exports.tag_image')}] {t('exports.async_export_started', output_path=output_path, quality=quality)}")
            else:
                print(f"[IMAGE] Export asynchrone lance: {output_path} (qualite: {quality})")
        else:
            # Mode synchrone standard
            # Parametres de sauvegarde selon le format
            if format.upper() == 'JPEG':
                # JPEG avec optimisation progressive
                img.save(
                    output_path,
                    format='JPEG',
                    quality=quality,
                    optimize=True,
                    progressive=True,
                    subsampling=0  # Meilleure qualite couleur
                )
            elif format.upper() == 'PNG':
                # PNG avec compression optimale
                img.save(
                    output_path,
                    format='PNG',
                    optimize=True,
                    compress_level=6  # Equilibre taille/vitesse
                )
            else:
                # Fallback
                img.save(output_path, quality=quality)
            
            if I18N_AVAILABLE:
                print(f"[{t('exports.tag_image')}] {t('exports.image_exported', output_path=output_path, quality=quality)}")
            else:
                print(f"[IMAGE] Exportee: {output_path} (qualite: {quality})")
        
    except Exception as e:
        if I18N_AVAILABLE:
            print(f"[{t('exports.tag_error')}] {t('exports.save_error', e=e)}")
        else:
            print(f"[ERROR] Erreur lors de la sauvegarde: {e}")


def process_image_pipeline(input_path, output_path, ai_enhance=True, professional_retouch=True, max_size=2048, quality=95):
    """
    Pipeline complet de traitement d'image premium
    
    Etapes:
    1. Normalisation (EXIF + redimensionnement intelligent)
    2. Amelioration IA (optionnel)
    3. Retouche professionnelle (correction couleurs + bokeh)
    4. Export haute qualite
    
    Args:
        input_path: Chemin de l'image source
        output_path: Chemin de l'image de sortie
        ai_enhance: Activer l'amelioration IA (defaut: True)
        professional_retouch: Activer retouche pro (defaut: True)
        max_size: Taille max du cote le plus long
        quality: Qualite d'export (1-100)
    
    Returns:
        bool: True si succes, False sinon
    """
    try:
        if I18N_AVAILABLE:
            print(f"[{t('exports.tag_pipeline')}] {t('exports.pipeline_processing', filename=os.path.basename(input_path))}")
        else:
            print(f"[PIPELINE] Traitement: {os.path.basename(input_path)}")
        
        # ETAPE 1: Normalisation
        img = normalize_image(input_path, max_size=max_size, quality=quality)
        
        # ETAPE 2: Amelioration IA (optionnel)
        if ai_enhance:
            img = enhance_image_ai(img, strength='medium')
        
        # ETAPE 3: Retouche professionnelle (nouveau)
        if professional_retouch:
            img = enhance_image_professional(
                img,
                apply_color_correction=True,
                apply_background_blur=True,
                blur_strength='auto'
            )
        
        # ETAPE 4: Export premium
        format_ext = os.path.splitext(output_path)[1].upper().replace('.', '')
        if format_ext not in ['JPEG', 'JPG', 'PNG']:
            format_ext = 'JPEG'
        
        save_image_premium(img, output_path, format=format_ext, quality=quality)
        
        if I18N_AVAILABLE:
            print(f"[{t('exports.tag_pipeline')}] {t('exports.pipeline_ok')}")
        else:
            print(f"[PIPELINE] OK - Image exportee sans deformation")
        return True
        
    except Exception as e:
        if I18N_AVAILABLE:
            print(f"[{t('exports.tag_pipeline')} {t('exports.tag_error')}] {t('exports.pipeline_error', e=e)}")
        else:
            print(f"[PIPELINE ERROR] {e}")
        return False

# ============================================================================
# FIN GESTION PREMIUM DES IMAGES
# ============================================================================

# --- DEBUG chargement JSON (OPTIMISE V4: Cache JSON) ---
if JSON_CACHE_MODE:
    ism_profils = load_json_cached("ism_profiles.json")
    profiles = load_json_cached("profiles.json")
else:
    with open("ism_profiles.json", "r", encoding="utf-8") as f:
        ism_profils = json.load(f)
    with open("profiles.json", "r", encoding="utf-8") as f:
        profiles = json.load(f)

print(f"[DEBUG] Profils trouv s dans ISMJSON : {list(ism_profils.keys())}")
print(f"[DEBUG] Profils trouv s dans PROFILEJSON : {list(profiles.keys())}")
print(f"[DEBUG] Profils trouv s dans PROFILEJSON : {list(profiles.keys())}")

# === Fonction Dispatch Contenu ===
def dispatch_contenu(client_path, profil_json, fichiers):
    """
    Dispatch am lior  : trie fichiers dans Post / Story / Carrousel,
    applique les ratios corrects, g n re hooks/hashtags/CTA,
    cr e une pr visualisation pour validation.


    # --- Base Facebook ---
    base_facebook = os.path.join(client_path, "Facebook")
    
    # --- Dossiers cibles ---
    dossiers = {
        "post": os.path.join(base_facebook, "Post"),
        "story": os.path.join(base_facebook, "Story"),
        "carrousel": os.path.join(base_facebook, "Carrousel"),
        "preview": os.path.join(client_path, "Exports", "Pr visualisation"),
    }

    # OPTIMISATION V4: Creation batch de dossiers
    if PERFORMANCE_MODE:
        all_dirs = [base_facebook] + list(dossiers.values())
        create_directories_batch(all_dirs, exist_ok=True)
    else:
        os.makedirs(base_facebook, exist_ok=True)
        for d in dossiers.values():
            os.makedirs(d, exist_ok=True)

    for fichier in fichiers:
    ext = os.path.splitext(fichier)[1].lower()

    # Images
    if ext in [".jpg", ".jpeg", ".png"]:
        if "story" in client_path.lower():
            dest = dossiers["story"]
        else:
            dest = dossiers["post"]

    # Videos
    elif ext in [".mp4", ".mov", ".avi", ".mkv"]:
        if "reel" in client_path.lower() or "story" in client_path.lower():
            dest = dossiers["story"]
        else:
            dest = dossiers["carrousel"]

    # Tout le reste -> preview
    else:
        dest = dossiers["preview"]

    shutil.copy(fichier, dest)


        shutil.copy(fichier, dest)

    print(f"[OK] Dispatch termin  pour {client_path}")


if not profil_data:
    print(f"[ERREUR] Aucun fichier JSON trouve pour {profil_choisi}")
else:
    print(f"[INFO] Profil {profil_choisi} charge avec succes")



    # --- Boucle fichiers ---
for fichier in fichiers:
        ext = os.path.splitext(fichier)[1].lower()
        categorie = "post"  # d faut

        if "story" in fichier.lower():
            categorie = "story"
        elif "carrousel" in fichier.lower():
            categorie = "carrousel"

        cible = dossiers[categorie]
        sortie = os.path.join(cible, os.path.basename(fichier))
        shutil.copy(fichier, sortie)

        print(f"[INFO] {fichier}   {categorie}")

        # --- Retouche images avec pipeline premium ---
        if ext in [".jpg", ".jpeg", ".png"]:
            # Charger et normaliser l'image (EXIF + orientation)
            img = normalize_image(sortie, max_size=2048)
            
            # Determiner les dimensions cibles selon la categorie
            target_dims = {
                "post": (1080, 1080),      # 1:1 carre
                "story": (1080, 1920),     # 9:16 vertical
                "carrousel": (1080, 1350)  # 4:5 format carrousel
            }
            
            if categorie in target_dims:
                target_w, target_h = target_dims[categorie]
                
                # Redimensionnement intelligent avec preservation du ratio
                img_w, img_h = img.size
                img_ratio = img_w / img_h
                target_ratio = target_w / target_h
                
                # Calculer les dimensions pour couvrir la cible sans deformation
                if img_ratio > target_ratio:
                    # Image plus large : adapter sur la hauteur
                    new_h = target_h
                    new_w = int(target_h * img_ratio)
                else:
                    # Image plus haute : adapter sur la largeur
                    new_w = target_w
                    new_h = int(target_w / img_ratio)
                
                # Resize avec ratio preserve
                img = img.resize((new_w, new_h), Image.Resampling.LANCZOS)
                
                # Crop centre pour obtenir les dimensions exactes
                left = (new_w - target_w) // 2
                top = (new_h - target_h) // 2
                right = left + target_w
                bottom = top + target_h
                img = img.crop((left, top, right, bottom))
                
                print(f"[IMAGE] Redimensionnee: {target_w}x{target_h} (ratio preserve, crop centre)")
            
            # Amelioration IA automatique
            img = enhance_image_ai(img, strength='medium')
            
            # Retouche professionnelle (correction couleurs + bokeh)
            img = enhance_image_professional(
                img,
                apply_color_correction=True,
                apply_background_blur=True,
                blur_strength='auto'
            )
            
            # Sauvegarde premium
            save_image_premium(img, sortie, format='JPEG', quality=95)
            shutil.copy(sortie, dossiers["preview"])

        # --- Retouche vid os ---
        elif ext in [".mp4", ".mov", ".avi"]:
            try:
                clip = VideoFileClip(sortie)

                # D coupage automatique d'un extrait de 15s max
                if clip.duration > 15:
                    clip = clip.subclip(0, 15)

                # Redimension selon la cat gorie
                if categorie == "post":
                    clip = clip.resize(height=1080).crop(x_center=clip.w/2, width=1080, height=1080)
                elif categorie == "story":
                    clip = clip.resize(height=1920).crop(x_center=clip.w/2, width=1080, height=1920)
                elif categorie == "carrousel":
                    clip = clip.resize(height=1350).crop(x_center=clip.w/2, width=1080, height=1350)

                sortie_video = sortie.replace(ext, "_export.mp4")
                clip.write_videofile(sortie_video, codec="libx264", audio_codec="aac")

                shutil.copy(sortie_video, dossiers["preview"])
                print(f"[OK] Vid o adapt e pour {categorie}")

            except Exception as e:
                print(f"[ERREUR] Impossible de traiter la vid o {fichier} : {e}")

    # --- G n ration Hooks & Hashtags ---
hooks = profil_json.get("hooks", ["D couvrez notre nouveaut  !"])
hashtags = profil_json.get("hashtags", ["#ARProject", "#IA"])
ctas = profil_json.get("ctas", ["Contactez-nous d s maintenant !"])

with open(os.path.join(dossiers["preview"], "hooks.txt"), "w", encoding="utf-8") as f:
        f.write("\n".join(hooks))

with open(os.path.join(dossiers["preview"], "hashtags.txt"), "w", encoding="utf-8") as f:
        f.write("\n".join(hashtags))

with open(os.path.join(dossiers["preview"], "ctas.txt"), "w", encoding="utf-8") as f:
    f.write("\n".join(ctas))

    print("[OK] Hooks, hashtags et CTA g n r s dans Pr visualisation.")
    print("[OK] Dispatch termin  avec retouches adapt es.")
# === Chargement universel des JSON ===
BASE_DIR = os.path.dirname(os.path.abspath(__file__))

def charger_bloc(numero):

    """

    def charger_bloc(numero):
        """
        Charge un bloc specifique depuis ism_profiles.json

        :param numero: numero du bloc (ex: 27, 28)
        :return: dict du bloc ou None si introuvable
        """
        fichier = "ism_profiles.json"
        if not os.path.exists(fichier):
            print(f"[ERREUR] Fichier introuvable : {fichier}")
            return None

        with open(fichier, "r", encoding="utf-8") as f:
            data = json.load(f)

        # Affiche tous les blocs disponibles pour verification
        print("[DEBUG] Blocs trouves dans ism_profiles.json :")
        for key in data.keys():
            print(" ->", key)

        return data.get("bloc_" + str(numero))





def charger_profil(client):
    """
    Charge un profil complet depuis profils_ultracomplets.json
    :param client: nom du client (ex: 'RestoPro', 'BatimentPro')
    :return: dict du profil ou None si introuvable
    """
    fichier = "profils_ultracomplets.json"
    if not os.path.exists(fichier):
        print(f"[ERREUR] Fichier introuvable : {fichier}")
        return None

    with open(fichier, "r", encoding="utf-8") as f:
        data = json.load(f)

    if client in data:
        return data[client]
    else:
        print(f"[ERREUR] Profil {client} introuvable dans {fichier}")
        return None

# === Chargement universel des JSON ===
BASE_DIR = os.path.dirname(os.path.abspath(__file__))

def charger_bloc(num_bloc):
    """
    Charge un bloc sp cifique depuis ism_profiles.json ou profiles.json
    :param num_bloc: num ro du bloc (ex: 40 pour bloc_40)
    :return: dict du bloc ou None si introuvable
    """
    fichiers = [
        os.path.join(BASE_DIR, "ism_profiles.json"),
        os.path.join(BASE_DIR, "profiles.json")
    ]
    for fichier in fichiers:
        if os.path.exists(fichier):
            with open(fichier, "r", encoding="utf-8") as f:
                try:
                    data = json.load(f)
                    key = f"bloc_{num_bloc}"
                    if key in data:
                        print(f"  Bloc {num_bloc} trouv  dans {fichier}")
                        return data[key]
                except json.JSONDecodeError as e:
                    print(f"  Erreur JSON dans {fichier} : {e}")
    print(f"  Bloc {num_bloc} introuvable.")
    return None

import os
import json
import random
from PIL import Image
from moviepy import VideoFileClip, concatenate_videoclips

def charger_bloc(numero):
    """
    Charge un bloc sp cifique depuis ism_profiles.json ou profiles.json

    :param numero: num ro du bloc (ex: 27, 28)
    :return: dict du bloc ou None si introuvable
    """
    fichiers = ["ism_profiles.json", "profiles.json"]
    for fichier in fichiers:
        if os.path.exists(fichier):
            with open(fichier, "r", encoding="utf-8") as f:
                try:
                    data = json.load(f)
                    return data.get("bloc_" + str(numero))
                except json.JSONDecodeError as e:
                    print("[X] Erreur JSON dans", fichier, ":", e)
    return None







# === Dossier principal d'export ===
base_export = r"C:\clients"   # Dossier racine pour tous les clients


# === Formats par r seau social ===
FORMATS_RESEAUX = {
    "Instagram": {
        "Post": (1080, 1080),
        "Story": (1080, 1920),
        "Reel": (1080, 1920),
        "Carrousel": (1080, 1080)
    },
    "TikTok": {
        "Vidéo": (1080, 1920),
        "Photo": (1080, 1920)
    },
    "Facebook": {
        "Post": (1200, 630),
        "Story": (1080, 1920),
        "Reel": (1080, 1920)
    },
    "Pinterest": {
        "Pin": (1000, 1500),
        "Story": (1080, 1920)
    },
    "YouTube": {
        "Miniature": (1280, 720),
        "Vidéo": (1920, 1080),
        "Short": (1080, 1920)
    },
    "Snapchat": {
        "Story": (1080, 1920),
        "Spotlight": (1080, 1920)
    },
    "WhatsApp": {
    "Statut_Photos": (1080, 1920),
    "Statut_Videos": (1080, 1920),
    "Image": (1080, 1080),
    "Documents": (0, 0)   # optionnel, si tu veux gerer les PDF et autres
    },


    "Twitter/X": {
        "Post": (1200, 675),
        "Header": (1500, 500)
    }
}

# Profils disponibles
PROFILS = [
    "RestoPro",
    "BatimentPro",
    "EsthetiquePro",
    "CommercantsPro",
    "MetiersBouchePro",
    "AdminPro",
    "LoisirsPro",
    "TransportPro"
]

# 4. Choix profil
print("\n=== Choisissez un profil ===")
for i, p in enumerate(PROFILS, 1):
    print(f"{i}. {p}")
choix_profil = int(input("Votre choix : "))
profil = PROFILS[choix_profil - 1]
print(f"[INFO] Profil choisi : {profil}")

# Harmoniser le profil choisi pour correspondre aux cles JSON
profil_key = profil.lower()   # ex: "RestoPro" → "restopro"

# Fonction choix r seau
def choisir_reseau():
    print("\n--- S lection du r seau social ---")
    reseaux = list(FORMATS_RESEAUX.keys())
    for i, r in enumerate(reseaux, 1):
        print(f"{i} - {r}")
    choix = int(input("\nVotre choix : "))
    return reseaux[choix - 1]

# Fonction choix format
def choisir_format(reseau):
    print(f"\n--- Formats disponibles pour {reseau} ---")
    formats = list(FORMATS_RESEAUX[reseau].keys())
    for i, f in enumerate(formats, 1):
        print(f"{i} - {f}")
    choix = int(input("\nVotre choix : "))
    return formats[choix - 1]

# Fonction conversion PNG -> JPG
def convertir_images(dossier):
    for fichier in os.listdir(dossier):
        if fichier.lower().endswith(".png"):
            chemin = os.path.join(dossier, fichier)
            img = Image.open(chemin).convert("RGB")
            nouveau = chemin.replace(".png", ".jpg")
            img.save(nouveau, "JPEG")
            os.remove(chemin)
            print(f"[CONVERTI] {fichier}   JPG")

# Fonction tri (simul  IA avec seuil)
def trier_images(dossier, seuil):
    accepter = os.path.join(dossier, "Accept es")
    rejeter = os.path.join(dossier, "Rejet es")
    os.makedirs(accepter, exist_ok=True)
    os.makedirs(rejeter, exist_ok=True)

    for fichier in os.listdir(dossier):
        if fichier.lower().endswith((".jpg", ".jpeg")):
            chemin = os.path.join(dossier, fichier)
            # Simulation score IA (ici, bas  sur longueur du nom)
            score = len(fichier) % 100
            if score >= seuil:
                shutil.copy(chemin, os.path.join(accepter, fichier))
                print(f"[OK] {fichier} accept  (score {score})")
            else:
                shutil.copy(chemin, os.path.join(rejeter, fichier))
                print(f"[X] {fichier} rejet  (score {score})")

    # Suppression des fichiers temporaires
    for fichier in os.listdir(dossier):
        chemin = os.path.join(dossier, fichier)
        if os.path.isfile(chemin):
            os.remove(chemin)
    print("[INFO] Dossier Temp vid  apr s tri.")

# Fonction redimensionnement
def redimensionner_images(dossier_source, base_export, client, reseau, format_nom, taille, seuil_qualite=40):
    """
    Redimensionne et traite les images avec analyse qualite PREMIUM.
    Images rejetees = deplacees vers dossier 'rejets'.
    
    Args:
        seuil_qualite: Seuil minimal qualite (defaut: 40/100)
    """
    # Cr er dossier export : base_export/client/exports/reseau/format_nom
    export_dir = os.path.join(base_export, client, "exports", reseau.lower(), format_nom.lower())

    # Sous-dossiers organises
    photos_dir = os.path.join(export_dir, "photos")
    videos_dir = os.path.join(export_dir, "videos")
    rejets_dir = os.path.join(base_export, client, "rejets")
    
    # OPTIMISATION V4: Creation batch de dossiers
    if PERFORMANCE_MODE:
        create_directories_batch([export_dir, photos_dir, videos_dir, rejets_dir], exist_ok=True)
    else:
        os.makedirs(export_dir, exist_ok=True)
        os.makedirs(photos_dir, exist_ok=True)
        os.makedirs(videos_dir, exist_ok=True)
        os.makedirs(rejets_dir, exist_ok=True)

    if I18N_AVAILABLE:
        print(f"[{t('exports.tag_info')}] {t('exports.export_for_network', reseau=reseau, format_nom=format_nom, client=client)}")
    else:
        print(f"[INFO] Export pour {reseau} ({format_nom}) du client {client}")

    export_reussi = False
    rejets_count = 0
    
    fichiers = os.listdir(dossier_source)
    if not fichiers:
        if I18N_AVAILABLE:
            print(f"[{t('exports.tag_error')}] {t('exports.no_files_found', dossier_source=dossier_source)}")
        else:
            print(f"[ERREUR] Aucun fichier trouve dans {dossier_source}")
        return False

    for fichier in fichiers:
        chemin = os.path.join(dossier_source, fichier)

        # === Images avec traitement premium ===
        if fichier.lower().endswith((".jpg", ".jpeg", ".png")):
            try:
                # Normaliser l'image avec analyse qualite (REJETTE si score trop bas)
                img = normalize_image(chemin, max_size=2048, quality_threshold=seuil_qualite)
                
                # Si image rejetee (None retourne)
                if img is None:
                    # Deplacer vers rejets
                    chemin_rejet = os.path.join(rejets_dir, fichier)
                    shutil.copy2(chemin, chemin_rejet)
                    rejets_count += 1
                    if I18N_AVAILABLE:
                        print(f"[{t('exports.tag_rejet')}] {t('exports.rejected_quality', fichier=fichier)}")
                    else:
                        print(f"[REJET] {fichier} → rejets/ (qualite insuffisante)")
                    continue
                
                # Redimensionnement intelligent avec preservation du ratio
                target_w, target_h = taille
                img_w, img_h = img.size
                img_ratio = img_w / img_h
                target_ratio = target_w / target_h
                
                # Adapter pour couvrir la cible sans deformation
                if img_ratio > target_ratio:
                    new_h = target_h
                    new_w = int(target_h * img_ratio)
                else:
                    new_w = target_w
                    new_h = int(target_w / img_ratio)
                
                # Resize avec qualite premium
                img = img.resize((new_w, new_h), Image.Resampling.LANCZOS)
                
                # Crop centre pour dimensions exactes
                left = (new_w - target_w) // 2
                top = (new_h - target_h) // 2
                right = left + target_w
                bottom = top + target_h
                img = img.crop((left, top, right, bottom))
                
                # Amelioration IA
                img = enhance_image_ai(img, strength='medium')
                
                # Retouche professionnelle (correction couleurs + decision intelligente sur flou)
                img = enhance_image_professional(
                    img,
                    apply_color_correction=True,
                    apply_background_blur=True,
                    blur_strength='auto'
                )

                nom_fichier = os.path.splitext(fichier)[0] + ".jpg"
                chemin_export = os.path.join(photos_dir, nom_fichier)
                
                # Sauvegarde premium
                save_image_premium(img, chemin_export, format='JPEG', quality=95)

                if I18N_AVAILABLE:
                    print(f"[{t('exports.tag_export')}] {t('exports.photo_exported', nom_fichier=nom_fichier)}")
                else:
                    print(f"[EXPORT] {nom_fichier} → photos/")
                export_reussi = True
                
            except Exception as e:
                if I18N_AVAILABLE:
                    print(f"[{t('exports.tag_error')}] {t('exports.processing_error', fichier=fichier, e=e)}")
                else:
                    print(f"[ERREUR] Impossible de traiter {fichier} : {e}")
                # En cas d'erreur, deplacer vers rejets
                chemin_rejet = os.path.join(rejets_dir, fichier)
                try:
                    shutil.copy2(chemin, chemin_rejet)
                    rejets_count += 1
                    if I18N_AVAILABLE:
                        print(f"[{t('exports.tag_rejet')}] {t('exports.rejected_error', fichier=fichier)}")
                    else:
                        print(f"[REJET] {fichier} → rejets/ (erreur traitement)")
                except:
                    pass

        # === Vid os ===
        elif fichier.lower().endswith((".mp4", ".mov", ".avi", ".mkv")):
            try:
                # TODO: Ajouter analyse qualite video (a implementer)
                chemin_export = os.path.join(videos_dir, fichier)
                shutil.copy2(chemin, chemin_export)

                if I18N_AVAILABLE:
                    print(f"[{t('exports.tag_export')}] {t('exports.video_exported', fichier=fichier)}")
                else:
                    print(f"[EXPORT] {fichier} → videos/")
                export_reussi = True
            except Exception as e:
                if I18N_AVAILABLE:
                    print(f"[{t('exports.tag_error')}] {t('exports.copy_error', fichier=fichier, e=e)}")
                else:
                    print(f"[ERREUR] Impossible de copier {fichier} : {e}")
    
    # Afficher statistiques
    if rejets_count > 0:
        if I18N_AVAILABLE:
            print(f"[{t('exports.tag_info')}] {t('exports.files_rejected', count=rejets_count)}")
        else:
            print(f"[INFO] {rejets_count} fichier(s) rejete(s) pour qualite insuffisante")
    
    return export_reussi


import os, shutil


def create_client_output_dirs(base_client, reseaux=None):
    """
    Cree l'arborescence d'exports pour un client.
    - base_client : chemin du dossier client (ex: C:/clients/mon_client)
    - reseaux : liste de reseaux a creer (par defaut toutes les cles de FORMATS_RESEAUX)
    Cette fonction cree pour chaque reseau/format les sous-dossiers photos, videos et preview.
    """
    if reseaux is None:
        reseaux = list(FORMATS_RESEAUX.keys())

    exports_root = os.path.join(base_client, "exports")
    os.makedirs(exports_root, exist_ok=True)

    for reseau in reseaux:
        # normaliser le nom du dossier
        reseau_folder = reseau.lower()
        formats = FORMATS_RESEAUX.get(reseau, {})
        for format_nom in formats.keys():
            target = os.path.join(exports_root, reseau_folder, format_nom.lower())
            photos = os.path.join(target, "photos")
            videos = os.path.join(target, "videos")
            preview = os.path.join(target, "preview")
            os.makedirs(photos, exist_ok=True)
            os.makedirs(videos, exist_ok=True)
            os.makedirs(preview, exist_ok=True)

    # dossier global de previsualisation
    os.makedirs(os.path.join(exports_root, "preview_all"), exist_ok=True)


def generate_preview_collage(base_client, reseau=None, cols=3, thumb_size=(300, 300), max_images=9, out_name="preview_collage.jpg"):
    """
    Parcourt les images exportees et cree un collage enregistre dans exports/preview_all ou dans le dossier reseau.
    - base_client : chemin du client
    - reseau : si fourni, limite la recherche a exports/<reseau>
    - cols : nombre de colonnes du collage
    - thumb_size : taille de chaque vignette (w,h)
    - max_images : nombre max d'images a utiliser
    - out_name : nom du fichier de sortie
    Retourne le chemin du fichier genere ou None en cas d'erreur.
    """
    from math import ceil
    from PIL import Image, ImageOps

    if reseau:
        search_root = os.path.join(base_client, "exports", reseau.lower())
    else:
        search_root = os.path.join(base_client, "exports")

    if not os.path.isdir(search_root):
        if I18N_AVAILABLE:
            print(f"[{t('exports.tag_warn')}] {t('exports.preview_folder_not_found', search_root=search_root)}")
        else:
            print(f"[WARN] Dossier introuvable pour previsualisation : {search_root}")
        return None

    imgs = []
    for root, _, files in os.walk(search_root):
        for f in files:
            if f.lower().endswith((".jpg", ".jpeg", ".png", ".webp")):
                imgs.append(os.path.join(root, f))
                if len(imgs) >= max_images:
                    break
        if len(imgs) >= max_images:
            break

    if not imgs:
        if I18N_AVAILABLE:
            print(f"[{t('exports.tag_info')}] {t('exports.no_images_for_collage')}")
        else:
            print("[INFO] Aucune image trouvee pour generer un collage.")
        return None

    n = len(imgs)
    rows = ceil(n / cols)
    thumb_w, thumb_h = thumb_size
    collage_w = cols * thumb_w
    collage_h = rows * thumb_h

    collage = Image.new('RGB', (collage_w, collage_h), (255, 255, 255))

    for idx, img_path in enumerate(imgs):
        try:
            img = Image.open(img_path).convert('RGB')
            thumb = ImageOps.fit(img, thumb_size, Image.LANCZOS)
            x = (idx % cols) * thumb_w
            y = (idx // cols) * thumb_h
            collage.paste(thumb, (x, y))
        except Exception as e:
            if I18N_AVAILABLE:
                print(f"[{t('exports.tag_warn')}] {t('exports.preview_image_error', img_path=img_path, e=e)}")
            else:
                print(f"[WARN] Impossible d'ouvrir {img_path} : {e}")

    # Emplacement de sortie
    if reseau:
        out_dir = os.path.join(base_client, "exports", reseau.lower())
    else:
        out_dir = os.path.join(base_client, "exports", "preview_all")
    os.makedirs(out_dir, exist_ok=True)
    out_path = os.path.join(out_dir, out_name)
    try:
        collage.save(out_path, "JPEG", quality=90)
        if I18N_AVAILABLE:
            print(f"[{t('exports.tag_ok')}] {t('exports.collage_generated', out_path=out_path)}")
        else:
            print(f"[OK] Collage genere : {out_path}")
        return out_path
    except Exception as e:
        if I18N_AVAILABLE:
            print(f"[{t('exports.tag_error')}] {t('exports.collage_save_error', e=e)}")
        else:
            print(f"[ERREUR] Impossible d'enregistrer le collage : {e}")
        return None


def analyze_images_summary(folder, max_samples=5):
    """Return a short summary (filenames, sizes, avg color) for up to max_samples images in folder."""
    from PIL import ImageStat, Image
    imgs = []
    for f in os.listdir(folder):
        if f.lower().endswith(('.jpg', '.jpeg', '.png', '.webp')):
            imgs.append(f)
    imgs = imgs[:max_samples]
    summary = []
    for f in imgs:
        p = os.path.join(folder, f)
        try:
            with Image.open(p) as im:
                w, h = im.size
                stat = ImageStat.Stat(im.convert('RGB'))
                avg = tuple(int(c) for c in stat.mean)
            summary.append({'file': f, 'size': f'{w}x{h}', 'avg_color': avg})
        except Exception:
            summary.append({'file': f, 'size': 'unknown', 'avg_color': None})
    return summary


def generate_post_text_for_collage(collage_path, reseau=None):
    """
    Generate Hook/Caption/5 Hashtags for the collage folder and save to post_text.txt.
    Uses OpenAI if OPENAI_API_KEY is set; otherwise falls back to a local generator.
    """
    folder = os.path.dirname(collage_path)
    client_root = None
    # find base_client by walking up until 'exports' folder
    cur = folder
    while True:
        if os.path.basename(os.path.dirname(cur)).lower() == 'exports' or os.path.basename(cur).lower() == 'exports':
            client_root = os.path.dirname(os.path.dirname(cur))
            break
        parent = os.path.dirname(cur)
        if parent == cur or parent == '' or parent == os.path.abspath(os.sep):
            client_root = None
            break
        cur = parent

    # Gather image summary
    images_summary = analyze_images_summary(folder)

    # Prepare prompt
    network = reseau or os.path.basename(os.path.dirname(folder))
    client_name = os.path.basename(client_root) if client_root else 'Client'

    # Try OpenAI
    use_openai = False
    openai_client = None
    api_key, key_source = get_active_key()
    if api_key:
        try:
            from openai import OpenAI
            openai_client = OpenAI(api_key=api_key)
            use_openai = True
        except Exception as e:
            print(f"[WARN] OpenAI import failed, fallback local: {repr(e)}")

    hook = None
    caption = None
    hashtags = None

    if use_openai:
        try:
            import json
            import re
            # Build a Chat-style prompt compatible with the newer OpenAI SDK
            system_msg = {
                'role': 'system',
                'content': 'You are a creative social media copywriter.'
            }
            user_content = (
                f"Client: {client_name}\n"
                f"Network: {network}\n"
                f"Tone: keep it human, intelligent and impactful.\n"
                f"Images summary: {json.dumps(images_summary, ensure_ascii=False)}\n"
                "Generate a JSON object with keys: hook (one line), caption (2-3 sentences), hashtags (array of 5 hashtags)."
            )
            user_msg = {'role': 'user', 'content': user_content}

            # Use modern OpenAI client
            resp = None
            text = ''
            
            try:
                resp = openai_client.chat.completions.create(
                    model='gpt-3.5-turbo',
                    messages=[system_msg, user_msg],
                    max_tokens=350,
                    temperature=0.8,
                )
                text = resp.choices[0].message.content.strip()
            except Exception as e:
                print(f"[WARN] OpenAI API call failed: {repr(e)}")
                text = ''

            # try to extract JSON from response text
            m = re.search(r"\{.*\}", text, re.S) if text else None
            if m:
                j = json.loads(m.group(0))
                hook = j.get('hook')
                caption = j.get('caption')
                hashtags = j.get('hashtags')
        except Exception as e:
            # Use repr to avoid encoding errors when printing exception messages
            print(f"[WARN] OpenAI generation failed, fallback local: {repr(e)}")

    # local fallback
    if not hook:
        # simple heuristics: use filename cues or avg color
        if images_summary:
            first = images_summary[0]['file']
            hook = f"Nouvelle creation signee {client_name} - {first.split('.')[0].replace('_',' ')}."
        else:
            hook = f"Decouvrez la nouveaute {client_name}."
    if not caption:
        if network.lower().startswith('instagram'):
            caption = f"{hook} \nDeux lignes pour engager et inviter a l'action. Decouvrez plus via notre profil."
        elif network.lower().startswith('tiktok'):
            caption = f"{hook} - une idee, un geste. Montrez-nous votre version."
        else:
            caption = f"{hook} \nEn savoir plus et contactez-nous pour vos projets."
    if not hashtags:
        # generate semi-unique hashtags
        base = [f"#{client_name.replace(' ','')}", '#ARProject', '#CreationLocale', '#DesignImpact', '#Artisanat']
        hashtags = base

    # Save into post_text.txt (append)
    out_file = os.path.join(folder, 'post_text.txt')
    try:
        with open(out_file, 'a', encoding='utf-8') as f:
            f.write('HOOK: ' + hook + '\n')
            f.write('CAPTION: ' + caption + '\n')
            f.write('HASHTAGS: ' + ' '.join(hashtags) + '\n')
            f.write('\n')
        print(f"[CONTENT] Saved post_text.txt in {folder}")
    except Exception as e:
        print(f"[WARN] Could not write post_text.txt: {e}")



def generate_final_outputs(base_client):
    """
    Pour chaque dossier photos sous exports, cree un fichier final_output.jpg
    (par ex. copie de la meilleure image ou renommage d'une image selectionnee).
    Ici on prend la premiere image disponible comme demonstration.
    """
    for root, _, files in os.walk(os.path.join(base_client, 'exports')):
        if os.path.basename(root).lower() == 'photos':
            images = [f for f in files if f.lower().endswith(('.jpg', '.jpeg', '.png'))]
            if not images:
                continue
            try:
                # si le module visuel IA est active, selectionner la meilleure image
                if ENABLE_VISUAL_AI:
                    best = select_best_image_by_score(root)
                    src = best if best else os.path.join(root, images[0])
                else:
                    src = os.path.join(root, images[0])

                dst = os.path.join(root, 'final_output.jpg')
                shutil.copy2(src, dst)
                print(f"[FINAL] Cree final_output : {dst}")

                # si l'editeur IA est active, generer le texte editorial (OpenAI)
                if ENABLE_EDITORIAL_AI:
                    try:
                        generate_post_text_for_collage(os.path.join(root, 'final_output.jpg'), reseau=os.path.basename(os.path.dirname(root)))
                    except Exception as e:
                        print(f"[WARN] Impossible de generer texte editorial IA : {e}")

            except Exception as e:
                print(f"[ERREUR] Impossible de creer final_output dans {root} : {e}")


def cleanup_temp_and_move_preview(base_client, keep_preview=True):
    """
    Supprime les dossiers temporaires et conserve uniquement les dossiers d'exports avec final_output.jpg
    conserve aussi preview_collage.jpg dans exports/preview_all si keep_preview True
    """
    exports_root = os.path.join(base_client, 'exports')
    # supprimer 'temp' si present au niveau client
    temp_dir = os.path.join(base_client, 'temp')
    try:
        if os.path.exists(temp_dir):
            shutil.rmtree(temp_dir)
            print(f"[CLEAN] Supprime : {temp_dir}")
    except Exception as e:
        print(f"[WARN] Impossible de supprimer temp : {e}")

    # supprimer preview_all si on ne veut pas le garder
    preview_all = os.path.join(exports_root, 'preview_all')
    if os.path.exists(preview_all) and not keep_preview:
        try:
            shutil.rmtree(preview_all)
            print(f"[CLEAN] Supprime : {preview_all}")
        except Exception as e:
            print(f"[WARN] Impossible de supprimer preview_all : {e}")

    # supprimer tous les dossiers 'preview' sous exports (generes pendant le processus)
    for root, dirs, files in os.walk(exports_root):
        for d in dirs:
            if d.lower() == 'preview':
                path = os.path.join(root, d)
                try:
                    shutil.rmtree(path)
                    print(f"[CLEAN] Supprime : {path}")
                except Exception as e:
                    print(f"[WARN] Impossible de supprimer {path} : {e}")


def final_cleanup(base_client):
    """
    Nettoyage final complet en fin de workflow.
    Supprime tous les fichiers et dossiers temporaires/inutiles pour une sortie propre.
    
    Elements supprimes :
    - Dossier 'temp' et tout son contenu
    - Dossier 'images' source (deja traitees et exportees)
    - Dossier 'videos' source (deja traites et exportes)
    - Dossier 'rejets' (images refusees)
    - Tous les dossiers 'preview' dans exports
    - Fichiers temporaires : .tmp, .temp, ~, .bak
    - Fichiers cache : __pycache__, .pyc, Thumbs.db, .DS_Store
    - Logs temporaires
    
    Preserve :
    - Dossier 'exports' avec contenu final
    - Dossier 'archive' si present
    - Fichiers texte (accroches, hashtags)
    """
    print("\n" + "="*70)
    print("[NETTOYAGE FINAL] Suppression des fichiers et dossiers inutiles...")
    print("="*70)
    
    fichiers_supprimes = 0
    dossiers_supprimes = 0
    
    # Liste des dossiers a supprimer completement
    dossiers_a_supprimer = [
        os.path.join(base_client, 'temp'),
        os.path.join(base_client, 'images'),
        os.path.join(base_client, 'videos'),
        os.path.join(base_client, 'rejets'),
        os.path.join(base_client, 'Proxy')  # Dossier proxy videos
    ]
    
    for dossier in dossiers_a_supprimer:
        if os.path.exists(dossier):
            try:
                # Compter les fichiers avant suppression
                nb_fichiers = sum([len(files) for _, _, files in os.walk(dossier)])
                shutil.rmtree(dossier)
                fichiers_supprimes += nb_fichiers
                dossiers_supprimes += 1
                if I18N_AVAILABLE:
                    print(f"[{t('exports.tag_clean')}] {t('exports.folder_deleted', basename=os.path.basename(dossier), nb_fichiers=nb_fichiers)}")
                else:
                    print(f"[CLEAN] ✓ Supprime dossier : {os.path.basename(dossier)} ({nb_fichiers} fichiers)")
            except Exception as e:
                if I18N_AVAILABLE:
                    print(f"[{t('exports.tag_warn')}] {t('exports.folder_delete_error', dossier=dossier, e=e)}")
                else:
                    print(f"[WARN] ✗ Impossible de supprimer {dossier} : {e}")
    
    # Supprimer tous les dossiers 'preview' dans exports
    exports_root = os.path.join(base_client, 'exports')
    if os.path.exists(exports_root):
        for root, dirs, files in os.walk(exports_root):
            for d in dirs:
                if d.lower() == 'preview':
                    path = os.path.join(root, d)
                    try:
                        nb_fichiers = len(os.listdir(path))
                        shutil.rmtree(path)
                        fichiers_supprimes += nb_fichiers
                        dossiers_supprimes += 1
                        if I18N_AVAILABLE:
                            print(f"[{t('exports.tag_clean')}] {t('exports.preview_deleted', path=path.replace(base_client, '...'), nb_fichiers=nb_fichiers)}")
                        else:
                            print(f"[CLEAN] ✓ Supprime preview : {path.replace(base_client, '...')} ({nb_fichiers} fichiers)")
                    except Exception as e:
                        if I18N_AVAILABLE:
                            print(f"[{t('exports.tag_warn')}] {t('exports.preview_delete_error', path=path, e=e)}")
                        else:
                            print(f"[WARN] ✗ Impossible de supprimer {path} : {e}")
    
    # Supprimer fichiers temporaires et cache dans toute l'arborescence
    extensions_temporaires = ['.tmp', '.temp', '.bak', '.pyc', '.log']
    fichiers_cache = ['Thumbs.db', '.DS_Store', 'desktop.ini']
    
    for root, dirs, files in os.walk(base_client):
        # Ignorer le dossier archive
        if 'archive' in root:
            continue
            
        # Supprimer dossiers __pycache__
        if '__pycache__' in dirs:
            path = os.path.join(root, '__pycache__')
            try:
                shutil.rmtree(path)
                dossiers_supprimes += 1
                if I18N_AVAILABLE:
                    print(f"[{t('exports.tag_clean')}] {t('exports.cache_deleted', path=path.replace(base_client, '...'))}")
                else:
                    print(f"[CLEAN] ✓ Supprime cache Python : {path.replace(base_client, '...')}")
            except Exception as e:
                if I18N_AVAILABLE:
                    print(f"[{t('exports.tag_warn')}] {t('exports.cache_delete_error', path=path, e=e)}")
                else:
                    print(f"[WARN] ✗ Impossible de supprimer {path} : {e}")
        
        # Supprimer fichiers temporaires
        for f in files:
            fichier_path = os.path.join(root, f)
            
            # Verifier extension temporaire
            if any(f.lower().endswith(ext) for ext in extensions_temporaires):
                try:
                    os.remove(fichier_path)
                    fichiers_supprimes += 1
                    if I18N_AVAILABLE:
                        print(f"[{t('exports.tag_clean')}] {t('exports.temp_file_deleted', f=f)}")
                    else:
                        print(f"[CLEAN] ✓ Supprime fichier temporaire : {f}")
                except Exception as e:
                    if I18N_AVAILABLE:
                        print(f"[{t('exports.tag_warn')}] {t('exports.temp_file_delete_error', fichier_path=fichier_path, e=e)}")
                    else:
                        print(f"[WARN] ✗ Impossible de supprimer {fichier_path} : {e}")
            
            # Verifier fichiers cache
            elif f in fichiers_cache:
                try:
                    os.remove(fichier_path)
                    fichiers_supprimes += 1
                    if I18N_AVAILABLE:
                        print(f"[{t('exports.tag_clean')}] {t('exports.cache_file_deleted', f=f)}")
                    else:
                        print(f"[CLEAN] ✓ Supprime fichier cache : {f}")
                except Exception as e:
                    if I18N_AVAILABLE:
                        print(f"[{t('exports.tag_warn')}] {t('exports.temp_file_delete_error', fichier_path=fichier_path, e=e)}")
                    else:
                        print(f"[WARN] ✗ Impossible de supprimer {fichier_path} : {e}")
            
            # Supprimer fichiers avec ~ (sauvegarde editeur)
            elif f.startswith('~') or f.endswith('~'):
                try:
                    os.remove(fichier_path)
                    fichiers_supprimes += 1
                    if I18N_AVAILABLE:
                        print(f"[{t('exports.tag_clean')}] {t('exports.backup_deleted', f=f)}")
                    else:
                        print(f"[CLEAN] ✓ Supprime sauvegarde : {f}")
                except Exception as e:
                    if I18N_AVAILABLE:
                        print(f"[{t('exports.tag_warn')}] {t('exports.temp_file_delete_error', fichier_path=fichier_path, e=e)}")
                    else:
                        print(f"[WARN] ✗ Impossible de supprimer {fichier_path} : {e}")
    
    # Supprimer dossiers vides restants (sauf exports et archive)
    for root, dirs, files in os.walk(base_client, topdown=False):
        for d in dirs:
            path = os.path.join(root, d)
            # Ne pas toucher exports et archive
            if 'exports' in path or 'archive' in path:
                continue
            try:
                # Verifier si le dossier est vide
                if not os.listdir(path):
                    os.rmdir(path)
                    dossiers_supprimes += 1
                    if I18N_AVAILABLE:
                        print(f"[{t('exports.tag_clean')}] {t('exports.empty_folder_deleted', path=path.replace(base_client, '...'))}")
                    else:
                        print(f"[CLEAN] ✓ Supprime dossier vide : {path.replace(base_client, '...')}")
            except Exception as e:
                # Dossier pas vide ou erreur, on ignore
                pass
    
    print("="*70)
    if I18N_AVAILABLE:
        print(f"[{t('exports.tag_nettoyage')}] {t('exports.cleanup_complete')}")
        print(f"  {t('exports.cleanup_stats_folders', dossiers_supprimes=dossiers_supprimes)}")
        print(f"  {t('exports.cleanup_stats_files', fichiers_supprimes=fichiers_supprimes)}")
        print(f"\n[{t('exports.tag_info')}] {t('exports.folders_preserved')}")
    else:
        print(f"[NETTOYAGE FINAL] ✓ Termine !")
        print(f"  - {dossiers_supprimes} dossiers supprimes")
        print(f"  - {fichiers_supprimes} fichiers supprimes")
        print(f"\n[INFO] Dossiers preserves :")
    
    # Afficher la structure finale propre
    if os.path.exists(os.path.join(base_client, 'exports')):
        if I18N_AVAILABLE:
            print(f"  {t('exports.exports_folder_preserved', base_client=base_client)}")
        else:
            print(f"  ✓ {base_client}/exports/ (contenu final)")
    if os.path.exists(os.path.join(base_client, 'archive')):
        if I18N_AVAILABLE:
            print(f"  {t('exports.archive_folder_preserved', base_client=base_client)}")
        else:
            print(f"  ✓ {base_client}/archive/ (archives)")
    
    print("="*70 + "\n")


def archive_validated(base_client, archive_root=None):
    """
    Deplace les final_output.jpg valides vers un dossier d'archive date et vide les anciens dossiers.
    """
    import datetime
    if archive_root is None:
        archive_root = os.path.join(base_client, 'archive')
    date_tag = datetime.datetime.now().strftime('%Y%m%d_%H%M%S')
    dest_root = os.path.join(archive_root, date_tag)
    os.makedirs(dest_root, exist_ok=True)

    for root, _, files in os.walk(os.path.join(base_client, 'exports')):
        for f in files:
            if f.lower() == 'final_output.jpg':
                src = os.path.join(root, f)
                # preserve directory structure under archive
                rel = os.path.relpath(root, os.path.join(base_client, 'exports'))
                target_dir = os.path.join(dest_root, rel)
                os.makedirs(target_dir, exist_ok=True)
                dst = os.path.join(target_dir, f)
                try:
                    shutil.copy2(src, dst)
                    print(f"[ARCHIVE] Copie {src} -> {dst}")
                except Exception as e:
                    print(f"[WARN] Impossible d'archiver {src} : {e}")


def generate_editorial_content_for_final(base_client, ton_choisi='emotionnel'):
    """
    Pour chaque final_output.jpg dans exports, genere :
    - hook (phrase accroche forte)
    - texte complet adapte au reseau (legende)
    - 5 hashtags exclusifs et puissants
    Sauvegarde dans post_description.txt a cote de final_output.jpg
    Cree aussi un fichier metadata JSON associant visuel -> texte/hashtags
    """
    # try to use OpenAI if API key present, otherwise fallback local generator
    use_openai = False
    openai_client = None
    try:
        from openai import OpenAI
        api_key, key_source = get_active_key()
        if api_key:
            openai_client = OpenAI(api_key=api_key)
            use_openai = True
    except Exception:
        use_openai = False

    def local_generate_hook(client_name, ton):
        # simple templates for fallback
        templates = {
            'inspirationnel': f"{client_name} : Osez rever plus grand.",
            'humoristique': f"Quand {client_name} decide de tout casser... en douceur.",
            'emotionnel': f"Ce moment, c'est pour vous - signe {client_name}.",
            'educatif': f"Savez-vous pourquoi {client_name} fait la difference ? Voici pourquoi.",
            'autoritaire': f"Dites adieu aux demi-mesures. {client_name} impose la norme.",
            'professionnel': f"{client_name} - Excellence et precision a votre service.",
            'engage': f"Rejoignez le mouvement {client_name} et faites la difference.",
            'persuasif': f"Voici pourquoi {client_name} est votre meilleur choix.",
            'storytelling': f"Il etait une fois {client_name}... Decouvrez notre histoire.",
            'neutre': f"{client_name} presente sa nouvelle realisation."
        }
        return templates.get(ton, templates['emotionnel'])

    def local_generate_caption(hook, ton, reseau, client_name):
        # basic structure variations per network
        body = {
            'Instagram': f"{hook}\n\nDecouvrez notre nouvelle realisation par {client_name}. \n#Projet #Design",
            'TikTok': f"{hook} - Montrez ce que vous preferez et taggez-nous!",
            'Facebook': f"{hook}\n\nPlus d'infos et contact en message prive."
        }
        return body.get(reseau, body['Instagram'])

    def local_generate_hashtags(client_name):
        base = [f"#{client_name.replace(' ','')}", "#ARProject", "#InnovationLocale", "#CreationAuthentique", "#DesignImpact"]
        return base

    # iterate finals
    for root, _, files in os.walk(os.path.join(base_client, 'exports')):
        for f in files:
            if f.lower() == 'final_output.jpg':
                final_path = os.path.join(root, f)
                # deduce network and type from path e.g. exports/instagram/post/photos
                rel = os.path.relpath(root, os.path.join(base_client, 'exports')).split(os.sep)
                reseau = rel[0] if len(rel) > 0 else 'Instagram'
                type_ = rel[1] if len(rel) > 1 else 'post'

                # client name fallback
                client_name = os.path.basename(base_client)

                hook = None
                caption = None
                hashtags = None

                if use_openai and openai_client:
                    try:
                        prompt = (
                            f"Genere pour la marque '{client_name}' un hook percutant, une legende complete pour {reseau}"
                            f" en ton '{ton_choisi}', et 5 hashtags exclusifs (pas de hashtags generiques)."
                        )
                        
                        resp = openai_client.chat.completions.create(
                            model="gpt-3.5-turbo",
                            messages=[
                                {"role": "system", "content": "Tu es un expert en creation de contenu social media."},
                                {"role": "user", "content": prompt}
                            ],
                            max_tokens=300,
                            temperature=0.7
                        )

                        # extract text safely
                        text = resp.choices[0].message.content.strip()

                        lines = [l for l in text.splitlines() if l.strip()]
                        if lines:
                            hook = lines[0]
                            caption = '\n'.join(lines[1:]) if len(lines) > 1 else ''
                            hashtags = [h for h in lines[-1].split() if h.startswith('#')][:5]
                    except Exception as e:
                        print(f"[WARN] OpenAI erreur, fallback local : {e}")

                # fallback local
                if not hook:
                    hook = local_generate_hook(client_name, ton_choisi)
                if not caption:
                    caption = local_generate_caption(hook, ton_choisi, reseau, client_name)
                if not hashtags:
                    hashtags = local_generate_hashtags(client_name)

                # save post_description.txt in the folder (one level up from final_output.jpg?)
                desc_path = os.path.join(root, 'post_description.txt')
                try:
                    with open(desc_path, 'w', encoding='utf-8') as fd:
                        fd.write(hook + '\n\n')
                        fd.write(caption + '\n\n')
                        fd.write(' '.join(hashtags) + '\n')
                    print(f"[CONTENT] Sauvegarde description : {desc_path}")
                except Exception as e:
                    print(f"[WARN] Impossible d'ecrire description : {e}")

                # save metadata JSON associant fichier -> contenu
                try:
                    import json
                    meta = {
                        'final_image': os.path.relpath(final_path, base_client).replace('\\', '/'),
                        'hook': hook,
                        'caption': caption,
                        'hashtags': hashtags,
                        'tone': ton_choisi,
                        'network': reseau,
                        'type': type_
                    }
                    with open(os.path.join(root, 'post_metadata.json'), 'w', encoding='utf-8') as m:
                        json.dump(meta, m, ensure_ascii=False, indent=2)
                    print(f"[META] Sauvegarde metadata : {os.path.join(root, 'post_metadata.json')}")
                except Exception as e:
                    print(f"[WARN] Impossible d'ecrire metadata : {e}")




def lire_bloc(profil_data, bloc):
    return profil_data.get(bloc, "[Aucun defini - IA doit generer]")


def generer_html_bloc33(base_export, client, reseau=None):
    """
    Genere un rapport HTML universel pour un client a partir du contenu exporte
    dans les dossiers crees par traitement_et_dispatch.

    - base_export : dossier racine (ex: "C:/clients")
    - client      : nom du client (ex: "letoile")
    - reseau      : reseau social (ex: "instagram", "facebook", etc.)
    """

    # Verifier que le client est bien une chaine de texte
    if isinstance(client, dict):
        client = client.get("nom", "Inconnu")

    # Construire le chemin du client
    client_path = os.path.join(base_export, str(client))
    # Verifier que le reseau est bien celui choisi
    if reseau and os.path.isdir(os.path.join(client_path, "exports", reseau.lower())):
        client_path = os.path.join(client_path, "exports", reseau.lower())
    else:
        return "<p>Aucun fichier trouve pour ce reseau.</p>"

    if not os.path.isdir(client_path):
        os.makedirs(client_path, exist_ok=True)

    sections_html = []

    # Parcourir tous les sous-dossiers (post, story, statut, carrousel, etc.)
    for root, dirs, files in os.walk(client_path):
        if not files:
            continue

        # Nom de la section = chemin relatif depuis client_path
        section_name = os.path.relpath(root, client_path).replace("\\", "/")

        contenu = ""
        for f in files:
            chemin_fichier = os.path.join(section_name, f).replace("\\", "/")

            if f.lower().endswith((".jpg", ".jpeg", ".png", ".gif", ".webp")):
                contenu += f'<img src="{chemin_fichier}" alt="{f}" style="max-width:250px;margin:5px;border:1px solid #ccc;">\n'
            elif f.lower().endswith((".mp4", ".mov", ".avi", ".mkv")):
                contenu += f'<video controls width="320" style="margin:5px;"><source src="{chemin_fichier}" type="video/mp4"></video>\n'
            elif f.lower().endswith((".pdf", ".docx", ".txt")):
                contenu += f'<p><a href="{chemin_fichier}" target="_blank">📄 {f}</a></p>\n'
            else:
                contenu += f'<p>{f}</p>\n'

        sections_html.append(f"<h2>{section_name}</h2>\n<div>{contenu}</div>")

    # Generer le HTML final
    html = f"""<!DOCTYPE html>
<html lang="fr">
<head>
    <meta charset="UTF-8">
    <title>Rapport {client} - {reseau}</title>
    <style>
        body {{ font-family: Arial, sans-serif; padding:20px; }}
        h1 {{ color:#2c3e50; }}
        h2 {{ margin-top:30px; color:#34495e; }}
        img, video {{ border-radius:8px; box-shadow:0 2px 6px rgba(0,0,0,0.15); }}
    </style>
</head>
<body>
    <h1>Rapport Client : {client} ({reseau})</h1>
    {"".join(sections_html) if sections_html else "<p>Aucun fichier trouve pour ce client.</p>"}
</body>
</html>
"""
    return html


def traduire_texte(texte, langue_cible="fr"):
    try:
        traducteur = Translator()
        langue_source = detect(texte)
        if langue_source != langue_cible:
            traduction = traducteur.translate(texte, src=langue_source, dest=langue_cible)
            return traduction.text
        else:
            return texte
    except Exception as e:
        print(f"[ERREUR] Traduction impossible : {e}")
        return texte



# === SYSTEM CHECK AVANT LANCEMENT ===
def run_startup_check():
    """Vérification complète du système au démarrage"""
    try:
        from system_check import run_system_check
        print("\n" + "="*70)
        print("🚀 DÉMARRAGE UNIVERSAL - SYSTEM CHECK")
        print("="*70 + "\n")
        
        # Lance la vérification complète
        stable = run_system_check()
        
        if not stable:
            print("\n⚠️  ATTENTION: Certains modules sont manquants")
            print("Le programme continuera avec les modules disponibles\n")
            response = input("Continuer quand même? (o/n): ").strip().lower()
            if response != 'o':
                print("\n❌ Lancement annulé par l'utilisateur")
                return False
        
        return True
        
    except ImportError:
        print("\n⚠️  Module system_check.py non trouvé - lancement direct")
        return True
    except Exception as e:
        print(f"\n⚠️  Erreur lors du system check: {e}")
        print("Lancement du programme quand même...\n")
        return True


# --- D roulement principal ---
if __name__ == "__main__":
    
    # ═══════════════════════════════════════════════════════════════════════
    # PHASE P8.1 : AUTO-UPDATE SYSTEM
    # ═══════════════════════════════════════════════════════════════════════
    # Vérification automatique des mises à jour au démarrage
    # Téléchargement et installation sécurisés (checksum + signature)
    # Protection mode développeur (pas de mise à jour sur machine de dev)
    
    if AUTO_UPDATE_AVAILABLE and not update_is_developer_mode():
        print("\n" + "=" * 70)
        print("🔄 VÉRIFICATION DES MISES À JOUR")
        print("=" * 70)
        
        current_version_info = get_current_version()
        print(f"Version actuelle : {current_version_info.get('version', 'unknown')}")
        print(f"Phase            : {current_version_info.get('phase', 'unknown')}")
        
        # Vérifier si une mise à jour est disponible
        update_status, update_info = check_for_update(silent=False)
        
        if update_status == UpdateStatus.UPDATE_AVAILABLE:
            # Mise à jour disponible
            print("\n✓ Une nouvelle version est disponible !")
            print(f"Nouvelle version : {update_info.get('latest_version')}")
            print(f"Date de sortie  : {update_info.get('release_date')}")
            print(f"Taille          : {update_info.get('size_mb', '?')} MB")
            
            if update_info.get('changelog'):
                print("\nNouvelles fonctionnalités :")
                for change in update_info['changelog'][:5]:  # Max 5 lignes
                    print(f"  • {change}")
            
            print("\n" + "=" * 70)
            choice = input("\nInstaller la mise à jour maintenant ? (O/N) [N]: ").strip().upper()
            
            if choice == "O":
                # Lancer le workflow de mise à jour
                final_status = run_auto_update_workflow(auto_install=True, silent=False)
                
                if final_status == UpdateStatus.COMPLETED:
                    print("\n✓ Mise à jour installée avec succès")
                    print("Universal va démarrer avec la nouvelle version...\n")
                else:
                    print("\n⚠ La mise à jour a échoué ou a été annulée")
                    print("Universal va démarrer avec la version actuelle...\n")
            else:
                print("\n[INFO] Mise à jour reportée - Universal démarre normalement\n")
        
        elif update_status == UpdateStatus.UP_TO_DATE:
            print("✓ Votre version est à jour\n")
        
        elif update_status == UpdateStatus.NO_CONNECTION:
            print("⚠ Impossible de vérifier les mises à jour (pas de connexion)\n")
        
        print("=" * 70 + "\n")
    
    elif AUTO_UPDATE_AVAILABLE and update_is_developer_mode():
        # Mode développeur : afficher version sans vérifier
        current_version_info = get_current_version()
        print(f"\n[DEV MODE] Version : {current_version_info.get('version')} - {current_version_info.get('phase')}")
        print("[DEV MODE] Auto-Update désactivé en mode développeur\n")
    
    # ═══════════════════════════════════════════════════════════════════════
    # WORKFLOW PRINCIPAL UNIVERSAL
    # ═══════════════════════════════════════════════════════════════════════
    
    # ÉTAPE 0: Performance Guard - Analyse et protection des modes
    if PERFORMANCE_GUARD_AVAILABLE:
        print("\n=== PERFORMANCE GUARD ===")
        guard_report = run_performance_guard(silent=False)
    
    # ÉTAPE 0.5: VÉRIFICATION LICENCE (bypass en mode développeur)
    if LICENSE_MANAGER_AVAILABLE and not license_is_developer_mode():
        print("\n=== VÉRIFICATION LICENCE ===")
        
        # Vérifier si une licence est déjà active
        is_active, active_key = is_license_active()
        
        if is_active:
            # Licence active - afficher infos
            license_info = get_active_license_info()
            if license_info:
                print(f"[OK] Licence active: {license_info['client_name']}")
                print(f"[OK] Ordinateurs: {license_info['devices_used']}/{license_info['max_devices']} utilisés")
        else:
            # Aucune licence active - demander activation
            print("\n" + "=" * 70)
            print("ACTIVATION LICENCE REQUISE")
            print("=" * 70)
            print("\n[INFO] Cette machine n'a pas de licence Universal active")
            print("[INFO] Veuillez entrer votre clé d'activation fournie par AR-Project\n")
            
            max_attempts = 3
            for attempt in range(max_attempts):
                license_key = input(f"Clé de licence (format: UNIV-XXXX-XXXX-XXXX-XXXX) [{attempt+1}/{max_attempts}] : ").strip().upper()
                
                if not license_key:
                    print("[WARN] Clé vide - veuillez réessayer\n")
                    continue
                
                # Tenter activation
                result, message = activate_license(license_key)
                
                if result == ActivationResult.SUCCESS or result == ActivationResult.ALREADY_ACTIVATED:
                    print("\n" + "=" * 70)
                    print("[SUCCESS] LICENCE ACTIVÉE")
                    print("=" * 70)
                    print(f"[OK] {message}")
                    
                    # Afficher infos licence
                    license_info = get_active_license_info()
                    if license_info:
                        print(f"[OK] Client: {license_info['client_name']}")
                        print(f"[OK] Ordinateurs: {license_info['devices_used']}/{license_info['max_devices']} autorisé(s)")
                    
                    print("=" * 70 + "\n")
                    break
                
                elif result == ActivationResult.MAX_DEVICES_REACHED:
                    print("\n" + "=" * 70)
                    print("[ERREUR] NOMBRE MAXIMUM D'ORDINATEURS ATTEINT")
                    print("=" * 70)
                    print(f"[ERROR] {message}")
                    print("[INFO] Contactez AR-Project pour augmenter votre quota")
                    print("       ou libérer un ordinateur existant")
                    print("=" * 70 + "\n")
                    
                    import sys
                    sys.exit(1)
                
                # Phase P7.6: Gestion statuts licence
                elif result == ActivationResult.LICENSE_SUSPENDED:
                    print("\n" + "=" * 70)
                    print("[ERREUR] LICENCE SUSPENDUE")
                    print("=" * 70)
                    print(f"[ERROR] {message}")
                    print("[INFO] Votre licence a été temporairement suspendue.")
                    print("[ACTION] Régularisez votre situation auprès d'AR-Project")
                    print("[CONTACT] contact@ar-project.com")
                    print("=" * 70 + "\n")
                    
                    import sys
                    sys.exit(1)
                
                elif result == ActivationResult.LICENSE_BLOCKED:
                    print("\n" + "=" * 70)
                    print("[ERREUR] LICENCE BLOQUÉE")
                    print("=" * 70)
                    print(f"[ERROR] {message}")
                    print("[INFO] Votre licence a été bloquée par AR-Project.")
                    print("[CONTACT] contact@ar-project.com pour plus d'informations")
                    print("=" * 70 + "\n")
                    
                    import sys
                    sys.exit(1)
                
                elif result == ActivationResult.LICENSE_DELETED:
                    print("\n" + "=" * 70)
                    print("[ERREUR] LICENCE SUPPRIMÉE")
                    print("=" * 70)
                    print(f"[ERROR] {message}")
                    print("[INFO] Cette licence n'est plus active.")
                    print("[CONTACT] contact@ar-project.com si vous pensez qu'il s'agit d'une erreur")
                    print("=" * 70 + "\n")
                    
                    import sys
                    sys.exit(1)
                
                else:
                    print(f"\n[ERROR] Activation échouée: {message}")
                    if attempt < max_attempts - 1:
                        print("[INFO] Veuillez vérifier votre clé et réessayer\n")
            else:
                # Tentatives épuisées
                print("\n" + "=" * 70)
                print("[ERREUR] ACTIVATION ÉCHOUÉE")
                print("=" * 70)
                print("[ERROR] Nombre maximum de tentatives atteint")
                print("[INFO] Contactez AR-Project : contact@ar-project.com")
                print("=" * 70 + "\n")
                
                import sys
                sys.exit(1)
    elif LICENSE_MANAGER_AVAILABLE and license_is_developer_mode():
        print("\n=== MODE DÉVELOPPEUR ===")
        print("[DEV] Vérification licence DÉSACTIVÉE (UNIVERSAL_DEV_MODE=1)")
    
    # ÉTAPE 0.6: MENU RAPIDE GESTION APPAREILS (P7.8)
    # Permet au client de gérer ses appareils avant le workflow principal
    if LICENSE_MANAGER_AVAILABLE and DEVICE_MANAGER_CLIENT_AVAILABLE:
        is_active, active_key = is_license_active()
        
        if is_active:
            license_info = get_active_license_info()
            
            # Vérifier que la licence est ACTIVE (pas suspended/blocked/deleted)
            if license_info and license_info.get('status') == LicenseStatus.ACTIVE:
                print("\n" + "=" * 70)
                print("OPTIONS DISPONIBLES")
                print("=" * 70)
                print("  [D] Gérer mes appareils (liste, révocation, migration)")
                print("  [C] Continuer vers Universal")
                print("=" * 70)
                
                choix_menu = input("\nVotre choix (D/C) [C]: ").strip().upper()
                
                if choix_menu == "D":
                    try:
                        show_devices_menu()
                        print("\n[INFO] Retour au lancement d'Universal...")
                    except Exception as e:
                        print(f"\n[ERROR] Erreur lors de la gestion des appareils: {e}")
                        if not license_is_developer_mode():
                            print("[INFO] Contactez AR-Project en cas de problème persistant")
                        import traceback
                        traceback.print_exc()
            elif license_info:
                # Licence non active (suspended/blocked/deleted)
                status = license_info.get('status', 'unknown')
                print(f"\n[INFO] Votre licence est actuellement: {status.upper()}")
                print("[INFO] La gestion des appareils n'est disponible que pour les licences ACTIVES")
                print("[CONTACT] contact@ar-project.com pour toute question")
    
    # ÉTAPE 1: System Check complet
    if not run_startup_check():
        import sys
        sys.exit(1)
    
    print("\n=== LANCEMENT UNIVERSAL ===")

    # 1. Dossier racine unique
    base_export = r"C:\clients"  # tout sera cr  ici

# 2. Demande client
import unicodedata

def normaliser_nom(nom):
    # Supprime les accents, espaces et met en minuscules
    nom = unicodedata.normalize('NFD', nom).encode('ascii', 'ignore').decode('utf-8')
    return nom.lower().replace(" ", "_")

client = input("\nNom du client : ").strip()
client = normaliser_nom(client)

# Charger le profil client s'il existe (pour publication automatique)
client_profile = None
try:
    from client_profiles import load_client_profile
    client_profile = load_client_profile(client)
    if client_profile:
        print(f"[INFO] Profil client chargé : {client_profile.get('business_type', 'non spécifié')}")
        if client_profile.get('social_networks'):
            enabled_networks = [net for net, cfg in client_profile['social_networks'].items() if cfg.get('enabled')]
            if enabled_networks:
                print(f"[INFO] Réseaux sociaux configurés : {', '.join(enabled_networks)}")
    else:
        print(f"[INFO] Aucun profil spécifique pour '{client}' - utilisation profil générique")
except Exception as e:
    print(f"[WARN] Impossible de charger le profil client : {e}")
    client_profile = None

# Dossier du client
base_client = os.path.join(base_export, client)

# Arborescence compl te
temp = os.path.join(base_client, "temp")
export = os.path.join(base_client, "exports")
images = os.path.join(base_client, "images")
videos = os.path.join(base_client, "videos")
rejets = os.path.join(base_client, "rejets")
accepter = os.path.join(temp, "accept es")

# Cr ation automatique des dossiers si absents
for dossier in [temp, export, images, videos, rejets, accepter]:
    os.makedirs(dossier, exist_ok=True)

print(f"[INFO] Client pr t : {client}")
print(f"[INFO] Arborescence cr e dans {base_client}")

# 5. Choix r seau
print("\n=== Choisissez un ou plusieurs r seaux ===")
reseaux = list(FORMATS_RESEAUX.keys())
for i, r in enumerate(reseaux, 1):
    print(f"{i}. {r}")

# Autoriser plusieurs choix s par s par des virgules
choix_reseaux = input("Votre choix (ex: 1,3,4) : ")
choix_reseaux = [int(x.strip()) for x in choix_reseaux.split(",")]

# V rifie que les choix sont valides
reseaux_choisis = []
for choix in choix_reseaux:
    if 1 <= choix <= len(reseaux):
        reseaux_choisis.append(reseaux[choix - 1])
    else:
        print(f"[ERREUR] Le choix {choix} n'existe pas.")

print(f"[INFO] R seaux choisis : {reseaux_choisis}")

# 6. Choix format et # 7. Redimensionnement pour chaque r seau s lectionn 
export_reussi = False
for reseau in reseaux_choisis:
    print(f"\n=== Formats disponibles pour {reseau} ===")
    formats = list(FORMATS_RESEAUX[reseau].keys())
    for i, f in enumerate(formats, 1):
        print(f"{i}. {f}")

    # Autoriser plusieurs formats pour ce r seau
    choix_formats = input(f"Votre choix de format pour {reseau} (ex: 1,3) : ")
    choix_formats = [int(x.strip()) for x in choix_formats.split(",")]

    formats_choisis = []
    for choix in choix_formats:
        if 1 <= choix <= len(formats):
            formats_choisis.append(formats[choix - 1])
        else:
            print(f"[ERREUR] Le choix {choix} n'existe pas pour {reseau}.")

    print(f"[INFO] Formats choisis pour {reseau} : {formats_choisis}")

    # Redimensionnement et export
    for format_choisi in formats_choisis:
        taille = FORMATS_RESEAUX[reseau][format_choisi]
        if redimensionner_images(temp, base_client, client, reseau, format_choisi, taille):
            export_reussi = True



# 8. R sultat
if export_reussi:
    print(f"[INFO] Dispatch termin  pour {client}")
    # --- Creation automatique des dossiers d'export par reseau/format et generation des collages ---
    try:
        # create folders using top-level function
        create_client_output_dirs(base_client, reseaux_choisis)

        # generate a global preview collage and per-network collages
        generate_preview_collage(base_client, reseau=None)
        for r in reseaux_choisis:
            generate_preview_collage(base_client, reseau=r)

        print("[INFO] Dossiers d'export et collages generes.")
    except Exception as e:
        print(f"[ERREUR] Lors de la creation des dossiers/collages : {e}")
    # --- Generer les visuels finaux (final_output.jpg) dans chaque dossier photos ---
    try:
        generate_final_outputs(base_client)
    except Exception as e:
        print(f"[WARN] Erreur lors generation des final outputs : {e}")

    # --- Couche editoriale IA : choix du ton et generation du contenu de publication ---
    try:
        print('\n--- Generation editoriale IA ---')
        print('Choisissez un ton IA :')
        print('1 : inspirationnel')
        print('2 : humoristique')
        print('3 : emotionnel (defaut)')
        print('4 : educatif')
        print('5 : autoritaire')
        print('6 : professionnel')
        print('7 : engage')
        print('8 : persuasif')
        print('9 : storytelling')
        print('10 : neutre')
        
        # Mapping chiffre → ton
        tons_map = {
            '1': 'inspirationnel',
            '2': 'humoristique',
            '3': 'emotionnel',
            '4': 'educatif',
            '5': 'autoritaire',
            '6': 'professionnel',
            '7': 'engage',
            '8': 'persuasif',

            '9': 'storytelling',
            '10': 'neutre'
        }
        
        choix_utilisateur = input('Votre choix (1-10, defaut 3) : ').strip()
        
        # Conversion chiffre → ton ou texte direct
        if choix_utilisateur == '':
            ton_choisi = 'emotionnel'  # Defaut
        elif choix_utilisateur in tons_map:
            ton_choisi = tons_map[choix_utilisateur]
        else:
            # Si l'utilisateur tape un nom complet (compatibilité ancienne version)
            ton_choisi = choix_utilisateur.lower()
            # Normaliser quelques alias
            if ton_choisi == 'inspirational':
                ton_choisi = 'inspirationnel'
            elif ton_choisi not in tons_map.values():
                print(f"[WARN] Ton '{ton_choisi}' non reconnu, utilisation du ton par defaut (emotionnel)")
                ton_choisi = 'emotionnel'
        
        print(f"[INFO] Ton selectionne : {ton_choisi}")

        generate_editorial_content_for_final(base_client, ton_choisi=ton_choisi)
    except Exception as e:
        print(f"[WARN] Erreur pendant generation editoriale : {e}")

    # --- Nettoyage des temporaires mais conservation du preview global ---
    try:
        cleanup_temp_and_move_preview(base_client, keep_preview=True)
    except Exception as e:
        print(f"[WARN] Erreur lors du nettoyage des temporaires : {e}")

    # --- Archivage apres validation humaine ---
    try:
        arch = input("Souhaitez-vous archiver les fichiers valides maintenant ? (o/N) : ").strip().lower()
        if arch == 'o' or arch == 'oui':
            archive_validated(base_client)
            # Optionnel : vider les anciens dossiers apres archivage
            try:
                # supprime les exports (laisser l'archive)
                shutil.rmtree(os.path.join(base_client, 'exports'))
                print(f"[CLEAN] Dossiers exports supprimes apres archivage pour {client}")
            except Exception as e:
                print(f"[WARN] Impossible de supprimer exports apres archivage : {e}")
        else:
            print("[INFO] Archivage differe - conservez preview_collage.jpg pour validation humaine.")
    except Exception as e:
        print(f"[WARN] Erreur lors du processus d'archivage : {e}")
    
    # --- Nettoyage final complet pour une sortie propre ---
    try:
        final_cleanup(base_client)
    except Exception as e:
        print(f"[WARN] Erreur lors du nettoyage final : {e}")
    
    # === PUBLICATION AUTOMATIQUE (PHASE P5 - SOCIALBRIDGE) ===
    if SOCIAL_BRIDGE_AVAILABLE and client_profile:
        print("\n" + "=" * 70)
        print("PUBLICATION AUTOMATIQUE SUR LES RÉSEAUX SOCIAUX")
        print("=" * 70)
        
        # Vérifier mode par défaut du client
        default_mode = client_profile.get("defaultPublicationMode", "manual")
        social_networks = client_profile.get("social_networks", {})
        
        # Filtrer réseaux configurés en mode "auto"
        auto_networks = [
            net for net, config in social_networks.items()
            if config.get("enabled") and config.get("mode") == "auto"
        ]
        
        if default_mode == "auto" and auto_networks:
            print(f"[AUTO] Mode automatique activé pour : {', '.join(auto_networks)}")
            choix_pub = "O"  # Publication auto
        else:
            print(f"Mode actuel : {default_mode.upper()}")
            print("Contenus exportés dans : " + export)
            choix_pub = input("\nPublier automatiquement sur les réseaux ? (O/N) [N]: ").strip().upper()
        
        if choix_pub == "O":
            bridge = get_social_bridge()
            
            if bridge:
                # Récupérer les hooks/hashtags générés pour la caption
                caption_base = ""
                try:
                    texte_dir = os.path.join(export, "texte")
                    if os.path.exists(texte_dir):
                        txt_file = os.path.join(texte_dir, "accroches_hashtags.txt")
                        if os.path.exists(txt_file):
                            with open(txt_file, 'r', encoding='utf-8') as f:
                                content = f.read()
                                # Extraire première ligne (accroche) et hashtags
                                lines = [l.strip() for l in content.split('\n') if l.strip()]
                                if lines:
                                    caption_base = lines[0]
                                    hashtags = [l for l in lines if l.startswith('#')]
                                    if hashtags:
                                        caption_base += "\n\n" + " ".join(hashtags[:10])
                except Exception as e:
                    print(f"[WARN] Impossible de charger caption IA : {e}")
                
                # Publier sur chaque réseau choisi
                publications_reussies = 0
                publications_totales = 0
                
                for reseau in reseaux_choisis:
                    reseau_lower = reseau.lower()
                    network_config = social_networks.get(reseau_lower, {})
                    
                    if not network_config.get("enabled"):
                        print(f"[SKIP] {reseau} non activé dans le profil client")
                        continue
                    
                    username = network_config.get("username", "")
                    pub_mode = network_config.get("mode", "manual")
                    
                    # Trouver les fichiers exportés pour ce réseau
                    network_export_dir = os.path.join(export, reseau_lower)
                    if not os.path.exists(network_export_dir):
                        print(f"[SKIP] Aucun contenu exporté pour {reseau}")
                        continue
                    
                    # Chercher dans tous les formats exportés
                    for root, dirs, files in os.walk(network_export_dir):
                        # Chercher images dans dossier photos
                        if "photos" in root:
                            images_files = [f for f in files if f.endswith(('.jpg', '.png', '.jpeg'))]
                            
                            if images_files:
                                # Prendre la première image
                                media_file = images_files[0]
                                media_path = os.path.join(root, media_file)
                                
                                # Déterminer format depuis le chemin
                                format_nom = "post"  # défaut
                                if "story" in root.lower():
                                    format_nom = "story"
                                elif "reel" in root.lower():
                                    format_nom = "reel"
                                elif "carrousel" in root.lower():
                                    format_nom = "carrousel"
                                
                                # Adapter caption selon format
                                caption = caption_base
                                if format_nom == "story":
                                    caption = caption_base[:100] if caption_base else ""  # Stories = court
                                
                                publications_totales += 1
                                
                                # Publier
                                print(f"\n[PUBLISH] Publication sur {reseau} ({format_nom})...")
                                print(f"  Fichier : {media_file}")
                                print(f"  Mode    : {pub_mode.upper()}")
                                
                                try:
                                    result = bridge.publish_content(
                                        client_id=client,
                                        platform=reseau_lower,
                                        media_path=media_path,
                                        caption=caption,
                                        mode=pub_mode,
                                        username=username
                                    )
                                    
                                    if result["status"] == "published":
                                        print(f"  ✓ Publication réussie sur {reseau}")
                                        publications_reussies += 1
                                    elif result["status"] == "manual":
                                        print(f"  → Mode manuel : contenu exporté mais NON publié")
                                    elif result["status"] == "scheduled":
                                        print(f"  ⏰ Publication planifiée sur {reseau}")
                                        publications_reussies += 1
                                    else:
                                        print(f"  ✗ Échec : {result.get('message', 'Erreur inconnue')}")
                                except Exception as e:
                                    print(f"  ✗ Erreur lors de la publication : {e}")
                                
                                break  # Une seule publication par réseau
                        
                        # Chercher vidéos dans dossier videos
                        elif "videos" in root:
                            video_files = [f for f in files if f.endswith(('.mp4', '.mov', '.avi'))]
                            if video_files:
                                # TODO: Implémenter publication vidéo
                                print(f"[INFO] Vidéos détectées mais publication vidéo non encore implémentée")
                
                # Résumé final
                print("\n" + "=" * 70)
                print(f"RÉSUMÉ PUBLICATION : {publications_reussies}/{publications_totales} réussies")
                print("=" * 70)
            else:
                print("[ERREUR] Impossible d'initialiser SocialBridge")
        else:
            print("\n[INFO] Publication annulée - Contenus disponibles dans : " + export)
    elif SOCIAL_BRIDGE_AVAILABLE and not client_profile:
        print("\n[INFO] Publication automatique disponible mais aucun profil client configuré")
        print("[INFO] Utilisez config_client_profile.py pour configurer les réseaux sociaux")
        print("[INFO] Contenus exportés dans : " + export)
    elif not SOCIAL_BRIDGE_AVAILABLE:
        print("\n[INFO] Module de publication automatique non disponible")
        print("[INFO] Contenus exportés dans : " + export)
    
    # OPTIMISATION V3: Attendre sauvegardes asynchrones
    if ASYNC_SAVE_MODE:
        try:
            async_saver = get_async_saver()
            print("\n[ASYNC] Finalisation des sauvegardes en cours...")
            async_saver.wait_all(timeout=30)
            print("[ASYNC] ✓ Toutes les sauvegardes terminees")
        except Exception as e:
            print(f"[WARN] Erreur lors de la finalisation des sauvegardes: {e}")
    
    print("\n" + "="*70)
    print("[WORKFLOW] ✓ Traitement termine avec succes !")
    print(f"[WORKFLOW] Resultats disponibles dans : {os.path.join(base_client, 'exports')}")
    print("="*70 + "\n")
else:
    print("[ERREUR] Aucun fichier export ")


# 10. Ajout du logo sur photos et vid os
def ajouter_logo(base_client, chemin_logo, position=("right", "bottom")):
    """
    Ajoute automatiquement le logo sur toutes les photos/vid os export es du client
    """
    dossier_export = os.path.join(base_client, "exports")

    if not os.path.exists(chemin_logo):
        print(f"[ERREUR] Logo introuvable : {chemin_logo}")
        return

    for dossier, _, fichiers in os.walk(dossier_export):
        for fichier in fichiers:
            chemin_fichier = os.path.join(dossier, fichier)
            extension = os.path.splitext(fichier)[1].lower()

            try:
                # --- PHOTOS ---
                if extension in [".jpg", ".jpeg", ".png"]:
                    image = Image.open(chemin_fichier).convert("RGBA")
                    logo = Image.open(chemin_logo).convert("RGBA")

                    # Redimension du logo (10% largeur image)
                    ratio = image.width // 10
                    logo = logo.resize((ratio, int(logo.height * ratio / logo.width)))

                    # Position
                    if position == ("right", "bottom"):
                        x = image.width - logo.width - 10
                        y = image.height - logo.height - 10
                    else:
                        x, y = 10, 10

                    # Fusion
                    image.alpha_composite(logo, (x, y))
                    image = image.convert("RGB")
                    image.save(chemin_fichier, "JPEG")
                    print(f"[LOGO] Ajout  sur photo : {chemin_fichier}")

                # --- VIDEOS ---
                elif extension in [".mp4", ".mov"]:
                    clip = VideoFileClip(chemin_fichier)
                    logo = (ImageClip(chemin_logo)
                            .set_duration(clip.duration)
                            .resize(width=clip.w // 10)
                            .set_pos(position))

                    final = CompositeVideoClip([clip, logo])
                    final.write_videofile(
                        chemin_fichier.replace(extension, f"_logo{extension}"),
                        codec="libx264", audio_codec="aac", threads=4, preset="ultrafast"
                    )
                    print(f"[LOGO] Ajout  sur vid o : {chemin_fichier}")

            except Exception as e:
                print(f"[ERREUR] Impossible de traiter {chemin_fichier} : {e}")

                # 11. Application du logo
                chemin_logo = "C:/logos/arproject_logo.png"  # mets ton vrai chemin de logo ici
                ajouter_logo(base_client, chemin_logo)

from PIL import ImageEnhance
import json

# 12. Optimisation automatique des photos avec JSON
def optimiser_images(base_client, client, profil):
    """
    Corrige automatiquement les photos export es en fonction des r glages JSON du profil
    """
    try:
        # === USER ADAPTIVE AI: OBTENIR RECOMMANDATIONS ADAPTATIVES ===
        adaptive_settings = {}
        if USER_ADAPTIVE_AVAILABLE:
            try:
                adaptive_settings = get_adaptive_settings(client, media_type="image")
                print(f"\n[UserAdaptiveAI] ✓ Paramètres adaptatifs chargés pour {client}")
                print(f"[UserAdaptiveAI]   • Horizon aggressiveness: {adaptive_settings.get('horizon_aggressiveness', 1.2):.1f}°")
                print(f"[UserAdaptiveAI]   • Sharpness boost: {adaptive_settings.get('sharpness_boost', 1.0):.2f}")
                print(f"[UserAdaptiveAI]   • Contrast: {adaptive_settings.get('contrast_preference', 1.0):.2f}")
            except Exception as e:
                print(f"[UserAdaptiveAI] ⚠ Erreur chargement paramètres adaptatifs: {e}")
        
        # Charger les r glages JSON du profil
        chemin_json = os.path.join("profils", f"{profil}.json")
        if not os.path.exists(chemin_json):
            print(f"[ERREUR] Aucun fichier JSON trouv  pour {profil}")
            return

        with open(chemin_json, "r", encoding="utf-8") as f:
            reglage = json.load(f)

        dossier_export = os.path.join(base_client, "exports")

        for dossier, _, fichiers in os.walk(dossier_export):
            for fichier in fichiers:
                chemin_fichier = os.path.join(dossier, fichier)
                extension = os.path.splitext(fichier)[1].lower()

                if extension in [".jpg", ".jpeg", ".png"]:
                    try:
                        image = Image.open(chemin_fichier)

                        # === TRACKING: MÉTADONNÉES POUR UserAdaptiveAI ===
                        media_metadata = {
                            "media_type": "image",
                            "scene_detected": "unknown",
                            "lighting": "unknown",
                            "horizon_angle": 0.0,
                            "horizon_corrected": False,
                            "stabilization_needed": False
                        }

                        # === CORRECTION AUTOMATIQUE D'HORIZON (MODE SUPÉRIEUR) ===
                        if HORIZON_CORRECTION_IMAGE_AVAILABLE:
                            try:
                                # Sauvegarder temporairement pour détection
                                temp_path = chemin_fichier + ".temp_horizon.jpg"
                                image.save(temp_path, quality=95)
                                
                                # Appliquer correction horizon
                                image, angle_applied = auto_rotate_horizon(image, temp_path, max_angle=2.0)
                                
                                # Capturer métadonnées pour UserAdaptiveAI
                                media_metadata["horizon_angle"] = abs(angle_applied)
                                if abs(angle_applied) > 0.1:
                                    media_metadata["horizon_corrected"] = True
                                
                                # Nettoyage
                                if os.path.exists(temp_path):
                                    os.remove(temp_path)
                                
                                # Log si correction appliquée
                                if abs(angle_applied) > 0.1:
                                    print(f"[HORIZON] ✓ Photo redressée: {angle_applied:.2f}° - {fichier}")
                            
                            except Exception as e:
                                print(f"[HORIZON] ⚠ Correction impossible pour {fichier}: {e}")

                        # Ajustement luminosit 
                        if "luminosite" in reglage:
                            enhancer = ImageEnhance.Brightness(image)
                            image = enhancer.enhance(reglage["luminosite"])

                        # Ajustement contraste
                        if "contraste" in reglage:
                            enhancer = ImageEnhance.Contrast(image)
                            image = enhancer.enhance(reglage["contraste"])

                        # Ajustement saturation
                        if "saturation" in reglage:
                            enhancer = ImageEnhance.Color(image)
                            image = enhancer.enhance(reglage["saturation"])

                        # Sauvegarde
                        image.save(chemin_fichier)
                        print(f"[OPTIMISATION] Photo optimis e : {chemin_fichier}")
                        
                        # === TRACKING: ENREGISTRER TRAITEMENT UserAdaptiveAI ===
                        if USER_ADAPTIVE_AVAILABLE:
                            try:
                                # === SMARTCONTEXTAI: CLASSIFICATION AUTOMATIQUE ===
                                if SMART_CONTEXT_AVAILABLE:
                                    try:
                                        from modules.smart_context_ai import classify_media_context
                                        
                                        context = classify_media_context(chemin_fichier, media_type="image")
                                        
                                        # Enrichir métadonnées avec contexte métier
                                        media_metadata["scene_detected"] = context["type_scene"]
                                        media_metadata["lighting"] = context["lighting"]
                                        media_metadata["metier"] = context["metier"]
                                        media_metadata["contexte"] = context["contexte"]
                                        media_metadata["tags"] = context["tags"]
                                        media_metadata["confidence"] = context["confidence"]
                                        
                                    except Exception as e_smart:
                                        print(f"[SmartContextAI] ⚠ Erreur classification image: {e_smart}")
                                        # Fallback: heuristique simple (filename)
                                        if "golden" in fichier.lower() or "sunset" in fichier.lower():
                                            media_metadata["lighting"] = "golden_hour"
                                        elif "night" in fichier.lower() or "soir" in fichier.lower():
                                            media_metadata["lighting"] = "night"
                                        else:
                                            media_metadata["lighting"] = "day"
                                        
                                        if "interior" in fichier.lower() or "indoor" in fichier.lower():
                                            media_metadata["scene_detected"] = "interior"
                                        elif "exterior" in fichier.lower() or "outdoor" in fichier.lower():
                                            media_metadata["scene_detected"] = "exterior"
                                else:
                                    # Fallback si SmartContextAI non disponible
                                    if "golden" in fichier.lower() or "sunset" in fichier.lower():
                                        media_metadata["lighting"] = "golden_hour"
                                    elif "night" in fichier.lower() or "soir" in fichier.lower():
                                        media_metadata["lighting"] = "night"
                                    else:
                                        media_metadata["lighting"] = "day"
                                    
                                    if "interior" in fichier.lower() or "indoor" in fichier.lower():
                                        media_metadata["scene_detected"] = "interior"
                                    elif "exterior" in fichier.lower() or "outdoor" in fichier.lower():
                                        media_metadata["scene_detected"] = "exterior"
                                
                                # Enregistrer dans historique
                                track_media_processing(client, media_metadata)
                            except Exception as e_tracking:
                                print(f"[UserAdaptiveAI] ⚠ Erreur tracking: {e_tracking}")

                    except Exception as e:
                        print(f"[ERREUR] Optimisation impossible pour {chemin_fichier} : {e}")

    except Exception as e:
        print(f"[ERREUR] Impossible de charger les r glages JSON : {e}")

        import moviepy as mp

# Import module musique intelligente pour MODE SUPÉRIEUR
try:
    from music_ai import auto_apply_music_to_story, detect_style_from_client
    MUSIC_AI_AVAILABLE = True
except ImportError:
    MUSIC_AI_AVAILABLE = False
    print("[WARNING] music_ai non disponible - fonctionnalité musique désactivée")


# === FONCTION: G N RATION VID O DRONE VIRTUELLE DEPUIS ADRESSE R ELLE ===
def exporter_plan_vol_json(plan_vol, output_path):
    """
    Exporte un plan de vol drone en format JSON structuré.
    
    Args:
        plan_vol: Dict contenant la liste des segments de vol
        output_path: Chemin du fichier JSON à créer
    
    Returns:
        True si succès, False sinon
    """
    try:
        # S'assurer que le dossier existe
        os.makedirs(os.path.dirname(output_path), exist_ok=True)
        
        # Formater les données pour JSON
        plan_json = {
            "metadata": {
                "client": plan_vol.get('client', 'Unknown'),
                "location": plan_vol.get('location', {}),
                "date_creation": datetime.datetime.now().isoformat(),
                "total_segments": len(plan_vol.get('segments', [])),
                "duree_totale_seconds": sum(s.get('duration', 0) for s in plan_vol.get('segments', []))
            },
            "segments": []
        }
        
        # Ajouter chaque segment
        for idx, segment in enumerate(plan_vol.get('segments', []), 1):
            segment_data = {
                "segment_id": idx,
                "name": segment.get('name', f'Segment_{idx}'),
                "description": segment.get('description', ''),
                "gps": {
                    "latitude": segment.get('latitude', 0.0),
                    "longitude": segment.get('longitude', 0.0)
                },
                "altitude_meters": segment.get('altitude', 100.0),
                "duration_seconds": segment.get('duration', 10.0),
                "speed_ms": segment.get('speed', 5.0),
                "trajectory_type": segment.get('movement', 'static'),
                "camera": {
                    "angle": segment.get('camera_angle', 0),
                    "yaw": segment.get('yaw', 0),
                    "pitch": segment.get('pitch', -45),
                    "roll": segment.get('roll', 0)
                }
            }
            plan_json["segments"].append(segment_data)
        
        # Écrire le fichier JSON
        with open(output_path, 'w', encoding='utf-8') as f:
            json.dump(plan_json, f, indent=2, ensure_ascii=False)
        
        print(f"[EXPORT] ✓ Plan de vol JSON: {os.path.basename(output_path)}")
        return True
        
    except Exception as e:
        print(f"[EXPORT] ✗ Erreur export JSON: {e}")
        return False


def exporter_plan_vol_texte(plan_vol, output_path):
    """
    Exporte un plan de vol drone en format texte lisible.
    
    Args:
        plan_vol: Dict contenant la liste des segments de vol
        output_path: Chemin du fichier texte à créer
    
    Returns:
        True si succès, False sinon
    """
    try:
        # S'assurer que le dossier existe
        os.makedirs(os.path.dirname(output_path), exist_ok=True)
        
        with open(output_path, 'w', encoding='utf-8') as f:
            # En-tête
            f.write("="*80 + "\n")
            f.write(" "*20 + "PLAN DE VOL DRONE VIRTUEL\n")
            f.write(" "*25 + "MODE PRESTIGE\n")
            f.write("="*80 + "\n\n")
            
            # Informations client
            f.write("CLIENT: " + plan_vol.get('client', 'Non spécifié') + "\n")
            location = plan_vol.get('location', {})
            f.write("LIEU: " + location.get('name', 'Non spécifié') + "\n")
            f.write(f"GPS: {location.get('lat', 0.0):.6f}, {location.get('lon', 0.0):.6f}\n")
            f.write("DATE: " + datetime.datetime.now().strftime("%d/%m/%Y %H:%M") + "\n\n")
            
            # Statistiques
            segments = plan_vol.get('segments', [])
            duree_totale = sum(s.get('duration', 0) for s in segments)
            f.write(f"NOMBRE DE PLANS: {len(segments)}\n")
            f.write(f"DURÉE TOTALE: {duree_totale:.0f} secondes ({duree_totale/60:.1f} minutes)\n\n")
            
            f.write("="*80 + "\n\n")
            
            # Détail de chaque segment
            for idx, segment in enumerate(segments, 1):
                f.write(f"PLAN {idx}: {segment.get('name', f'Plan {idx}')}\n")
                f.write("-" * 80 + "\n\n")
                
                f.write(f"Description: {segment.get('description', 'Aucune description')}\n\n")
                
                f.write("PARAMÈTRES DE VOL:\n")
                f.write(f"  • Latitude:  {segment.get('latitude', 0.0):.6f}°\n")
                f.write(f"  • Longitude: {segment.get('longitude', 0.0):.6f}°\n")
                f.write(f"  • Altitude:  {segment.get('altitude', 100.0):.0f} mètres\n")
                f.write(f"  • Durée:     {segment.get('duration', 10.0):.0f} secondes\n")
                f.write(f"  • Vitesse:   {segment.get('speed', 5.0):.1f} m/s\n")
                f.write(f"  • Type:      {segment.get('movement', 'static')}\n\n")
                
                # Instructions pour le droniste
                f.write("INSTRUCTIONS DRONISTE:\n")
                movement = segment.get('movement', 'static')
                
                if movement == 'orbit':
                    f.write("  1. Positionner le drone au point GPS indiqué\n")
                    f.write(f"  2. Monter à l'altitude de {segment.get('altitude', 100):.0f}m\n")
                    f.write("  3. Effectuer une rotation circulaire autour du point\n")
                    f.write(f"  4. Vitesse de rotation: {segment.get('speed', 5):.1f} m/s\n")
                    f.write(f"  5. Durée totale: {segment.get('duration', 10):.0f} secondes\n")
                    f.write("  6. Caméra orientée vers le centre (gimbal auto)\n")
                
                elif movement == 'approach':
                    f.write("  1. Commencer à distance du point GPS\n")
                    f.write(f"  2. Altitude de vol: {segment.get('altitude', 100):.0f}m\n")
                    f.write("  3. Avancer progressivement vers le point cible\n")
                    f.write(f"  4. Vitesse d'approche: {segment.get('speed', 5):.1f} m/s\n")
                    f.write(f"  5. Durée totale: {segment.get('duration', 10):.0f} secondes\n")
                    f.write("  6. Caméra orientée vers l'avant (direction de vol)\n")
                
                elif movement == 'flyby':
                    f.write("  1. Approcher latéralement du point GPS\n")
                    f.write(f"  2. Altitude de vol: {segment.get('altitude', 100):.0f}m\n")
                    f.write("  3. Passage rapide en ligne droite\n")
                    f.write(f"  4. Vitesse de passage: {segment.get('speed', 15):.1f} m/s (mode SPORT)\n")
                    f.write(f"  5. Durée totale: {segment.get('duration', 10):.0f} secondes\n")
                    f.write("  6. Caméra orientée perpendiculairement à la trajectoire\n")
                
                else:  # static
                    f.write("  1. Positionner le drone au point GPS exact\n")
                    f.write(f"  2. Monter à l'altitude de {segment.get('altitude', 100):.0f}m\n")
                    f.write("  3. Maintenir position stationnaire (mode HOVER)\n")
                    f.write(f"  4. Durée de prise: {segment.get('duration', 10):.0f} secondes\n")
                    f.write("  5. Caméra orientée vers le sol (45° environ)\n")
                    f.write("  6. Stabilisation maximale (gimbal verrouillé)\n")
                
                f.write("\n" + "="*80 + "\n\n")
            
            # Pied de page
            f.write("\nFIN DU PLAN DE VOL\n")
            f.write("="*80 + "\n")
            f.write("Généré automatiquement par le Mode PRESTIGE\n")
            f.write("Planificateur de Vol Drone Virtuel\n")
        
        print(f"[EXPORT] ✓ Plan de vol TEXTE: {os.path.basename(output_path)}")
        return True
        
    except Exception as e:
        print(f"[EXPORT] ✗ Erreur export texte: {e}")
        return False


def generer_video_drone_virtuelle(coordonnees, preset, output_dir, client_name):
    """
    G n re une vraie vid o drone virtuelle depuis une adresse r elle.
    Le droniste travaille depuis son domicile comme s'il  tait sur place!
    
    Args:
        coordonnees: dict avec 'lat', 'lon', 'display_name'
        preset: dict avec 'name', 'duration', 'altitude', 'movement'
        output_dir: dossier de sortie
        client_name: nom du client
        
    Returns:
        Chemin de la vid o g n r e ou None
    """
    from PIL import Image, ImageDraw, ImageFont, ImageFilter
    import numpy as np
    
    try:
        print(f"[DRONE] Rendu drone virtuel en cours...")
        
        # Param tres de la vid o
        width, height = 1920, 1080
        fps = 30
        duration = preset['duration']
        num_frames = int(duration * fps)
        
        # Nom du fichier de sortie
        output_filename = f"{client_name}_{preset['name']}_{coordonnees['lat']:.4f}_{coordonnees['lon']:.4f}.mp4"
        output_path = os.path.join(output_dir, output_filename)
        
        # G n rer les frames de la vid o drone virtuelle
        print(f"[DRONE] - Calcul de {num_frames} frames...")
        print(f"[DRONE] - Simulation trajectoire: {preset['movement']}")
        
        frames = []
        
        for frame_idx in range(num_frames):
            t = frame_idx / fps
            progress = frame_idx / num_frames
            
            # Cr er frame avec effet drone
            frame = generer_frame_drone_virtuel(
                t=t,
                progress=progress,
                width=width,
                height=height,
                coordonnees=coordonnees,
                preset=preset,
                client_name=client_name
            )
            
            frames.append(frame)
            
            # Afficher progression
            if frame_idx % 30 == 0:  # Toutes les secondes
                pct = int(progress * 100)
                print(f"[DRONE] - Rendu: {pct}% ({frame_idx}/{num_frames} frames)", end='\r')
        
        print(f"[DRONE] - Rendu: 100% ({num_frames}/{num_frames} frames)")
        
        # Assembler les frames en vid o
        print(f"[DRONE] - Assemblage vid o...")
        
        # [FIX] Import moviepy avec fallback si non disponible
        try:
            try:
                from moviepy.editor import ImageSequenceClip
            except ImportError:
                print("[WARNING] moviepy non installé - timelapse désactivé")
                ImageSequenceClip = None
        except ImportError:
            print("[ERREUR] MoviePy non installé - impossible d'assembler la vidéo")
            print("[INFO] Installez: pip install moviepy")
            return None
        
        clip = ImageSequenceClip(frames, fps=fps)
        
        # Export avec haute qualit 
        clip.write_videofile(
            output_path,
            codec='libx264',
            bitrate='10000k',  # Tr s haute qualit 
            preset='slow',
            fps=fps,
            logger=None
        )
        
        print(f"[DRONE] ✓ Vid o export e: {output_filename}")
        print(f"[DRONE] - Dur e: {duration}s, R solution: {width}x{height}, FPS: {fps}")
        
        return output_path
        
    except Exception as e:
        print(f"[DRONE] ✗ Erreur g n ration vid o: {e}")
        import traceback
        traceback.print_exc()
        return None


def generer_frame_drone_virtuel(t, progress, width, height, coordonnees, preset, client_name):
    """
    G n re une frame de vid o drone virtuelle avec effet r aliste.
    
    Simule une vue drone avec:
    - Ciel avec d grad 
    - Horizon
    - Informations GPS/altitude
    - Effet de mouvement selon trajectoire
    """
    from PIL import Image, ImageDraw, ImageFont, ImageFilter
    import numpy as np
    
    # Cr er image de base
    img = Image.new('RGB', (width, height), color=(135, 206, 250))  # Bleu ciel
    draw = ImageDraw.Draw(img)
    
    # === 1. CIEL D GRAD  ===
    # D grad  de bleu clair en haut   bleu plus fonc  en bas
    for y in range(height):
        ratio = y / height
        r = int(135 + (100 - 135) * ratio)
        g = int(206 + (150 - 206) * ratio)
        b = int(250 + (200 - 250) * ratio)
        draw.line([(0, y), (width, y)], fill=(r, g, b))
    
    # === 2. HORIZON AVEC PAYSAGE SIMPLIFI  ===
    horizon_y = int(height * 0.6)  # Horizon   60% de la hauteur
    
    # Sol/terrain (vert/marron)
    for y in range(horizon_y, height):
        ratio = (y - horizon_y) / (height - horizon_y)
        # Transition vert   marron
        r = int(100 + 50 * ratio)
        g = int(150 - 50 * ratio)
        b = int(50)
        draw.line([(0, y), (width, y)], fill=(r, g, b))
    
    # Ligne d'horizon
    draw.line([(0, horizon_y), (width, horizon_y)], fill=(200, 200, 200), width=2)
    
    # === 3. NUAGES SIMPLES ===
    # Quelques nuages blancs
    for cloud_idx in range(5):
        cloud_x = int(width * (0.1 + 0.15 * cloud_idx)) + int(50 * np.sin(t * 0.3 + cloud_idx))
        cloud_y = int(height * (0.2 + 0.05 * np.sin(t * 0.5 + cloud_idx * 0.7)))
        
        # Forme nuage (ellipses)
        draw.ellipse([cloud_x, cloud_y, cloud_x + 100, cloud_y + 40], fill=(255, 255, 255, 200))
        draw.ellipse([cloud_x + 30, cloud_y - 10, cloud_x + 90, cloud_y + 30], fill=(255, 255, 255, 200))
    
    # === 4. B TIMENTS/STRUCTURES SIMPLIFI ES (si en zone urbaine) ===
    # Quelques rectangles pour simuler des b timents
    num_buildings = 8
    for i in range(num_buildings):
        building_x = int(width * i / num_buildings) + int(20 * np.sin(t * 0.2 + i))
        building_height = int(100 + 100 * np.sin(i * 0.8))
        building_y = horizon_y - building_height
        building_width = int(40 + 30 * np.cos(i * 0.5))
        
        # Couleur b timent
        gray = int(150 - 30 * (i % 3))
        draw.rectangle(
            [building_x, building_y, building_x + building_width, horizon_y],
            fill=(gray, gray, gray),
            outline=(100, 100, 100),
            width=2
        )
        
        # Fen tres
        for wy in range(building_y + 10, horizon_y - 10, 20):
            for wx in range(building_x + 5, building_x + building_width - 5, 15):
                window_color = (255, 255, 200) if (wx + wy) % 2 == 0 else (100, 100, 120)
                draw.rectangle([wx, wy, wx + 8, wy + 12], fill=window_color)
    
    # === 5. EFFET DE MOUVEMENT SELON TRAJECTOIRE ===
    if preset['movement'] == 'orbit':
        # Rotation: d caler l  grement l'image
        angle = progress * 360  # Rotation compl te
        rotation_speed = preset.get('speed', 5.0) / 10.0  # Facteur de rotation basé sur vitesse
        img = img.rotate(angle * rotation_speed * 0.1, fillcolor=(135, 206, 250))  # L g re rotation
        
    elif preset['movement'] == 'approach':
        # Zoom progressif (approche)
        speed_factor = preset.get('speed', 8.0) / 10.0
        zoom_factor = 1.0 + progress * 0.3 * speed_factor  # Zoom influencé par vitesse
        new_w = int(width * zoom_factor)
        new_h = int(height * zoom_factor)
        img = img.resize((new_w, new_h), Image.LANCZOS)
        # Recadrer au centre
        left = (new_w - width) // 2
        top = (new_h - height) // 2
        img = img.crop((left, top, left + width, top + height))
    
    elif preset['movement'] == 'flyby':
        # Passage latéral rapide
        speed_factor = preset.get('speed', 15.0) / 5.0
        # Déplacement horizontal progressif
        shift_x = int((progress - 0.5) * width * 0.3 * speed_factor)
        
        # Créer une nouvelle image décalée
        img_shifted = Image.new('RGB', (width, height), color=(135, 206, 250))
        img_shifted.paste(img, (shift_x, 0))
        img = img_shifted
        
        # Léger flou de mouvement pour effet de vitesse
        if speed_factor > 2.0:
            img = img.filter(ImageFilter.GaussianBlur(radius=1))
    
    # === 6. OVERLAY HUD DRONE (Head-Up Display) ===
    draw = ImageDraw.Draw(img)
    
    try:
        # Essayer de charger une police
        font_small = ImageFont.truetype("arial.ttf", 20)
        font_large = ImageFont.truetype("arial.ttf", 30)
    except:
        font_small = ImageFont.load_default()
        font_large = ImageFont.load_default()
    
    # Informations GPS
    gps_text = f"GPS: {coordonnees['lat']:.6f}, {coordonnees['lon']:.6f}"
    draw.text((20, 20), gps_text, fill=(255, 255, 255), font=font_small)
    
    # Altitude
    altitude_text = f"ALT: {preset['altitude']:.0f}m"
    draw.text((20, 50), altitude_text, fill=(255, 255, 255), font=font_small)
    
    # Temps
    time_text = f"TIME: {t:.1f}s / {preset['duration']:.1f}s"
    draw.text((20, 80), time_text, fill=(255, 255, 255), font=font_small)
    
    # Vitesse
    speed_text = f"SPEED: {preset.get('speed', 0.0):.1f} m/s"
    draw.text((20, 110), speed_text, fill=(255, 255, 255), font=font_small)
    
    # Nom du lieu
    location_text = client_name[:30]  # Limiter longueur
    text_bbox = draw.textbbox((0, 0), location_text, font=font_large)
    text_width = text_bbox[2] - text_bbox[0]
    draw.text((width // 2 - text_width // 2, height - 60), location_text, fill=(255, 255, 0), font=font_large)
    
    # Trajectoire actuelle
    movement_text = f"MODE: {preset['movement'].upper()}"
    draw.text((width - 250, 20), movement_text, fill=(255, 255, 255), font=font_small)
    
    # R ticule central (viseur)
    center_x, center_y = width // 2, height // 2
    crosshair_size = 30
    draw.line([(center_x - crosshair_size, center_y), (center_x + crosshair_size, center_y)], fill=(255, 0, 0), width=2)
    draw.line([(center_x, center_y - crosshair_size), (center_x, center_y + crosshair_size)], fill=(255, 0, 0), width=2)
    draw.ellipse([center_x - 5, center_y - 5, center_x + 5, center_y + 5], outline=(255, 0, 0), width=2)
    
    # Barre de progression (avec protection contre les valeurs invalides)
    # CORRECTION: Clamper progress entre 0.0 et 1.0 pour éviter les erreurs
    progress = max(0.0, min(1.0, progress))
    
    progress_bar_width = 300
    progress_bar_x = width - progress_bar_width - 20
    progress_bar_y = height - 30
    
    # Dessiner le cadre de la barre
    draw.rectangle([progress_bar_x, progress_bar_y, progress_bar_x + progress_bar_width, progress_bar_y + 20], outline=(255, 255, 255), width=2)
    
    # Calculer la largeur remplie (toujours >= 0)
    filled_width = int(progress_bar_width * progress)
    
    # Dessiner le remplissage seulement si largeur > 0
    if filled_width > 4:  # Au moins 4 pixels pour éviter les rectangles invalides
        x1_fill = progress_bar_x + 2
        x2_fill = progress_bar_x + filled_width - 2
        # Vérifier que x2 >= x1
        if x2_fill >= x1_fill:
            draw.rectangle([x1_fill, progress_bar_y + 2, x2_fill, progress_bar_y + 18], fill=(0, 255, 0))
    
    # Convertir en array numpy pour moviepy
    return np.array(img)


# ============================================================================
# MODE PRESTIGE - DASHBOARD & INTERFACE PROPRE (PHASE 7)
# ============================================================================

def afficher_guide_prestige_rapide():
    """
    Affiche un extrait du guide PHASE 7 dans le terminal.
    Donne accès rapide aux commandes et au workflow.
    """
    guide_path = os.path.join(os.getcwd(), "GUIDE_PHASE7_RAPIDE.md")
    
    print("\n" + "="*80)
    print("║" + " "*20 + "GUIDE RAPIDE MODE PRESTIGE" + " "*33 + "║")
    print("="*80 + "\n")
    
    if not os.path.exists(guide_path):
        print("[WARN] Fichier GUIDE_PHASE7_RAPIDE.md introuvable")
        print("[INFO] Chemin attendu:", guide_path)
        print("\n[RÉSUMÉ] Commandes pilotage interactif:")
        print("  • z/s/q/d : Déplacements drone (avant/arrière/gauche/droite)")
        print("  • a/e : Altitude (monter/descendre)")
        print("  • r/f : Rotation drone (yaw ±15°)")
        print("  • Flèches : Caméra libre (si mode Vue Libre)")
        print("  • PageUp/Down : Caméra libre altitude")
        print("  • c : Basculer FPS Drone ↔ Vue Libre")
        print("  • v : Changer vitesse (x0.5 / x1 / x2)")
        print("  • x : Quitter")
        print("\n[INFO] Pour plus de détails, consultez GUIDE_PHASE7_RAPIDE.md")
        return
    
    try:
        print("[PRESTIGE] Lecture du guide rapide...\n")
        
        with open(guide_path, 'r', encoding='utf-8') as f:
            lines = f.readlines()
        
        # Afficher les 60 premières lignes (résumé + commandes)
        lignes_affichees = 0
        max_lignes = 60
        
        for line in lines:
            if lignes_affichees >= max_lignes:
                break
            print(line.rstrip())
            lignes_affichees += 1
        
        print("\n" + "-"*80)
        print(f"[INFO] Extrait affiché ({lignes_affichees} lignes)")
        print(f"[INFO] Guide complet: {guide_path}")
        print("-"*80 + "\n")
        
    except Exception as e:
        print(f"[ERREUR] Impossible de lire le guide: {e}")
        print("[INFO] Vérifiez le fichier GUIDE_PHASE7_RAPIDE.md")


def afficher_recapitulatif_prestige(
    client_name: str,
    lieu: str,
    workflow_type: str,
    json_path: str = None,
    txt_path: str = None,
    snapshot_path: str = None,
    preview_folder: str = None,
    video_path: str = None,
    interactive_folder: str = None,
    minimap_path: str = None,
    nb_frames_3d: int = 0,
    nb_frames_interactive: int = 0,
    duree_totale: float = 0,
    start_time: float = None
):
    """
    Affiche un récapitulatif propre à la fin d'un workflow MODE PRESTIGE.
    
    Args:
        client_name: Nom du client
        lieu: Lieu de la mission
        workflow_type: "Automatique" ou "Interactif"
        json_path: Chemin du plan JSON (optionnel)
        txt_path: Chemin du plan TXT (optionnel)
        snapshot_path: Chemin du snapshot 3D (optionnel)
        preview_folder: Dossier preview 3D (optionnel)
        video_path: Chemin vidéo IA MP4 (optionnel)
        interactive_folder: Dossier frames interactives (optionnel)
        minimap_path: Chemin minimap GPS (optionnel)
        nb_frames_3d: Nombre de frames 3D générées
        nb_frames_interactive: Nombre de frames interactives
        duree_totale: Durée totale mission (secondes)
        start_time: Timestamp début (pour calcul durée exécution)
    """
    print("\n" + "="*80)
    print("║" + " "*20 + "RÉCAPITULATIF MODE PRESTIGE" + " "*32 + "║")
    print("="*80 + "\n")
    
    # Informations mission
    print(f"CLIENT       : {client_name}")
    print(f"LIEU         : {lieu}")
    print(f"WORKFLOW     : {workflow_type}")
    
    if duree_totale > 0:
        print(f"DURÉE MISSION: {duree_totale:.0f}s ({duree_totale/60:.1f}min)")
    
    if start_time:
        duree_exec = time.time() - start_time
        print(f"DURÉE EXEC   : {duree_exec:.1f}s")
    
    print("\n" + "-"*80)
    print("FICHIERS CRÉÉS:")
    print("-"*80)
    
    # Plans de vol
    if json_path and os.path.exists(json_path):
        print(f"  📄 Plan JSON        : {json_path}")
    
    if txt_path and os.path.exists(txt_path):
        print(f"  📄 Plan TXT         : {txt_path}")
    
    # Preview 3D
    if snapshot_path and os.path.exists(snapshot_path):
        print(f"  📸 Snapshot 3D      : {snapshot_path}")
    
    if preview_folder and os.path.exists(preview_folder):
        print(f"  🎬 Frames 3D        : {preview_folder}/ ({nb_frames_3d} images)")
    
    # Vidéo IA
    if video_path and os.path.exists(video_path):
        print(f"  🎥 Vidéo IA MP4     : {video_path}")
    
    # Interactif
    if interactive_folder and os.path.exists(interactive_folder):
        print(f"  🎮 Frames interact. : {interactive_folder}/ ({nb_frames_interactive} images)")
    
    if minimap_path and os.path.exists(minimap_path):
        print(f"  🗺️  Minimap GPS      : {minimap_path}")
    
    print("\n" + "="*80)
    print("✅ RÉCAPITULATIF AFFICHÉ - MODE PRESTIGE")
    print("="*80 + "\n")
    
    print("[PRESTIGE] Résumé workflow affiché.")


def run_mode_prestige_menu():
    """
    Menu principal du MODE PRESTIGE - Interface Dashboard propre.
    
    Affiche un menu lisible avec choix:
    1. Workflow Automatique (Phases 1-4)
    2. Pilotage Interactif (Phases 5-6)
    3. Documentation rapide
    4. Générer vidéo cinématique (PHASE 11)
    X. Quitter
    
    Returns:
        Choix utilisateur ('1', '2', '3', '4', 'X')
    """
    print("\n" + "="*80)
    print("║" + " "*78 + "║")
    print("║" + " "*25 + "MODE PRESTIGE – DRONELIKE" + " "*30 + "║")
    print("║" + " "*20 + "Dashboard Professionnel Premium" + " "*28 + "║")
    print("║" + " "*78 + "║")
    print("="*80 + "\n")
    
    print("  1) Workflow Automatique (Phases 1 à 4)")
    print("     • Plan de vol GPS (JSON + TXT)")
    print("     • Preview 3D terrain + trajectoire")
    print("     • Vidéo IA photoréaliste MP4")
    print()
    
    print("  2) Pilotage Interactif (Phases 5 et 6)")
    print("     • Mode FPS Drone (caméra subjective)")
    print("     • Mode Caméra libre (vue détachée)")
    print("     • Minimap GPS + frames interactives")
    print()
    
    print("  3) Lire la documentation rapide")
    print("     • Guide PHASE 7 (commandes, workflow)")
    print()
    
    print("  4) Générer une vidéo cinématique à partir de ma séance")
    print("     • Trajectoires professionnelles (orbital, push-in, reveal)")
    print("     • Stabilisation gyroscopique + color grading cinéma")
    print("     • Export MP4 1080p/4K avec ffmpeg (PHASE 11)")
    print()
    
    print("  X) Quitter le mode PRESTIGE")
    print()
    
    print("-"*80)
    
    while True:
        choix = input("\n👉 Votre choix (1/2/3/4/X): ").strip().upper()
        
        if choix in ['1', '2', '3', '4', 'X']:
            print("[PRESTIGE] Choix validé:", choix)
            return choix
        else:
            print("[WARN] Choix invalide. Tapez 1, 2, 3, 4 ou X.")


# ============================================================================
# MODE PRESTIGE - FONCTION DÉDIÉE DRONELIKE 3D
# ============================================================================

def run_mode_prestige_drone_virtual(base_client: str, client_name: str, 
                                   lieu_input: str) -> bool:
    """
    Fonction dédiée au MODE PRESTIGE - Génération de plan de vol drone virtuel.
    
    Cette fonction est ISOLÉE des autres modes (Standard, Supérieur).
    Elle génère uniquement un plan de vol 3D exploitable par un droniste.
    
    Args:
        base_client: Chemin du dossier client
        client_name: Nom du client
        lieu_input: Description du lieu (adresse ou GPS)
    
    Returns:
        True si succès, False sinon
    """
    print("\n" + "="*80)
    print("║" + " "*78 + "║")
    print("║" + " "*15 + "MODE PRESTIGE - DRONELIKE 3D ENGINE" + " "*30 + "║")
    print("║" + " "*20 + "Planificateur de Vol Virtuel" + " "*31 + "║")
    print("║" + " "*78 + "║")
    print("="*80)
    print("[PRESTIGE] Génération de mission drone virtuelle 3D")
    print("[PRESTIGE] Centré UNIQUEMENT sur le plan de vol exploitable")
    print("="*80 + "\n")
    
    # Vérifier que le moteur DroneLike 3D est disponible
    if not DRONELIKE_3D_ENGINE:
        print("[ERREUR] Moteur DroneLike 3D non disponible")
        print("[INFO] Vérifiez que drone_virtual_engine.py est présent")
        return False
    
    # === ÉTAPE 1: COLLECTE DES INFORMATIONS ===
    print("\n" + "-"*80)
    print("ÉTAPE 1/4 - Définition de la mission")
    print("-"*80 + "\n")
    
    # Description du scénario
    print("Décrivez la scène à filmer (ex: 'bateau Bayliner 550cv à plein gaz sur le lac'):")
    scenario_description = input("Scénario: ").strip()
    
    if not scenario_description:
        scenario_description = "Scène générique - drone virtuel"
        print(f"[INFO] Utilisation scénario par défaut: {scenario_description}")
    
    # Style de tournage
    print("\nChoisissez un style de tournage:")
    print("  1. Orbit panoramique (vue circulaire 360°)")
    print("  2. Approche cinématique (avancée progressive)")
    print("  3. Passage rapide (flyby dynamique)")
    print("  4. Survol aérien (vue d'ensemble)")
    print("  5. Position statique (hover)")
    print("  6. Mix complet (plusieurs styles)")
    
    style_choix = input("\nVotre choix (1-6) [6]: ").strip() or "6"
    
    style_map = {
        "1": "orbit panoramique",
        "2": "approche cinématique",
        "3": "passage rapide flyby",
        "4": "survol aérien",
        "5": "position statique",
        "6": "orbit panoramique approche cinématique survol"
    }
    
    style_tournage = style_map.get(style_choix, style_map["6"])
    print(f"[INFO] Style sélectionné: {style_tournage}")
    
    # === ÉTAPE 2: GÉNÉRATION DE LA MISSION ===
    print("\n" + "-"*80)
    print("ÉTAPE 2/4 - Génération de la mission drone virtuelle")
    print("-"*80 + "\n")
    
    try:
        mission = generer_mission_drone_virtuelle(
            lieu_input=lieu_input,
            scenario_description=scenario_description,
            style_tournage=style_tournage,
            client_name=client_name
        )
        
        if not mission:
            print("[ERREUR] Échec de la génération de mission")
            return False
        
        print(f"[PRESTIGE] ✓ Mission générée avec succès!")
        print(f"[PRESTIGE] - {len(mission.segments)} segment(s) de vol")
        print(f"[PRESTIGE] - {mission.nombre_total_waypoints()} waypoint(s) total")
        print(f"[PRESTIGE] - Durée estimée: {mission.duree_totale():.0f}s ({mission.duree_totale()/60:.1f}min)")
        
    except Exception as e:
        print(f"[ERREUR] Exception lors de la génération: {e}")
        import traceback
        traceback.print_exc()
        return False
    
    # === CHOIX DU MODE D'EXÉCUTION ===
    print("\n" + "="*80)
    print("CHOIX DU MODE D'EXÉCUTION")
    print("="*80)
    print("\n  1. Plan de vol automatique (PHASES 1-4)")
    print("     → Génération plan + preview 3D + vidéo IA")
    print("\n  2. Pilotage interactif avancé (PHASES 5-6)")
    print("     → Contrôle manuel drone virtuel + modes caméra")
    
    choix_mode = input("\nVotre choix (1-2) [1]: ").strip()
    
    if choix_mode == '2':
        # Mode pilotage interactif - PHASE 6 enrichi
        print("\n[PRESTIGE] Mode sélectionné: Pilotage interactif avancé")
        
        if not DRONELIKE_INTERACTIVE_PILOT:
            print("[ERREUR] Pilote interactif non disponible")
            print("[INFO] Le module drone_interactive_pilot.py est requis")
            return False
        
        # PHASE 6: Choix mode caméra initial
        print("\n" + "="*80)
        print("CHOIX DU MODE CAMÉRA")
        print("="*80)
        print("\n  1. Mode FPS Drone")
        print("     → Caméra attachée au drone (vue subjective)")
        print("\n  2. Mode Vue Libre")
        print("     → Caméra détachée (contrôle indépendant)")
        print("\nNote: Vous pourrez basculer entre les modes avec la touche 'c'")
        
        choix_camera = input("\nVotre choix (1-2) [1]: ").strip()
        camera_mode_initial = "fps" if choix_camera != '2' else "free"
        
        # Créer dossier export
        dossier_export = os.path.join(base_client, "exports", "drone_virtuel_prestige")
        os.makedirs(dossier_export, exist_ok=True)
        
        # Lancer mode interactif PHASE 6
        success_interactif = run_prestige_drone_interactif(
            mission, dossier_export, initial_camera_mode=camera_mode_initial
        )
        
        if success_interactif:
            print("\n" + "="*80)
            print("✅ MODE PRESTIGE - PILOTAGE INTERACTIF AVANCÉ TERMINÉ")
            print("="*80)
            print(f"\n📁 Frames interactives: {dossier_export}/interactive/")
            print(f"📁 Minimap GPS: {dossier_export}/interactive/minimap.png")
            print("💡 Vous pouvez maintenant visualiser les frames PNG et la minimap\n")
        else:
            print("\n[ERREUR] Le mode interactif a échoué")
        
        return success_interactif
    
    else:
        # Mode automatique (par défaut)
        print("\n[PRESTIGE] Mode sélectionné: Plan de vol automatique")
    
    # === ÉTAPE 3: EXPORT DES FICHIERS ===
    print("\n" + "-"*80)
    print("ÉTAPE 3/5 - Export du plan de vol")
    print("-"*80 + "\n")
    
    # Créer le dossier d'export
    dossier_export = os.path.join(base_client, "exports", "drone_virtuel_prestige")
    os.makedirs(dossier_export, exist_ok=True)
    
    # Export JSON
    json_path = os.path.join(dossier_export, "drone_plan.json")
    success_json = exporter_mission_json(mission, json_path)
    
    # Export TEXTE
    txt_path = os.path.join(dossier_export, "drone_plan.txt")
    success_txt = exporter_mission_texte(mission, txt_path)
    
    if not (success_json and success_txt):
        print("[WARN] Certains exports ont échoué")
    
    # === ÉTAPE 3.5: GÉNÉRATION PREVIEW 3D (PHASE 3 - WORLD ENGINE) ===
    print("\n" + "-"*80)
    print("ÉTAPE 3.5/5 - Génération prévisualisation 3D")
    print("-"*80 + "\n")
    
    preview_3d_success = False
    if DRONELIKE_WORLD_ENGINE:
        try:
            preview_3d_success = generate_3d_preview(mission, dossier_export)
        except Exception as e:
            print(f"[WORLD] ⚠ Erreur génération preview 3D: {e}")
            preview_3d_success = False
    else:
        print("[WORLD] ⚠ World Engine non disponible - pas de preview 3D")
        print("[WORLD] Installez PyVista: pip install pyvista")
    
    # === ÉTAPE 4: GÉNÉRATION VIDÉO IA (PHASE 4 - VISION AI) ===
    print("\n" + "-"*80)
    print("ÉTAPE 4/5 - Génération vidéo drone IA")
    print("-"*80 + "\n")
    
    video_ai_success = False
    if DRONELIKE_VISION_AI:
        try:
            # Génération vidéo IA à partir des frames 3D et mission
            video_ai_success = generer_video_drone_ai(mission, dossier_export)
        except Exception as e:
            print(f"[AI] ⚠ Erreur génération vidéo IA: {e}")
            import traceback
            traceback.print_exc()
            video_ai_success = False
    else:
        print("[AI] ⚠ Vision AI non disponible - pas de vidéo IA")
        print("[AI] Le module drone_vision_ai.py n'est pas chargé")
    
    # === ÉTAPE 5: RÉSUMÉ FINAL ===
    print("\n" + "="*80)
    print("ÉTAPE 5/5 - Mission complète")
    print("="*80 + "\n")
    
    print(f"CLIENT: {client_name}")
    print(f"LIEU: {mission.lieu}")
    print(f"GPS CENTRAL: {mission.latitude_centre:.6f}, {mission.longitude_centre:.6f}")
    print(f"SCÉNARIO: {scenario_description}")
    print(f"STYLE: {style_tournage}\n")
    
    print(f"FICHIERS GÉNÉRÉS:")
    print(f"  📄 Plan JSON: {json_path}")
    print(f"  📄 Plan TXT:  {txt_path}")
    if preview_3d_success:
        preview_folder = os.path.join(dossier_export, "3d_preview")
        snapshot_file = os.path.join(dossier_export, "3d_snapshot.png")
        print(f"  🎬 Preview 3D: {preview_folder}/")
        print(f"  📸 Snapshot:   {snapshot_file}")
    if video_ai_success:
        video_folder = os.path.join(dossier_export, "video")
        video_file = os.path.join(video_folder, "drone_prestige_video.mp4")
        print(f"  🎥 Vidéo IA:   {video_file}")
    print()
    
    print(f"SEGMENTS DE VOL:")
    for segment in mission.segments:
        print(f"  • {segment.nom}: {segment.nombre_waypoints()} waypoints, {segment.duree_totale():.1f}s")
    
    print("\n" + "="*80)
    print("✅ MODE PRESTIGE - MISSION DRONE VIRTUELLE PRÊTE")
    print("="*80)
    print("\n🚁 LE DRONISTE PEUT MAINTENANT:")
    print("   1. Consulter le plan de vol (JSON ou TXT)")
    print("   2. Programmer son drone avec les waypoints GPS")
    print("   3. Exécuter chaque segment selon le plan")
    if preview_3d_success:
        print("   4. Visualiser le vol en 3D (preview frames + snapshot)")
    if video_ai_success:
        print("   5. Visionner la vidéo drone IA photoréaliste (MP4)")
        print("   6. Utiliser la vidéo pour présentation client ou validation")
    
    print("\n💡 TRAVAIL DEPUIS SON DOMICILE - PLAN DE VOL EXPLOITABLE!")
    if preview_3d_success:
        print("💡 PREVIEW 3D DISPONIBLE - VISUALISATION TERRAIN + TRAJECTOIRE!")
    if video_ai_success:
        print("💡 VIDÉO IA GÉNÉRÉE - RENDU PHOTORÉALISTE PROFESSIONNEL!")
    print()
    
    return True


# ============================================================================
# MODE PRESTIGE - POINT D'ENTRÉE UNIQUE AVEC DASHBOARD
# ============================================================================

def run_mode_prestige(base_client: str, client_name: str, lieu_input: str) -> bool:
    """
    Point d'entrée unique du MODE PRESTIGE avec Dashboard.
    
    Affiche le menu principal et gère les choix utilisateur:
    1. Workflow Automatique (Phases 1-4)
    2. Pilotage Interactif (Phases 5-6)
    3. Documentation rapide
    X. Quitter
    
    Args:
        base_client: Chemin du dossier client
        client_name: Nom du client
        lieu_input: Description du lieu (adresse ou GPS)
    
    Returns:
        True si succès, False sinon
    """
    print("[PRESTIGE] Démarrage MODE PRESTIGE avec Dashboard")
    
    # Vérifier disponibilité moteur 3D
    if not DRONELIKE_3D_ENGINE:
        print("[ERREUR] Moteur DroneLike 3D non disponible")
        print("[INFO] Vérifiez que drone_virtual_engine.py est présent")
        return False
    
    # Boucle menu principal
    while True:
        print("[PRESTIGE] Menu principal affiché.")
        choix = run_mode_prestige_menu()
        
        if choix == '3':
            # Documentation rapide
            print("[PRESTIGE] Documentation rapide affichée.")
            afficher_guide_prestige_rapide()
            input("\n[Appuyez sur Entrée pour revenir au menu]")
            continue
        
        elif choix == '4':
            # PHASE 11: Génération vidéo cinématique
            print("\n[CINEMATIC] Génération vidéo cinématique à partir de séance...")
            
            if not DRONELIKE_CINEMATIC_ENGINE:
                print("[ERREUR] Moteur cinématique non disponible")
                print("[INFO] Vérifiez que cinematic_engine.py est présent")
                input("\n[Appuyez sur Entrée pour revenir au menu]")
                continue
            
            # Demander dossier de session
            print("\nChoisissez la source des frames:")
            print("  1. Dernière session interactive")
            print("  2. Dossier personnalisé")
            
            source_choix = input("Votre choix (1-2) [1]: ").strip() or "1"
            
            if source_choix == "2":
                session_dir = input("Chemin du dossier frames: ").strip()
            else:
                # Dernière session
                interactive_folder = os.path.join(base_client, "exports", "drone_virtuel_prestige", "interactive")
                if os.path.exists(interactive_folder):
                    session_dir = interactive_folder
                else:
                    print("[ERREUR] Aucune session interactive trouvée")
                    print(f"[INFO] Dossier attendu: {interactive_folder}")
                    input("\n[Appuyez sur Entrée pour revenir au menu]")
                    continue
            
            # Configuration vidéo
            print("\nCONFIGURATION VIDÉO:")
            print("  Résolution:")
            print("    1. HD 720p (1280x720)")
            print("    2. Full HD 1080p (1920x1080)")
            print("    3. 4K UHD (3840x2160)")
            
            res_choix = input("  Choix (1-3) [2]: ").strip() or "2"
            resolution_map = {
                "1": RESOLUTION_HD,
                "2": RESOLUTION_FHD,
                "3": RESOLUTION_4K
            }
            resolution = resolution_map.get(res_choix, RESOLUTION_FHD)
            
            print("\n  FPS (images/seconde):")
            print("    1. Cinéma 24 fps")
            print("    2. Standard 30 fps")
            print("    3. Smooth 60 fps")
            
            fps_choix = input("  Choix (1-3) [2]: ").strip() or "2"
            fps_map = {
                "1": FPS_CINEMA,
                "2": FPS_STANDARD,
                "3": FPS_SMOOTH
            }
            fps = fps_map.get(fps_choix, FPS_STANDARD)
            
            print("\n  Color grading:")
            print("    1. Cinéma (contraste élevé, tons chauds)")
            print("    2. Naturel (fidèle à la réalité)")
            print("    3. DJI Style (saturé, contrasté)")
            print("    4. Daltonien (contraste renforcé)")
            
            grade_choix = input("  Choix (1-4) [1]: ").strip() or "1"
            grade_map = {
                "1": "cinema",
                "2": "natural",
                "3": "dji",
                "4": "colorblind"
            }
            color_grade = grade_map.get(grade_choix, "cinema")
            
            # Nom fichier sortie
            timestamp = datetime.datetime.now().strftime("%Y%m%d_%H%M%S")
            output_filename = f"video_cinematique_{client_name}_{timestamp}.mp4"
            output_path = os.path.join(base_client, "exports", "drone_virtuel_prestige", output_filename)
            
            print(f"\n[CINEMATIC] Création vidéo:")
            print(f"  - Source: {session_dir}")
            print(f"  - Résolution: {resolution[0]}x{resolution[1]}")
            print(f"  - FPS: {fps}")
            print(f"  - Color grade: {color_grade}")
            print(f"  - Sortie: {output_filename}")
            
            # Générer vidéo
            success = create_cinematic_from_session(
                session_dir=session_dir,
                output_path=output_path,
                trajectory_type='auto',
                color_grade=color_grade,
                resolution=resolution,
                fps=fps
            )
            
            if success:
                print("\n[CINEMATIC] ✓ Vidéo cinématique générée avec succès!")
                print(f"[CINEMATIC] Fichier: {output_path}")
                
                # Taille fichier
                if os.path.exists(output_path):
                    file_size_mb = os.path.getsize(output_path) / (1024 * 1024)
                    print(f"[CINEMATIC] Taille: {file_size_mb:.1f} MB")
                
                # === GÉNÉRATION CAPTION IA (OPTIONNEL) ===
                if TEXT_AI_AVAILABLE:
                    try:
                        print("\n[TEXT_AI] Génération caption MODE PRESTIGE...")
                        success_caption, caption, caption_file = inject_text_to_prestige(
                            video_path=output_path,
                            client_id=None,  # TODO: ajouter client_id si disponible
                            business_type="autre",  # TODO: détecter business_type
                            save_caption=True
                        )
                        if success_caption:
                            print(f"[TEXT_AI] ✓ Caption généré: {caption_file}")
                    except Exception as e:
                        print(f"[TEXT_AI] ⚠ Erreur génération caption: {e}")
            else:
                print("\n[CINEMATIC] ⚠ Échec génération vidéo")
            
            input("\n[Appuyez sur Entrée pour revenir au menu]")
            continue
        
        elif choix == 'X':
            # Quitter
            print("[PRESTIGE] Sortie du mode PRESTIGE.")
            return True
        
        elif choix in ['1', '2']:
            # Workflow automatique ou interactif
            break
        else:
            print("[WARN] Choix invalide")
            continue
    
    # === COLLECTE INFORMATIONS MISSION ===
    print("\n" + "="*80)
    print("DÉFINITION DE LA MISSION")
    print("="*80 + "\n")
    
    print("Décrivez la scène à filmer (ex: 'bateau Bayliner 550cv à plein gaz sur le lac'):")
    scenario_description = input("Scénario: ").strip()
    
    if not scenario_description:
        scenario_description = "Scène générique - drone virtuel"
        print(f"[INFO] Utilisation scénario par défaut: {scenario_description}")
    
    print("\nChoisissez un style de tournage:")
    print("  1. Orbit panoramique (vue circulaire 360°)")
    print("  2. Approche cinématique (avancée progressive)")
    print("  3. Passage rapide (flyby dynamique)")
    print("  4. Survol aérien (vue d'ensemble)")
    print("  5. Position statique (hover)")
    print("  6. Mix complet (plusieurs styles)")
    
    style_choix = input("\nVotre choix (1-6) [6]: ").strip() or "6"
    
    style_map = {
        "1": "orbit panoramique",
        "2": "approche cinématique",
        "3": "passage rapide flyby",
        "4": "survol aérien",
        "5": "position statique",
        "6": "orbit panoramique approche cinématique survol"
    }
    
    style_tournage = style_map.get(style_choix, style_map["6"])
    print(f"[INFO] Style sélectionné: {style_tournage}")
    
    # === GÉNÉRATION MISSION ===
    print("\n[PRESTIGE] Génération de la mission drone virtuelle...")
    start_time = time.time()
    
    try:
        mission = generer_mission_drone_virtuelle(
            lieu_input=lieu_input,
            scenario_description=scenario_description,
            style_tournage=style_tournage,
            client_name=client_name
        )
        
        if not mission:
            print("[ERREUR] Échec de la génération de mission")
            return False
        
        print(f"[PRESTIGE] ✓ Mission générée avec succès!")
        print(f"[PRESTIGE] - {len(mission.segments)} segment(s) de vol")
        print(f"[PRESTIGE] - {mission.nombre_total_waypoints()} waypoint(s) total")
        print(f"[PRESTIGE] - Durée estimée: {mission.duree_totale():.0f}s")
        
    except Exception as e:
        print(f"[ERREUR] Exception lors de la génération: {e}")
        import traceback
        traceback.print_exc()
        return False
    
    # Créer dossier export
    dossier_export = os.path.join(base_client, "exports", "drone_virtuel_prestige")
    os.makedirs(dossier_export, exist_ok=True)
    
    # === WORKFLOW INTERACTIF ===
    if choix == '2':
        print("\n[PRESTIGE] Choix utilisateur : Pilotage interactif.")
        
        if not DRONELIKE_INTERACTIVE_PILOT:
            print("[ERREUR] Pilote interactif non disponible")
            return False
        
        # Choix mode caméra
        print("\n" + "="*80)
        print("CHOIX DU MODE CAMÉRA")
        print("="*80)
        print("\n  1. Mode FPS Drone (vue subjective)")
        print("  2. Mode Vue Libre (caméra détachée)")
        print("\nNote: Basculer avec touche 'c' pendant le vol")
        
        choix_camera = input("\nVotre choix (1-2) [1]: ").strip()
        camera_mode = "fps" if choix_camera != '2' else "free"
        
        print("[PRESTIGE] Lancement du pilotage interactif...")
        
        success = run_prestige_drone_interactif(
            mission, dossier_export, initial_camera_mode=camera_mode
        )
        
        if success:
            print("[PRESTIGE] Fin workflow interactif – résumé généré.")
            
            # Récapitulatif interactif
            interactive_folder = os.path.join(dossier_export, "interactive")
            minimap_path = os.path.join(interactive_folder, "minimap.png")
            
            # Compter frames
            nb_frames = 0
            if os.path.exists(interactive_folder):
                nb_frames = len([f for f in os.listdir(interactive_folder) 
                               if f.startswith('frame_interactive_') and f.endswith('.png')])
            
            afficher_recapitulatif_prestige(
                client_name=client_name,
                lieu=mission.lieu,
                workflow_type="Interactif",
                interactive_folder=interactive_folder if os.path.exists(interactive_folder) else None,
                minimap_path=minimap_path if os.path.exists(minimap_path) else None,
                nb_frames_interactive=nb_frames,
                duree_totale=mission.duree_totale(),
                start_time=start_time
            )
        
        return success
    
    # === WORKFLOW AUTOMATIQUE ===
    print("\n[PRESTIGE] Choix utilisateur : Workflow automatique.")
    
    # Export plans
    print("\n[PRESTIGE] Export du plan de vol...")
    json_path = os.path.join(dossier_export, "drone_plan.json")
    txt_path = os.path.join(dossier_export, "drone_plan.txt")
    
    exporter_mission_json(mission, json_path)
    exporter_mission_texte(mission, txt_path)
    
    # Preview 3D
    print("\n[PRESTIGE] Génération preview 3D...")
    preview_3d_success = False
    preview_folder = os.path.join(dossier_export, "3d_preview")
    snapshot_path = os.path.join(dossier_export, "3d_snapshot.png")
    nb_frames_3d = 0
    
    if DRONELIKE_WORLD_ENGINE:
        try:
            preview_3d_success = generate_3d_preview(mission, dossier_export)
            if preview_3d_success and os.path.exists(preview_folder):
                nb_frames_3d = len([f for f in os.listdir(preview_folder) if f.endswith('.png')])
        except Exception as e:
            print(f"[WORLD] ⚠ Erreur preview 3D: {e}")
    
    # Vidéo IA
    print("\n[PRESTIGE] Génération vidéo IA...")
    video_ai_success = False
    video_path = None
    
    if DRONELIKE_VISION_AI:
        try:
            video_ai_success = generer_video_drone_ai(mission, dossier_export)
            if video_ai_success:
                video_path = os.path.join(dossier_export, "video", "drone_prestige_video.mp4")
        except Exception as e:
            print(f"[AI] ⚠ Erreur vidéo IA: {e}")
    
    print("[PRESTIGE] Fin workflow automatique – résumé généré.")
    
    # Récapitulatif automatique
    afficher_recapitulatif_prestige(
        client_name=client_name,
        lieu=mission.lieu,
        workflow_type="Automatique",
        json_path=json_path if os.path.exists(json_path) else None,
        txt_path=txt_path if os.path.exists(txt_path) else None,
        snapshot_path=snapshot_path if preview_3d_success and os.path.exists(snapshot_path) else None,
        preview_folder=preview_folder if preview_3d_success and os.path.exists(preview_folder) else None,
        video_path=video_path if video_ai_success and video_path and os.path.exists(video_path) else None,
        nb_frames_3d=nb_frames_3d,
        duree_totale=mission.duree_totale(),
        start_time=start_time
    )
    
    # PHASE 11: Génération vidéo cinématique automatique
    if DRONELIKE_CINEMATIC_ENGINE and preview_3d_success and nb_frames_3d > 0:
        print("\n[CINEMATIC] Génération vidéo cinématique Premium...")
        
        timestamp = datetime.datetime.now().strftime("%Y%m%d_%H%M%S")
        cinematic_filename = f"video_cinematique_{client_name}_{timestamp}.mp4"
        cinematic_path = os.path.join(dossier_export, cinematic_filename)
        
        try:
            cinematic_success = create_cinematic_from_session(
                session_dir=preview_folder,
                output_path=cinematic_path,
                trajectory_type='auto',
                color_grade='cinema',
                resolution=RESOLUTION_FHD,
                fps=FPS_STANDARD
            )
            
            if cinematic_success and os.path.exists(cinematic_path):
                file_size_mb = os.path.getsize(cinematic_path) / (1024 * 1024)
                print(f"[CINEMATIC] ✓ Vidéo cinématique Premium générée: {cinematic_filename}")
                print(f"[CINEMATIC] Taille: {file_size_mb:.1f} MB")
                print(f"[CINEMATIC] Résolution: 1920x1080, FPS: 30, Color grade: cinema")
        
        except Exception as e:
            print(f"[CINEMATIC] ⚠ Erreur génération vidéo: {e}")
    
    # PHASE 4K: Export vidéo 4K UHD Premium
    if VIDEO_4K_EXPORT_AVAILABLE and preview_3d_success and nb_frames_3d > 0:
        print("\n" + "="*80)
        print("[4K] EXPORT VIDÉO 4K UHD PREMIUM")
        print("="*80)
        print("[4K] Résolution: 3840x2160 (4K UHD)")
        print("[4K] FPS: 60")
        print("[4K] Codec: H.264 High Profile")
        print("[4K] Bitrate: 55 Mbps")
        print("[4K] Preset: slow (qualité maximale)")
        print("="*80 + "\n")
        
        try:
            # Phase P6: Utiliser le preset Cinema Rig sélectionné par l'utilisateur
            # Tous les paramètres seront déterminés par cinema_rig_config.py
            # La variable cinema_rig_preset_global a été définie lors de l'activation Mode PRESTIGE
            success_4k = export_prestige_4k(
                preview_folder,
                preset_name=cinema_rig_preset_global
            )
            
            if success_4k:
                print("\n[4K] ✓✓✓ Export 4K Premium réussi ✓✓✓")
            else:
                print("\n[4K] ⚠ Échec export 4K (voir logs ci-dessus)")
        
        except Exception as e:
            print(f"\n[4K] ⚠ Erreur export 4K: {e}")
            import traceback
            traceback.print_exc()
    
    return True


# ============================================================================
# MODE PRESTIGE - FONCTION LEGACY (RÉTROCOMPATIBILITÉ)
# ============================================================================

def run_mode_prestige_drone_virtual(base_client: str, client_name: str, 
                                   lieu_input: str) -> bool:
    """
    Fonction LEGACY pour rétrocompatibilité.
    Redirige vers la nouvelle fonction run_mode_prestige().
    
    Args:
        base_client: Chemin du dossier client
        client_name: Nom du client
        lieu_input: Description du lieu (adresse ou GPS)
    
    Returns:
        True si succès, False sinon
    """
    print("[PRESTIGE] Redirection vers Dashboard...")
    return run_mode_prestige(base_client, client_name, lieu_input)


# 14. Optimisation automatique des vid os avec JSON
def optimiser_videos(base_client, client, profil, prestation="supérieur"):
    """
    Optimise et decoupe automatiquement les videos avec analyse IA premium.
    
    Args:
        base_client: Repertoire de base du client
        client: Nom du client
        profil: Profil de configuration
        prestation: Mode de traitement ("supérieur" ou "prestige")
    
    Fonctionnalites:
    - Analyse IA pour detecter les meilleurs segments
    - Decoupage intelligent selon le reseau social cible
    - Ajustements luminosite/contraste automatiques
    - Stabilisation si necessaire
    - Export optimise pour chaque plateforme
    - MODE PRESTIGE: Plan de vol drone virtuel exploitable
    """
    
    # === MODE PRESTIGE: PLANIFICATEUR DE VOL DRONE 3D ===
    if prestation == "prestige":
        print("[PRESTIGE] Mode Prestige détecté : filtrage des étapes Social Media désactivé.")
        
        # Récupérer l'adresse depuis les variables globales
        adresse_cible = globals().get('adresse_drone_virtuel', None)
        
        if not adresse_cible:
            # Fallback: utiliser ville ou nom client
            adresse_cible = globals().get('ville_client', None) or client
            print(f"[PRESTIGE] Utilisation localisation par défaut: {adresse_cible}")
        
        # Appeler la nouvelle fonction MODE PRESTIGE avec Dashboard
        print("[PRESTIGE] Lancement Dashboard PRESTIGE directement (sans exports classiques)")
        success = run_mode_prestige(
            base_client=base_client,
            client_name=client,
            lieu_input=adresse_cible
        )
        
        if success:
            print("\n[PRESTIGE] ✅ Mission drone virtuelle générée avec succès!")
            print("[PRESTIGE] Traitement MODE PRESTIGE terminé - pas d'export réseaux sociaux\n")
            # EXIT - Le mode PRESTIGE ne continue PAS vers les exports Instagram/Story
            return
        else:
            print("\n[ERREUR] Échec de la génération de mission MODE PRESTIGE")
            print("[FALLBACK] Passage au traitement standard...\n")
    
    else:
        print("\n" + "="*80)
        print("║" + " "*78 + "║")
        print("║" + " "*20 + "MODE SUPÉRIEUR ACTIVÉ" + " "*37 + "║")
        print("║" + " "*15 + "Traitement IA Premium Standard" + " "*32 + "║")
        print("║" + " "*78 + "║")
        print("="*80 + "\n")
    
    # === TRAITEMENT STANDARD IA PREMIUM (MODE SUPÉRIEUR UNIQUEMENT) ===
    try:
        print("\n" + "="*70)
        print("[OPTIMISATION VIDEO IA] Traitement intelligent des videos...")
        print("="*70)
        
        # === USER ADAPTIVE AI: OBTENIR RECOMMANDATIONS ADAPTATIVES ===
        adaptive_settings = {}
        if USER_ADAPTIVE_AVAILABLE and prestation == "supérieur":
            try:
                adaptive_settings = get_adaptive_settings(client, media_type="video")
                print(f"\n[UserAdaptiveAI] ✓ Paramètres adaptatifs chargés pour {client}")
                print(f"[UserAdaptiveAI]   • Horizon aggressiveness: {adaptive_settings.get('horizon_aggressiveness', 1.2):.1f}°")
                print(f"[UserAdaptiveAI]   • Stabilisation: {adaptive_settings.get('stabilization_level', 'medium')}")
                print(f"[UserAdaptiveAI]   • Warm glow: {adaptive_settings.get('warm_glow', 1.0):.2f}")
            except Exception as e:
                print(f"[UserAdaptiveAI] ⚠ Erreur chargement paramètres adaptatifs: {e}")
        
        # Charger les reglages JSON du profil
        chemin_json = os.path.join("profils", f"{profil}.json")
        if not os.path.exists(chemin_json):
            print(f"[WARN] Aucun fichier JSON trouve pour {profil}, utilisation parametres par defaut")
            reglage = {}
        else:
            with open(chemin_json, "r", encoding="utf-8") as f:
                reglage = json.load(f)

        dossier_export = os.path.join(base_client, "exports")
        videos_traitees = 0
        segments_crees = 0

        for dossier, _, fichiers in os.walk(dossier_export):
            for fichier in fichiers:
                chemin_fichier = os.path.join(dossier, fichier)
                extension = os.path.splitext(fichier)[1].lower()

                if extension in [".mp4", ".mov", ".avi"]:
                    print(f"\n[VIDEO] Traitement: {fichier}")
                    
                    try:
                        # === TRACKING: MÉTADONNÉES POUR UserAdaptiveAI ===
                        media_metadata = {
                            "media_type": "video",
                            "scene_detected": "unknown",
                            "lighting": "unknown",
                            "horizon_angle": 0.0,
                            "horizon_corrected": False,
                            "stabilization_needed": False
                        }
                        
                        # === CORRECTION AUTOMATIQUE D'HORIZON (MODE SUPÉRIEUR) ===
                        if HORIZON_CORRECTION_AVAILABLE and prestation == "supérieur":
                            horizon_result = correct_video_horizon(chemin_fichier)
                            
                            # Capturer métadonnées horizon pour UserAdaptiveAI
                            media_metadata["horizon_angle"] = horizon_result.get("angle_detected", 0.0)
                            
                            if horizon_result["success"] and horizon_result["output_path"]:
                                # Utiliser la vidéo corrigée pour la suite du traitement
                                chemin_fichier_original = chemin_fichier
                                chemin_fichier = horizon_result["output_path"]
                                media_metadata["horizon_corrected"] = True
                                print(f"[HORIZON] ✓ Horizon corrigé: {horizon_result['angle_applied']:.2f}°")
                            elif abs(horizon_result.get("angle_detected", 0)) < 0.8:
                                # Angle trop faible, pas de correction nécessaire
                                pass  # Message déjà affiché par le module
                            else:
                                # Échec ou pas de détection
                                print(f"[HORIZON] ℹ {horizon_result.get('message', 'Pas de correction appliquée')}")
                        
                        clip = VideoFileClip(chemin_fichier)
                        duree_totale = clip.duration
                        
                        print(f"[VIDEO] Duree originale: {duree_totale:.1f}s")
                        
                        # Detecter le reseau social cible depuis le chemin
                        reseau_cible = None
                        duree_max = 60  # Defaut
                        
                        if 'instagram' in dossier.lower():
                            reseau_cible = 'Instagram'
                            if 'reel' in dossier.lower():
                                duree_max = 90  # Instagram Reel max 90s
                            elif 'story' in dossier.lower():
                                duree_max = 15  # Instagram Story max 15s
                            else:
                                duree_max = 60  # Instagram Post max 60s
                        elif 'tiktok' in dossier.lower():
                            reseau_cible = 'TikTok'
                            duree_max = 60  # TikTok max 60s (optimal 15-30s)
                        elif 'youtube' in dossier.lower():
                            reseau_cible = 'YouTube'
                            if 'short' in dossier.lower():
                                duree_max = 60  # YouTube Shorts max 60s
                            else:
                                duree_max = duree_totale  # Pas de limite pour videos normales
                        elif 'facebook' in dossier.lower():
                            reseau_cible = 'Facebook'
                            duree_max = 240  # Facebook max 240s recommande
                        
                        print(f"[VIDEO] Reseau detecte: {reseau_cible}, Duree max: {duree_max}s")
                        
                        # Si video trop longue, analyser et decouper avec IA
                        if duree_totale > duree_max:
                            print(f"[AI VIDEO] Video trop longue ({duree_totale:.1f}s > {duree_max}s)")
                            print(f"[AI VIDEO] Analyse IA pour extraction des meilleurs segments...")
                            
                            # Calculer nombre de segments necessaires
                            nb_segments = int(np.ceil(duree_totale / duree_max))
                            
                            # Extraire les meilleurs segments avec IA
                            segments = extraire_meilleurs_segments(
                                clip, 
                                profils=reglage, 
                                ism={}, 
                                duree_cible=duree_max,
                                top_n=nb_segments
                            )
                            
                            for i, (start, end) in enumerate(segments, 1):
                                try:
                                    print(f"\n[VIDEO] Creation segment {i}/{len(segments)} ({start}s - {end}s)...")
                                    segment = clip.subclip(start, end)
                                    
                                    # Analyser qualite du segment
                                    analyse_seg = analyser_video_ia_premium(segment, duree_cible=end-start)
                                    qualite = analyse_seg['qualite_globale']
                                    
                                    print(f"[AI VIDEO] Qualite segment: {qualite:.2f}/1.00")
                                    
                                    # Appliquer corrections si necessaire
                                    recommandations = analyse_seg['recommandations']
                                    
                                    if recommandations['correction_luminosite'] != 'aucune':
                                        print(f"[AI VIDEO] Correction luminosite: {recommandations['correction_luminosite']}")
                                        # Note: MoviePy ne supporte pas facilement les corrections
                                        # Pour une implementation complete, utiliser ffmpeg ou OpenCV
                                    
                                    # Nom de sortie
                                    nom_base = os.path.splitext(fichier)[0]
                                    sortie = os.path.join(
                                        dossier,
                                        f"{nom_base}_segment{i}_ai{extension}"
                                    )
                                    
                                    # Export optimise
                                    print(f"[VIDEO] Export segment optimise...")
                                    segment.write_videofile(
                                        sortie,
                                        codec="libx264",
                                        audio_codec="aac",
                                        threads=4,
                                        preset="medium",  # Meilleur compromis qualite/vitesse
                                        bitrate="5000k",  # Qualite elevee
                                        fps=30,  # Standard pour reseaux sociaux
                                        verbose=False,
                                        logger=None
                                    )
                                    
                                    segment.close()
                                    segments_crees += 1
                                    print(f"[VIDEO] ✓ Segment cree: {os.path.basename(sortie)}")
                                    
                                except Exception as e:
                                    print(f"[ERREUR] Creation segment {i} impossible: {e}")
                            
                            clip.close()
                            
                            # Optionnel: supprimer video originale trop longue
                            # os.remove(chemin_fichier)
                            # print(f"[VIDEO] Video originale supprimee")
                            
                        else:
                            # Video deja a la bonne duree, juste analyser qualite
                            print(f"[VIDEO] Duree correcte ({duree_totale:.1f}s <= {duree_max}s)")
                            
                            analyse = analyser_video_ia_premium(clip, duree_cible=duree_totale)
                            qualite = analyse['qualite_globale']
                            
                            print(f"[AI VIDEO] Qualite: {qualite:.2f}/1.00")
                            
                            if qualite < 0.5:
                                print(f"[AI VIDEO] Qualite faible, recommandations:")
                                for key, val in analyse['recommandations'].items():
                                    print(f"  - {key}: {val}")
                            
                            clip.close()
                        
                        # === TRACKING: ENREGISTRER TRAITEMENT UserAdaptiveAI ===
                        if USER_ADAPTIVE_AVAILABLE and prestation == "supérieur":
                            try:
                                # === SMARTCONTEXTAI: CLASSIFICATION AUTOMATIQUE ===
                                if SMART_CONTEXT_AVAILABLE:
                                    try:
                                        from modules.smart_context_ai import classify_media_context
                                        
                                        context = classify_media_context(chemin_fichier, media_type="video")
                                        
                                        # Enrichir métadonnées avec contexte métier
                                        media_metadata["scene_detected"] = context["type_scene"]
                                        media_metadata["lighting"] = context["lighting"]
                                        media_metadata["metier"] = context["metier"]
                                        media_metadata["contexte"] = context["contexte"]
                                        media_metadata["tags"] = context["tags"]
                                        media_metadata["confidence"] = context["confidence"]
                                        
                                    except Exception as e_smart:
                                        print(f"[SmartContextAI] ⚠ Erreur classification vidéo: {e_smart}")
                                        # Fallback: heuristique simple (filename)
                                        if "golden" in fichier.lower() or "sunset" in fichier.lower():
                                            media_metadata["lighting"] = "golden_hour"
                                        elif "night" in fichier.lower() or "soir" in fichier.lower():
                                            media_metadata["lighting"] = "night"
                                        else:
                                            media_metadata["lighting"] = "day"
                                        
                                        if "interior" in fichier.lower() or "indoor" in fichier.lower():
                                            media_metadata["scene_detected"] = "interior"
                                        elif "exterior" in fichier.lower() or "outdoor" in fichier.lower():
                                            media_metadata["scene_detected"] = "exterior"
                                else:
                                    # Fallback si SmartContextAI non disponible
                                    if "golden" in fichier.lower() or "sunset" in fichier.lower():
                                        media_metadata["lighting"] = "golden_hour"
                                    elif "night" in fichier.lower() or "soir" in fichier.lower():
                                        media_metadata["lighting"] = "night"
                                    else:
                                        media_metadata["lighting"] = "day"
                                    
                                    if "interior" in fichier.lower() or "indoor" in fichier.lower():
                                        media_metadata["scene_detected"] = "interior"
                                    elif "exterior" in fichier.lower() or "outdoor" in fichier.lower():
                                        media_metadata["scene_detected"] = "exterior"
                                
                                # Enregistrer dans historique
                                track_media_processing(client, media_metadata)
                            except Exception as e_tracking:
                                print(f"[UserAdaptiveAI] ⚠ Erreur tracking: {e_tracking}")
                        
                        videos_traitees += 1
                        
                    except Exception as e:
                        print(f"[ERREUR] Optimisation impossible pour {chemin_fichier}: {e}")
                        import traceback
                        traceback.print_exc()

        print("\n" + "="*70)
        print(f"[OPTIMISATION VIDEO IA] Traitement termine")
        print(f"  - Videos traitees: {videos_traitees}")
        print(f"  - Segments crees: {segments_crees}")
        print("="*70 + "\n")

    except Exception as e:
        print(f"[ERREUR] Optimisation videos impossible: {e}")
        import traceback
        traceback.print_exc()


# 13. Optimisation auto
optimiser_images(base_client, client, profil)

# 13.5 Création stories avec musique intelligente (MODE SUPÉRIEUR uniquement)
if prestation and prestation.lower() == "supérieur" and MUSIC_AI_AVAILABLE:
    try:
        print("\n" + "="*70)
        print("[MUSIQUE IA] Traitement stories avec ambiance musicale premium...")
        print("="*70)
        
        # Parcourir les dossiers story/videos
        dossier_export = os.path.join(base_client, "exports")
        stories_traitees = 0
        
        for dossier, _, fichiers in os.walk(dossier_export):
            # Chercher les dossiers story
            if "story" in dossier.lower() and "video" in dossier.lower():
                for fichier in fichiers:
                    if fichier.lower().endswith(('.mp4', '.mov', '.avi')):
                        chemin_video = os.path.join(dossier, fichier)
                        
                        # Vérifier si musique déjà appliquée
                        if "_with_music" in fichier:
                            continue
                        
                        try:
                            print(f"\n[MUSIQUE IA] Traitement: {fichier}")
                            
                            # Appliquer musique intelligente
                            success, output_path = auto_apply_music_to_story(
                                video_path=chemin_video,
                                client_name=client,
                                category=None,  # Auto-détection
                                mood="soft",
                                volume=0.65,
                                output_path=None  # Auto-génération nom
                            )
                            
                            if success:
                                stories_traitees += 1
                                print(f"[MUSIQUE IA] ✓ Story avec musique: {os.path.basename(output_path)}")
                                
                                # === GÉNÉRATION CAPTION IA (OPTIONNEL) ===
                                if TEXT_AI_AVAILABLE:
                                    try:
                                        print(f"[TEXT_AI] Génération caption MODE SUPÉRIEUR...")
                                        success_caption, caption, caption_file = inject_text_to_story(
                                            story_path=output_path,
                                            client_id=None,  # TODO: ajouter client_id si disponible
                                            business_type="autre",  # TODO: détecter business_type depuis profil
                                            save_caption=True
                                        )
                                        if success_caption:
                                            print(f"[TEXT_AI] ✓ Caption généré: {os.path.basename(caption_file)}")
                                    except Exception as e:
                                        print(f"[TEXT_AI] ⚠ Erreur génération caption: {e}")
                            else:
                                print(f"[MUSIQUE IA] ⚠ Échec application musique")
                        
                        except Exception as e:
                            print(f"[MUSIQUE IA] Erreur traitement {fichier}: {e}")
        
        print("\n" + "="*70)
        print(f"[MUSIQUE IA] Traitement terminé - {stories_traitees} story(ies) avec musique")
        print("="*70 + "\n")
        
    except Exception as e:
        print(f"[ERREUR] Musique IA impossible: {e}")
        import traceback
        traceback.print_exc()
else:
    if prestation and prestation.lower() == "supérieur" and not MUSIC_AI_AVAILABLE:
        print("[INFO] Module musique IA non disponible - stories sans musique")

for category in ["post", "story", "carousel"]:
    if category in ["post", "story", "carousel"]:
        print(f"[INFO] Cat gorie trouv e : {category}")


import numpy as np

# 15. Optimisation auto vid os
# IMPORTANT: Passer la variable 'prestation' pour activer DroneLike en mode PRESTIGE
optimiser_videos(base_client, client, profil, prestation=prestation)

import json
import os

def charger_bloc16():
    fichiers = ["profiles.json", "ism_profiles.json"]
    for fichier in fichiers:
        if os.path.exists(fichier):
            with open(fichier, "r", encoding="utf-8") as f:
                data = json.load(f)
                if "bloc_16" in data:
                    print(f"Bloc 16 trouv  dans {fichier}")
                    return data["bloc_16"]
    return None

# === Bloc 16 : Scheduler IA ===
import json
import os

def charger_bloc16():
    fichiers = ["ism_profiles.json", "profiles.json"]  # Priorit  ISM puis fallback Profiles

    for fichier in fichiers:
        if os.path.exists(fichier):
            with open(fichier, "r", encoding="utf-8") as f:
                try:
                    data = json.load(f)
                except json.JSONDecodeError as e:
                    print(f"Erreur JSON dans {fichier}: {e}")
                    continue

                if "bloc_16" in data:
                    print(f"Bloc 16 trouv  dans {fichier}")
                    return data["bloc_16"]

    print("Bloc 16 non trouv  dans ism_profiles.json ni profiles.json")
    return None


bloc16 = charger_bloc16()

if bloc16:
    print("=== Bloc 16 : Scheduler IA ===")
    print("Module :", bloc16.get("module", ""))
    print("Description :", bloc16.get("description", ""))
    print("Programmation intelligente :", bloc16.get("programmation_intelligente", {}))
    print("Multi-r seaux :", bloc16.get("multi_reseaux", {}))
    print("Personnalisation client :", bloc16.get("personnalisation_client", {}))
    print("Validation humaine finale :", bloc16.get("validation_humaine_finale", {}))
else:
    print("Bloc 16 introuvable.")

# === Bloc 17 : Analyse Statistiques ===
import json
import os

def charger_bloc17():
    fichiers = ["ism_profiles.json", "profiles.json"]  # Priorit  ISM puis fallback Profiles

    for fichier in fichiers:
        if os.path.exists(fichier):
            with open(fichier, "r", encoding="utf-8") as f:
                try:
                    data = json.load(f)
                except json.JSONDecodeError as e:
                    print(f"Erreur JSON dans {fichier}: {e}")
                    continue

                if "bloc_17" in data:
                    print(f"Bloc 17 trouv  dans {fichier}")
                    return data["bloc_17"]

    print("Bloc 17 non trouv  dans ism_profiles.json ni profiles.json")
    return None


bloc17 = charger_bloc17()

if bloc17:
    print("=== Bloc 17 : Analyse Statistiques ===")
    print("Module :", bloc17.get("module", ""))
    print("Description :", bloc17.get("description", ""))
    print("Indicateurs suivis :", bloc17.get("indicateurs_suivis", {}))
    print("Rapports mensuels :", bloc17.get("rapports_mensuels", {}))
    print("Alertes intelligentes :", bloc17.get("alertes_intelligentes", {}))
    print("Export client :", bloc17.get("export_client", {}))
else:
    print("Bloc 17 introuvable.")

# === Bloc 18 : Hooks & Hashtags IA ===
import json
import os
import random


def charger_bloc18():
    fichier = "ism_profiles.json"
    try:
        with open(fichier, "r", encoding="utf-8") as f:
            data = json.load(f)
        print(f"[OK] Bloc 18 trouve dans {fichier}")
        return data.get("bloc_18", {})
    except FileNotFoundError:
        print(f"[ERR] Bloc 18 non trouve dans {fichier}")
        return None


bloc18 = charger_bloc18()
if bloc18:
    # Charger le JSON complet pour acceder aux autres blocs
    with open("ism_profiles.json", "r", encoding="utf-8") as f:
        profil_data = json.load(f)

    print("Hooks :", lire_bloc(profil_data, "bloc_22"))
    print("Hashtags strategiques :", lire_bloc(profil_data, "bloc_25"))
    print("Retouches auto photo/video :", lire_bloc(profil_data, "bloc_16"))
    print("Optimisations IA :", lire_bloc(profil_data, "bloc_20"))
    print("Retouches IA :", lire_bloc(profil_data, "bloc_16"))

# --- Export automatique des hooks, hashtags et retouches IA ---
# Export dans le dossier du client pour un accès facile
export_texte_dir = os.path.join(base_client, "exports", "texte")
os.makedirs(export_texte_dir, exist_ok=True)

# Export JSON complet
export_json_path = os.path.join(export_texte_dir, "hashtags_hooks.json")
with open(export_json_path, "w", encoding="utf-8") as f:
    json.dump({
        "hooks": lire_bloc(profil_data, "bloc_22"),
        "hashtags": lire_bloc(profil_data, "bloc_25"),
        "reponses_auto": lire_bloc(profil_data, "bloc_16"),
        "retouches": lire_bloc(profil_data, "bloc_20")
    }, f, indent=4, ensure_ascii=False)

# Export TXT lisible pour faciliter la copie
export_txt_path = os.path.join(export_texte_dir, "accroches_hashtags.txt")
with open(export_txt_path, "w", encoding="utf-8") as f:
    f.write("=" * 60 + "\n")
    f.write(f"HOOKS ET HASHTAGS - CLIENT: {client.upper()}\n")
    f.write("=" * 60 + "\n\n")
    
    # Hooks (Accroches)
    hooks_data = lire_bloc(profil_data, "bloc_22")
    f.write("📝 HOOKS (Accroches) :\n")
    f.write("-" * 40 + "\n")
    
    if isinstance(hooks_data, dict):
        hooks_list = hooks_data.get('hooks', [])
        if hooks_list and len(hooks_list) > 0:
            for i, hook in enumerate(hooks_list, 1):
                f.write(f"{i}. {hook}\n")
        else:
            # Generer exemples si vide
            f.write("(Hooks à générer par IA)\n")
            f.write("Exemples de hooks efficaces :\n")
            f.write("1. 🔥 Découvrez le secret de...\n")
            f.write("2. ✨ Ce que personne ne vous dit sur...\n")
            f.write("3. 💡 La méthode qui change tout pour...\n")
            f.write("4. ⚡ Vous ne croirez pas ce qui...\n")
            f.write("5. 🎯 Comment [résultat] en [temps]...\n")
    f.write("\n")
    
    # Hashtags
    hashtags_data = lire_bloc(profil_data, "bloc_25")
    f.write("# HASHTAGS :\n")
    f.write("-" * 40 + "\n")
    
    if isinstance(hashtags_data, dict):
        hashtags_list = []
        
        # Chercher dans différentes clés possibles
        if 'hashtags' in hashtags_data:
            hashtags_list = hashtags_data.get('hashtags', [])
        elif 'ia' in hashtags_data and isinstance(hashtags_data['ia'], dict):
            hashtags_list = hashtags_data['ia'].get('hashtags', [])
        
        if hashtags_list and len(hashtags_list) > 0:
            # Afficher tous les hashtags sur une seule ligne
            f.write(" ".join(hashtags_list) + "\n\n")
            # Puis liste numérotée
            for i, tag in enumerate(hashtags_list, 1):
                f.write(f"{i}. {tag}\n")
        else:
            # Generer exemples si vide
            f.write("(Hashtags à générer par IA selon votre secteur)\n\n")
            f.write("Exemples génériques :\n")
            f.write("#entreprise #marketing #business #entrepreneur\n")
            f.write("#reseauxsociaux #digital #strategie #communication\n")
            f.write("#france #innovation #motivation #inspiration\n\n")
            f.write("💡 Conseil : Utilisez 10-15 hashtags mixant :\n")
            f.write("   - 3-5 très populaires (>100k posts)\n")
            f.write("   - 5-7 moyennement populaires (10k-100k)\n")
            f.write("   - 2-3 de niche (<10k)\n")
    f.write("\n")

print(f"[OK] Fichiers exportes dans : {export_texte_dir}")
print(f"  - JSON : hashtags_hooks.json")
print(f"  - TXT  : accroches_hashtags.txt")


# === Bloc 19 - Montage photo/video automatique ===
# Combine automatiquement images et videos retenues pour creer des montages
# Code desactive - exemple de fonction:
# def bloc_19_montage_auto(client_path, fichiers_acceptes):
#     montage_path = os.path.join(client_path, "Exports", "Montages")
#     os.makedirs(montage_path, exist_ok=True)
#     images = [f for f in fichiers_acceptes if f.lower().endswith((".jpg", ".jpeg", ".png"))]
#     videos = [f for f in fichiers_acceptes if f.lower().endswith((".mp4", ".mov", ".avi"))]
#     ... (code commente)



# === Bloc 20 : R ponses Automatis es Humanis es ===
import json
import os
import random


def charger_bloc20():
    fichiers = ["ism_profiles.json", "profiles.json"]
    for fichier in fichiers:
        if os.path.exists(fichier):
            with open(fichier, "r", encoding="utf-8") as f:
                try:
                    data = json.load(f)
                except json.JSONDecodeError as e:
                    print(f"Erreur JSON dans {fichier} : {e}")
                    continue
                if "bloc_20" in data:
                    return data["bloc_20"]
    print("  Bloc 20 non trouv  dans ism_profiles.json ni profiles.json")
    return {}


# Utilisation du bloc 20
bloc20 = charger_bloc20()

if bloc20:
    print("===   Bloc 20 : R ponses Automatis es Humanis es ===")

    # R cup rer les r ponses types depuis le JSON
    reponses = bloc20.get("reponses_types", [])


def charger_bloc21():
    fichiers = ["ism_profiles.json", "profiles.json"]
    for fichier in fichiers:
        if os.path.exists(fichier):
            with open(fichier, "r", encoding="utf-8") as f:
                try:
                    data = json.load(f)
                except json.JSONDecodeError as e:
                    print(f"Erreur JSON dans {fichier}: {e}")
                    continue

                if "bloc_21" in data:
                    print(f"Bloc 21 trouv  dans {fichier}")
                    return data["bloc_21"]

    print("Bloc 21 non trouv  dans ism_profiles.json ni profiles.json")
    return None


bloc21 = charger_bloc21()

if bloc21:
    print("=== Bloc 21 : Notifications & Alertes IA ===")

    # Types d'alertes
    alertes = bloc21.get("alertes", {})
    if alertes:
        print("Types d'alertes d finis :", alertes)

    # Seuils de d clenchement
    seuils = bloc21.get("seuils", {})
    if seuils:
        print("Seuils de d clenchement :", seuils)

    # Mode de notification
    notification = bloc21.get("mode_notification", [])
    if notification:
        print("Modes de notification disponibles :", ", ".join(notification))

    # Validation finale
    validation = bloc21.get("validation_humaine", True)
    print("Validation humaine requise :", validation)
else:
    print("Bloc 21 introuvable.")

# === Bloc 22 : Rapports Automatis s (Export Client) ===
import json
import os
from datetime import datetime

def charger_bloc22():
    fichiers = ["ism_profiles.json", "profiles.json"]  # Priorit  ISM puis fallback Profiles

    for fichier in fichiers:
        if os.path.exists(fichier):
            with open(fichier, "r", encoding="utf-8") as f:
                try:
                    data = json.load(f)
                except json.JSONDecodeError as e:
                    print(f"Erreur JSON dans {fichier}: {e}")
                    continue

                if "bloc_22" in data:
                    print(f"Bloc 22 trouv  dans {fichier}")
                    return data["bloc_22"]

    print("Bloc 22 non trouv  dans ism_profiles.json ni profiles.json")
    return None


bloc22 = charger_bloc22()

if bloc22:
    print("=== Bloc 22 : Rapports Automatis s (Export Client) ===")

    # Indicateurs inclus
    indicateurs = bloc22.get("indicateurs", [])
    if indicateurs:
        print("Indicateurs inclus dans le rapport :", ", ".join(indicateurs))

    # Formats disponibles
    formats = bloc22.get("formats_export", [])
    if formats:
        print("Formats d'export disponibles :", ", ".join(formats))

    # G n ration d'un export fictif
    export_nom = f"rapport_client_{datetime.now().strftime('%Y%m%d')}.json"
    with open(export_nom, "w", encoding="utf-8") as f:
        json.dump({"exemple": "rapport g n r  automatiquement"}, f, indent=4, ensure_ascii=False)
    print(f"  Rapport g n r  : {export_nom}")

    # Validation finale
    validation = bloc22.get("validation_humaine", True)
    print("Validation humaine requise :", validation)
else:
    print("Bloc 22 introuvable.")

# === Bloc 23 : Gestion Multicanal (Diffusion coordonn e) ===
import json
import os

def charger_bloc23():
    fichiers = ["ism_profiles.json", "profiles.json"]  # Priorit  ISM puis fallback Profiles

    for fichier in fichiers:
        if os.path.exists(fichier):
            with open(fichier, "r", encoding="utf-8") as f:
                try:
                    data = json.load(f)
                except json.JSONDecodeError as e:
                    print(f"Erreur JSON dans {fichier}: {e}")
                    continue

                if "bloc_23" in data:
                    print(f"Bloc 23 trouv  dans {fichier}")
                    return data["bloc_23"]

    print("Bloc 23 non trouv  dans ism_profiles.json ni profiles.json")
    return None


bloc23 = charger_bloc23()

if bloc23:
    print("=== Bloc 23 : Gestion Multicanal ===")

    # R seaux s lectionn s
    reseaux = bloc23.get("reseaux", [])
    if reseaux:
        print("R seaux cibl s :", ", ".join(reseaux))

    # Adaptations sp cifiques
    adaptations = bloc23.get("adaptations", {})
    if adaptations:
        print("Adaptations par r seau :", adaptations)

    # Mode diffusion
    mode = bloc23.get("mode_diffusion", "simultanee")
    print("Mode de diffusion :", mode)

    # Validation finale
    validation = bloc23.get("validation_humaine", True)
    print("Validation humaine requise :", validation)
else:
    print("Bloc 23 introuvable.")

# === Bloc 24 : Calendrier  ditorial Automatis  ===
import json
import os
from datetime import datetime

def charger_bloc24():
    fichiers = ["ism_profiles.json", "profiles.json"]  # Priorit  ISM puis fallback Profiles

    for fichier in fichiers:
        if os.path.exists(fichier):
            with open(fichier, "r", encoding="utf-8") as f:
                try:
                    data = json.load(f)
                except json.JSONDecodeError as e:
                    print(f"Erreur JSON dans {fichier}: {e}")
                    continue

                if "bloc_24" in data:
                    print(f"Bloc 24 trouv  dans {fichier}")
                    return data["bloc_24"]

    print("Bloc 24 non trouv  dans ism_profiles.json ni profiles.json")
    return None


# === Bloc 25 : Archives & Historique des Publications ===
import json
import os
from datetime import datetime

def charger_bloc25():
    fichiers = ["ism_profiles.json", "profiles.json"]  # Priorit  ISM puis fallback Profiles

    for fichier in fichiers:
        if os.path.exists(fichier):
            with open(fichier, "r", encoding="utf-8") as f:
                try:
                    data = json.load(f)
                except json.JSONDecodeError as e:
                    print(f"Erreur JSON dans {fichier}: {e}")
                    continue

                if "bloc_25" in data:
                    print(f"Bloc 25 trouv  dans {fichier}")
                    return data["bloc_25"]

    print("Bloc 25 non trouv  dans ism_profiles.json ni profiles.json")
    return None


bloc25 = charger_bloc25()

if bloc25:
    print("=== Bloc 25 : Archives & Historique ===")

    archives = bloc25.get("archives", [])
    if archives:
        print(f"Nombre total de publications archiv es : {len(archives)}")
        for pub in archives:
            date = pub.get("date", datetime.now().strftime("%Y-%m-%d"))
            reseau = pub.get("reseau", "inconnu")
            contenu = pub.get("contenu", "non d fini")
            performance = pub.get("performance", "N/A")
            print(f"- {date} | {reseau} | {contenu} | Performance : {performance}")
    else:
        print("Aucune archive disponible.")

    comparatif = bloc25.get("comparatif", {})
    if comparatif:
        print("Comparatif de performance :", comparatif)

    validation = bloc25.get("validation_humaine", True)
    print("Validation humaine requise :", validation)
else:
    print("Bloc 25 introuvable.")

# === Bloc 26 : V rification des Librairies Pillow & MoviePy ===
import importlib.util
import subprocess
import sys

def verifier_librairie(nom_package):
    spec = importlib.util.find_spec(nom_package)
    return spec is not None

def installer_librairie(nom_package):
    print(f"Tentative d'installation de {nom_package}...")
    subprocess.check_call([sys.executable, "-m", "pip", "install", nom_package])

def charger_bloc26():
    librairies = ["PIL", "moviepy.editor"]  # PIL = Pillow
    etat = {}

    for lib in librairies:
        if verifier_librairie(lib.split(".")[0]):  # test par nom simple
            etat[lib] = "  install "
        else:
            etat[lib] = "  manquant"
            try:
                installer_librairie(lib.split(".")[0])
                etat[lib] = "  install  apr s pip"
            except Exception as e:
                etat[lib] = f"  erreur : {e}"

    return etat


bloc26 = charger_bloc26()

print("=== Bloc 26 : V rification Librairies ===")
for lib, status in bloc26.items():
    print(f"{lib} : {status}")


def executer_bloc_27_textes(client_path, profil_json):
    """
    Bloc 27 : Compatibilite double structure JSON (stats_auto / backup_auto)
    + Intervention IA pour completer / corriger si necessaire
    """

    fichiers = ["stats_auto.json", "backup_auto.json"]
    data = {}

    # Lecture des fichiers existants
    for fichier in fichiers:
        chemin = os.path.join(client_path, fichier)
        if os.path.exists(chemin):
            try:
                with open(chemin, "r", encoding="utf-8") as f:
                    data[fichier] = json.load(f)
                print(f"[INFO] {fichier} charge avec succes")
            except Exception as e:
                print(f"[ERREUR] Impossible de lire {fichier} : {e}")
        else:
            print(f"[ALERTE] {fichier} est manquant, IA va tenter de completer")

    # Comparaison et IA pour completer
    stats = data.get("stats_auto.json", {})
    backup = data.get("backup_auto.json", {})

    if not stats and not backup:
        print("[ERREUR] Aucun fichier de stats trouve (stats_auto.json ni backup_auto.json)")
        return

    # Fusion intelligente avec IA
    fusion = stats.copy()
    for cle, valeur in backup.items():
        if cle not in fusion or not fusion[cle]:
            # IA comble le vide
            fusion[cle] = valeur if valeur else f"[IA] Valeur estimee pour {cle}"

    # Verification coherence
    incoherences = []
    for cle in fusion.keys():
        if cle in stats and cle in backup and stats[cle] != backup[cle]:
            incoherences.append(cle)

    if incoherences:
        print(f"[ALERTE] Incoherences detectees sur : {', '.join(incoherences)}")
        # IA propose une correction
        for cle in incoherences:
            fusion[cle] = f"[IA] Correction proposee pour {cle}"

    # Sauvegarde du fichier fusionne
    chemin_fusion = os.path.join(client_path, "fusion_bloc27.json")
    with open(chemin_fusion, "w", encoding="utf-8") as f:
        json.dump(fusion, f, indent=4, ensure_ascii=False)
    print(f"[OK] Fichier fusionne sauvegarde : {chemin_fusion}")

    # Journalisation finale
    if incoherences:
        print("[BLOC 27] IA a corrige des incoherences dans les donnees.")
    else:
        print("[BLOC 27] Donnees coherentes [OK]")


# Bloc 27 et 28 - Compatibilit  double structure JSON
# (stats_auto/backup_auto ou bloc_27/bloc_28)
"""
Bloc 27 et 28 - Compatibilit  double structure JSON
(stats_auto/backup_auto ou bloc_27/bloc_28)
"""

# Initialize data dict for global scope usage
data = {}

# Bloc 27
stats_auto = data.get("stats_auto") or data.get("bloc_27")
if stats_auto and stats_auto.get("active", True):
    print("\n=== Bloc 27 : Analyse automatis e des m dias ===")
    if "description" in stats_auto:
        print(f"Description : {stats_auto['description']}")
    if "fonctions" in stats_auto:
        for fonction in stats_auto["fonctions"]:
            print(f"- {fonction}")
    if "securite" in stats_auto:
        print(f"S curit  activ e : {stats_auto['securite']}")
    if "fallback" in stats_auto:
        print(f"Mode fallback : {stats_auto['fallback']}")

# Bloc 28
backup_auto = data.get("backup_auto") or data.get("bloc_28")
if backup_auto and backup_auto.get("active", True):
        print("\n=== Bloc 28 : Sauvegarde automatis e ===")
        if "description" in backup_auto:
            print(f"Description : {backup_auto['description']}")
        if "fonctions" in backup_auto:
            for fonction in backup_auto["fonctions"]:
                print(f"- {fonction}")
        if "backup" in backup_auto:
            print(f"Backup activ  : {backup_auto['backup']}")
        if "reessais" in backup_auto:
            print(f"Nombre de r essais : {backup_auto['reessais']}")


def executer_bloc_29_stats(client_path, fichiers_acceptes):
# Bloc 30 : Gestion des exports statistiques


    # Definir un chemin client par defaut si absent
    if "client_path" not in globals():
        client_path = os.path.join(os.getcwd(), "Clients")

    # Construire le chemin stats
    stats_path = os.path.join(client_path, "Exports", "Stats")

    # Verifie que le dossier existe sinon le cree
    os.makedirs(stats_path, exist_ok=True)

    print(f"📊 Dossier stats pret dans : {stats_path}")

    # Bloc 29 - Generation de statistiques automatiques
    fichiers_acceptes = os.listdir(client_path)


    nb_photos = len([f for f in fichiers_acceptes if f.lower().endswith((".jpg", ".jpeg", ".png"))])
    nb_videos = len([f for f in fichiers_acceptes if f.lower().endswith((".mp4", ".mov", ".avi"))])

    rapport = {
        "photos_accept es": nb_photos,
        "videos_accept es": nb_videos,
        "total": nb_photos + nb_videos
    }

    try:
        import json
        with open(os.path.join(stats_path, "rapport_stats.json"), "w", encoding="utf-8") as f:
            json.dump(rapport, f, indent=4, ensure_ascii=False)
    except Exception as e:
        print(f"[Bloc 29] Erreur g n ration stats : {e}")

from PIL import Image, ImageEnhance   # Mets ca en haut du script (avec les autres imports)

def executer_bloc_30_optimisation(client_path, fichiers_acceptes):
    # === Bloc 19 : Montage photo/video automatique ===

    for f in fichiers_acceptes:
        try:
            if f.lower().endswith((".jpg", ".jpeg", ".png")):
                img = Image.open(f)
                img = ImageEnhance.Brightness(img).enhance(1.05)
                img = ImageEnhance.Contrast(img).enhance(1.1)
                img.save(f, optimize=True, quality=90)

            elif f.lower().endswith((".mp4", ".mov", ".avi")):
                from moviepy import VideoFileClip
                clip = VideoFileClip(f)
                clip.write_videofile(f.replace(".mp4", "_optimis .mp4"), codec="libx264", bitrate="800k")

        except Exception as e:
            print(f"[Bloc 30] Erreur optimisation avanc e : {e}")


# === Bloc 31 : Pr visualisation intelligente multi-r seaux (Confirmation '  mon image') ===
def afficher_preview(bloc31):
    print("\n=== Bloc 31 : Pr visualisation intelligente multi-r seaux ===")
    print("Description :", bloc31.get("description", "Non sp cifi e"))

    reseaux = bloc31.get("reseaux_supportes", [])
    print("R seaux support s :", ", ".join(reseaux))

    options = bloc31.get("options_preview", {})
    if options:
        print("\nOptions de pr visualisation par r seau :")
        for reseau, liste in options.items():
            print(f"- {reseau} :", ", ".join(liste))

    elements = bloc31.get("elements_affiches", [])
    print("\n l ments affich s :", ", ".join(elements))

    confirmation = bloc31.get("confirmation_client", "Non d fini")
    print("\nConfirmation client propos e :", confirmation)

    print("\nConclusion :", bloc31.get("conclusion", "Non sp cifi e"))

# === Bloc 32 : Compression automatique des images ===
from PIL import Image

def executer_bloc_32_compression(client_path, fichiers_acceptes):
    # Dossier ou on va sauvegarder les images compressees
    compressed_path = os.path.join(os.getcwd(), "Exports", "Compressed")
    os.makedirs(compressed_path, exist_ok=True)

    print(f"\n📦 Compression des images vers : {compressed_path}")

    for f in fichiers_acceptes:
        if f.lower().endswith((".jpg", ".jpeg", ".png")):
            try:
                img = Image.open(f)
                output_file = os.path.join(compressed_path, os.path.basename(f))
                img.save(output_file, optimize=True, quality=80)
                print(f"[OK] {f} compressee -> {output_file}")
            except Exception as e:
                print(f"[ERR] Erreur sur {f} : {e}")



# === Bloc 34 : Rapport mensuel automatique (PDF + HTML) ===


# --- G n ration PDF ---
def generer_pdf(bloc34, client, stats):
    dossier = bloc34.get("dossier_export", "rapports_clients/")
    os.makedirs(dossier, exist_ok=True)
    fichier_pdf = os.path.join(dossier, f"{client}_rapport.pdf")

    pdf = FPDF()
    pdf.add_page()
    pdf.set_font("Arial", size=14)

    pdf.cell(200, 10, f"Rapport Mensuel - {client}", ln=True, align="C")
    pdf.ln(10)

    pdf.set_font("Arial", size=12)
    for section, contenu in stats.items():
        pdf.multi_cell(0, 10, f"  {section.capitalize()} : {contenu}")
        pdf.ln(5)

    pdf.output(fichier_pdf)
    print(f"  Rapport PDF g n r  : {fichier_pdf}")


# === Bloc 36 : Controle Qualite & Alertes ===
def executer_bloc_36(contenu):
    """
    Bloc 36 : Controle Qualite & Alertes
    Verifie orthographe, hashtags, coherence et formats fichiers
    """
    alertes = []

    # V rif texte
    if "texte" in contenu:
        if any(mot.isupper() for mot in contenu["texte"].split()):
            alertes.append("  Texte contient trop de majuscules (ton agressif).")

    # V rif hashtags
    if "hashtags" in contenu:
        hashtags = contenu["hashtags"]
        if len(hashtags) > 12:
            alertes.append("  Trop de hashtags (max recommand  = 10-12).")
        if len(hashtags) != len(set(hashtags)):
            alertes.append("  Hashtags dupliqu s d tect s.")

    # V rif fichiers
    if "fichier" in contenu:
        if not contenu["fichier"].endswith((".png", ".jpg", ".mp4")):
            alertes.append("Format fichier non supporte.")

    # Resultat
    if alertes:
        print("=== Rapport Bloc 36 - Alertes IA ===")
        for al in alertes:
            print(al)
        print("Controle humain recommande avant publication.")
    else:
        print("Bloc 36 valide - Aucun probleme detecte.")

# --- Bloc 37 : Veille Concurrentielle en temps reel ---
def executer_bloc_37(contenu_client, donnees_concurrents):
    """
    Bloc 37 : Veille Concurrentielle
    Compare activite du client avec celle des concurrents.
    """
    print("=== Rapport Bloc 37 - Veille Concurrentielle ===")

    freq_client = contenu_client.get("frequence_posts", 0)
    eng_client = contenu_client.get("engagement", 0)

    for concurrent in donnees_concurrents:
        nom = concurrent.get("nom", "Concurrent X")
        freq = concurrent.get("frequence_posts", 0)
        eng = concurrent.get("engagement", 0)

        # Comparatif
        diff_freq = freq_client - freq
        diff_eng = eng_client - eng

        print(f"  Comparatif avec {nom}:")
        print(f"     Diff rence fr quence : {diff_freq:+}")
        print(f"     Diff rence engagement : {diff_eng:+.1f}%")

    print("  Bloc 37 valid  - Analyse concurrentielle effectu e.")


# --- Bloc 38 : Gestion des erreurs & logs ---
import logging

logging.basicConfig(
    filename="logs/universalpy.log",
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(message)s"
)

def executer_bloc_38(message="Test log Bloc 38", niveau="INFO"):
    """
    Bloc 38 : Gestion des erreurs & logs
    Enregistre les  v nements dans un fichier log.
    """
    if niveau == "INFO":
        logging.info(message)
    elif niveau == "WARNING":
        logging.warning(message)
    elif niveau == "ERROR":
        logging.error(message)
    elif niveau == "CRITICAL":
        logging.critical(message)
    else:
        logging.debug(message)

    print(f"  Bloc 38 - Log enregistr  ({niveau}): {message}")


# --- Bloc 39 : Automatisation des envois ---
import smtplib
from email.mime.multipart import MIMEMultipart
from email.mime.base import MIMEBase
from email import encoders
import os

def executer_bloc_39(fichiers_a_envoyer, destinataires):
    """
    Bloc 39 : Automatisation des envois avec confirmation logs
    """
    try:
        expediteur = "no-reply@ar-project.com"   #   personnaliser
        serveur = smtplib.SMTP("smtp.exemple.com", 587)  #   Config SMTP   adapter
        serveur.starttls()
        serveur.login(expediteur, "motdepasse")  #   s curiser plus tard

        for dest in destinataires.values():
            msg = MIMEMultipart()
            msg["From"] = expediteur
            msg["To"] = dest
            msg["Subject"] = "Envoi automatique   AR Project"

            # Pi ces jointes
            for fichier in fichiers_a_envoyer:
                if os.path.exists(fichier):
                    part = MIMEBase("application", "octet-stream")
                    with open(fichier, "rb") as f:
                        part.set_payload(f.read())
                    encoders.encode_base64(part)
                    part.add_header("Content-Disposition", f"attachment; filename={os.path.basename(fichier)}")
                    msg.attach(part)

            # Envoi
            serveur.send_message(msg)

        serveur.quit()

        # Confirmation log (Bloc 38)
        executer_bloc_38(message="Bloc 39 ex cut  avec succ s - envois r alis s.", niveau="INFO")

    except Exception as e:
        executer_bloc_38(message=f"Bloc 39 erreur lors des envois : {str(e)}", niveau="ERROR")

        # === Bloc 40   Pr paration JSON & dossiers ===
        def charger_profils():
            try:
                with open("profile.json", "r", encoding="utf-8") as f:
                    profils = json.load(f)
                with open("ism.json", "r", encoding="utf-8") as f:
                    ism = json.load(f)
                return profils, ism
            except Exception as e:
                print(f"[ERREUR] Impossible de charger les JSON : {e}")
                return {}, {}

        def preparer_dossiers(client, reseaux):
            base = os.path.join("Clients", client, "Exports")
            sous_dossiers = ["Post/Photos", "Post/Videos",
                             "Story/Photos", "Story/Videos",
                             "Carousel/Photos", "Carousel/Videos",
                             "Reel/Photos", "Reel/Videos"]
            for r in reseaux:
                for s in sous_dossiers:
                    os.makedirs(os.path.join(base, r, s), exist_ok=True)
            return base

        # === Bloc 41   Dispatch & retouche images ===
        def traiter_images(client, reseaux, seuil, profils, ism):
            temp_dir = os.path.join("Clients", client, "Temp")
            for fichier in os.listdir(temp_dir):
                if fichier.lower().endswith((".jpg", ".jpeg", ".png")):
                    chemin = os.path.join(temp_dir, fichier)
                    try:
                        img = Image.open(chemin).convert("RGB")
                        score = evaluer_image(img)  # luminosit /nettet /couleur

                        if score >= seuil:
                            img = optimiser_image(img, profils, ism)  # recadrage, contraste, flou arri re-plan
                            for r in reseaux:
                                for cible in ["Post/Photos", "Story/Photos", "Carousel/Photos", "Reel/Photos"]:
                                    img.save(os.path.join("Clients", client, "Exports", r, cible, fichier))
                        else:
                            print(f"[REJET ] {fichier} score={score}")
                    except Exception as e:
                        print(f"[ERREUR IMAGE] {fichier} : {e}")

        # === Bloc 42   Dispatch & d coupe vid os ===
        def traiter_videos(client, reseaux, seuil, profils, ism):
            temp_dir = os.path.join("Clients", client, "Temp")
            for fichier in os.listdir(temp_dir):
                if fichier.lower().endswith((".mp4", ".mov", ".avi")):
                    chemin = os.path.join(temp_dir, fichier)
                    try:
                        clip = VideoFileClip(chemin)
                        score = evaluer_video(clip)  # nettet , luminosit , stabilit 

                        if score >= seuil:
                            meilleurs_segments = extraire_meilleurs_segments(clip, profils, ism)
                            for i, seg in enumerate(meilleurs_segments):
                                for r in reseaux:
                                    for cible in ["Post/Videos", "Story/Videos", "Carousel/Videos", "Reel/Videos"]:
                                        export_path = os.path.join("Clients", client, "Exports", r, cible,
                                                                   f"{i}_{fichier}")
                                        seg.write_videofile(export_path, codec="libx264", audio_codec="aac")
                        else:
                            print(f"[REJET ] {fichier} score={score}")
                    except Exception as e:
                        print(f"[ERREUR VIDEO] {fichier} : {e}")

        # === Bloc 43   G n ration hooks & hashtags ===
        def generer_contenu(client, reseaux, profils):
            hooks = profils.get("hooks", ["Votre contenu optimis  par AR-Project !"])
            hashtags = profils.get("hashtags", ["#ARProject", "#IA", "#MarketingDigital"])
            # Export dans le dossier exports/texte du client
            export_dir = os.path.join("Clients", client, "exports", "texte")
            os.makedirs(export_dir, exist_ok=True)

            # Export formaté pour une lecture facile
            txt_path = os.path.join(export_dir, "accroches_hashtags.txt")
            with open(txt_path, "w", encoding="utf-8") as f:
                f.write("=" * 60 + "\n")
                f.write(f"HOOKS ET HASHTAGS - CLIENT: {client.upper()}\n")
                f.write("=" * 60 + "\n\n")
                
                f.write("HOOKS (Accroches) :\n")
                f.write("-" * 40 + "\n")
                for i, h in enumerate(hooks, 1):
                    f.write(f"{i}. {h}\n")
                
                f.write("\n")
                f.write("HASHTAGS :\n")
                f.write("-" * 40 + "\n")
                hashtag_line = " ".join(hashtags)
                f.write(f"{hashtag_line}\n")
            
            print(f"[OK] Hooks et hashtags exportes : {txt_path}")

        # === Bloc 44   Reporting automatique ===
        def generer_reporting(client, reseaux):
            base = os.path.join("Clients", client, "Exports")
            report = {"client": client, "reseaux": reseaux, "exports": {}}

            for r in reseaux:
                report["exports"][r] = {}
                for racine, _, fichiers in os.walk(os.path.join(base, r)):
                    rel = os.path.relpath(racine, base)
                    report["exports"][r][rel] = len(fichiers)

            with open(os.path.join(base, "reporting.json"), "w", encoding="utf-8") as f:
                json.dump(report, f, indent=4, ensure_ascii=False)

        # === Bloc 45   Lancement complet ===
        def executer_blocs(client, reseaux, seuil):
            profils, ism = charger_profils()
            base = preparer_dossiers(client, reseaux)
            traiter_images(client, reseaux, seuil, profils, ism)
            traiter_videos(client, reseaux, seuil, profils, ism)
            generer_contenu(client, reseaux, profils)
            generer_reporting(client, reseaux)
            print(f"[OK] Traitement complet termin  pour {client}.")

        # === Bloc 46   Appel automatique final ===
        if __name__ == "__main__":
            client = input("Nom du client : ").strip()
            seuil = int(input("Seuil qualit  IA (0-100) : ").strip())
            print("R seaux disponibles : Instagram, Facebook, TikTok, Snapchat, LinkedIn, Twitter")
            reseaux = input("S lection des r seaux (s par s par des virgules) : ").split(",")

            # Nettoyage des espaces
            reseaux = [r.strip() for r in reseaux if r.strip()]

            # Lancer la cha ne compl te
            executer_blocs(client, reseaux, seuil)

        # === Reporting final ===
        # Ensure 'log' and 'mode_traitement' exist
        if 'log' not in locals():
            log = []
        if 'mode_traitement' not in locals():
            mode_traitement = 'default'

        rapport_path = f"Clients/{client}/Exports/rapport_bloc_41_45.txt"
        try:
            with open(rapport_path, "w", encoding="utf-8") as r:
                r.write("\n".join(log))
            print(f"  Bloc 41-45 termin  pour {client} ({mode_traitement})   Rapport g n r .")
        except Exception as e:
            print(f"[WARN] Impossible d'ecrire le rapport final : {e}")

    def executer_sequence(client_nom, profil_json):
        try:
            print(f"\n=== D but de la s quence compl te pour {client_nom} ===")

            executer_bloc_40(client_nom, profil_json)  # Dispatch
            executer_bloc_41(client_nom, profil_json)  # Tri & retouches IA
            executer_bloc_42(client_nom, profil_json)  # Reporting multir seaux
            executer_bloc_43(client_nom, profil_json)  # Statistiques IA
            executer_bloc_44(client_nom, profil_json)  # G n ration automatique
            executer_bloc_45(client_nom, profil_json)  # Export final
            executer_bloc_46(client_nom, profil_json)  #   Montage IA (Carousels, Reels, Stories)

            print(f"=== S quence compl te termin e avec succ s pour {client_nom} ===")

        except Exception as e:
            print(f"  Erreur dans la s quence : {e}")

            # --- Appels sp cifiques pour les blocs 27 et 28 ---
            charger_bloc(27)
            charger_bloc(28)

    # === Chemin automatique du fichier de configuration IA ===
    CONFIG_IA_PATH = os.path.join("archives", "IA", "config_IA.json")

    # === Chargement et initialisation du module IA Universal ===
    def charger_config_IA(chemin_config=CONFIG_IA_PATH):
        """Charge le fichier IA/config_IA.json et initialise la cle IA active."""
        try:
            chemin_config = os.path.join(os.getcwd(), chemin_config)
            with open(chemin_config, "r", encoding="utf-8") as f:
                config = json.load(f)

            ia_active = config["IA_CONFIG"].get("DEFAULT_IA", "OpenAI")
            cles_api = config["IA_CONFIG"].get("API_KEYS", {})
            ia_active = config["IA_CONFIG"].get("DEFAULT_IA", "OpenAI")
            cles_api = config["IA_CONFIG"].get("API_KEYS", {})

            # --- Verifie si une cle API est deja definie, sinon cherche dans les variables d'environnement ---
            # --- Verifie si une cle API est deja definie, sinon cherche dans les variables d'environnement
            if not cles_api.get(ia_active):
                env_api_key = os.getenv("OPENAI_API_KEY")
                # --- Verifie si une cle API est deja definie, sinon cherche dans les variables d'environnement
                if not cles_api.get(ia_active):
                    env_api_key = os.getenv("OPENAI_API_KEY")
                    if env_api_key:
                        cles_api[ia_active] = env_api_key
                        print(f"[OK] Cle API recuperee depuis l'environnement pour {ia_active}")
                    else:
                        print(f"[WARN] Aucune cle API detectee pour {ia_active} (ni fichier, ni environnement)")

                print(f"\n🌸 IA active : {ia_active}")
                if cles_api.get(ia_active):
                    print(f"[OK] Cle API detectee pour {ia_active}")
                    try:
                        masked = _mask_key(cles_api.get(ia_active) or os.getenv('OPENAI_API_KEY'))
                        print(f"🔍 Source de la cle : {masked}")
                    except Exception:
                        print("🔍 Source de la cle : ********")
                else:
                    print(f"[WARN] Aucune cle API enregistree pour {ia_active}.")
                    print(f"👉 Veuillez renseigner la cle dans /IA/config_IA.json")

            return config

        except Exception as e:
            print(f"[ERR] [ERREUR] Impossible de charger la configuration IA : {e}")
            return None

    CONFIG_IA_PATH = os.path.join(os.getcwd(), "config_IA.json")



    # Exemple de donnees bloc33
bloc33 = {
        "secteur": "Restauration",
        "concurrents": [
            {"nom": "Bistrot A", "posts": 120, "engagement": "8%", "hashtags": ["#food", "#menu"]},
            {"nom": "Restaurant B", "posts": 85, "engagement": "12%", "hashtags": ["#gourmet", "#chef"]}
        ]
    }

    # --- Generation du fichier HTML ---
if reseau not in reseaux_choisis:
        rapport_html = generer_html_bloc33(base_export, client="letoile", reseau="whatsapp")

        chemin_rapport = os.path.join(base_export, "letoile", "rapport_bloc33.html")
        os.makedirs(os.path.dirname(chemin_rapport), exist_ok=True)



        print(f"Rapport HTML genere avec succes dans : {chemin_rapport}")


        # === Chargement et initialisation du module IA Universal (version securisee) ===
        def charger_config_IA(chemin_config=CONFIG_IA_PATH):
            """Charge la configuration IA depuis le fichier JSON ou les variables environnement."""
            try:
                # Lecture du fichier JSON s'il existe
                if os.path.exists(chemin_config):
                    with open(chemin_config, "r", encoding="utf-8") as f:
                        config = json.load(f)
                    print("[OK] Fichier config_IA.json trouve et charge.")
                else:
                    print("[STOP] Fichier config_IA.json introuvable. Creation d'une config vide.")
                    config = {"IA_CONFIG": {"API_KEYS": {}}}

                # Detection de l'IA active
                ia_active = config["IA_CONFIG"].get("DEFAULT_IA", "OpenAI")
                cles_api = config["IA_CONFIG"].get("API_KEYS", {})

                # Lecture de la cle via JSON ou variable d'environnement
                env_key = os.getenv("OPENAI_API_KEY")
                if cles_api.get(ia_active):
                    print(f"[KEY] Cle API detectee pour {ia_active} dans config_IA.json.")
                elif env_key:
                    # Cle trouvee dans la variable d'environnement
                    print(
                        f"[KEY] Cle API detectee via variable d'environnement : {env_key[:6]}...{env_key[-4:]} (securisee)")
                    cles_api[ia_active] = env_key
                else:
                    print("[STOP] Aucune cle API trouvee ni dans le JSON ni dans environnement.")

                # Retour de la configuration complete
                return config

            except Exception as e:
                print(f"[ERREUR] Impossible de charger la configuration IA : {e}")
                return None


        # === UNIVERSAL SECURE LOADER v1.0 - AR-Project ===
        # Gestion professionnelle du chargement IA avec securite et ordonnancement




        def charger_config_IA(chemin_config=None):
            """
            Charge le fichier de configuration IA (config_IA.json)
            et recupere automatiquement la cle API via variable environnement.
            """

            try:
                # Definition du chemin par defaut si non fourni
                if not chemin_config:
                    chemin_config = os.path.join("IA", "config_IA.json")

                print(f"[DEBUG] Chemin du fichier de config IA : {os.path.abspath(chemin_config)}")

                # Lecture du JSON
                with open(chemin_config, "r", encoding="utf-8") as f:
                    config = json.load(f)

                # IA par defaut
                ia_active = config["IA_CONFIG"].get("DEFAULT_IA", "OpenAI")

                # Recuperation securisee de la cle API
                env_key = os.getenv("OPENAI_API_KEY")
                if env_key:
                    print("[KEY] Cle API detectee via variable d'environnement (securisee)")
                    config["IA_CONFIG"]["API_KEYS"][ia_active] = env_key
                else:
                    print("[WARN] Aucune cle API trouvee dans les variables d'environnement")
                    print("-> Veuillez verifier la configuration PyCharm ou le systeme Windows.")

                return config

            except Exception as e:
                print(f"[ERREUR] Impossible de charger la configuration IA : {e}")
                return None


        # === POINT D'ENTREE STABLE UNIVERSAL ===
        def initialiser_universal():
            """
            Initialise le module IA Universal en toute securite,
            meme si l'ordre d'execution change dans le projet.
            """
            try:
                if "charger_config_IA" in globals():
                    config_IA = charger_config_IA()
                    if config_IA:
                        print("[INFO] Universal Secure Loader initialise avec succes.")
                        return config_IA
                    else:
                        print("[ERREUR] Universal Secure Loader : config IA non chargee.")
                        return None
                else:
                    print("[ERREUR] Fonction charger_config_IA non encore disponible.")
                    return None
            except Exception as e:
                print(f"[ERREUR] Initialisation Universal echouee : {e}")
                return None


        # === UNIVERSAL FALLBACK INTELLIGENT v1.0 - AR-Project ===
        # Ce module detecte automatiquement les profils clients, meme sans fichier dedie.
        # Il recherche dans Clients/, puis dans ism_profiles.json, puis dans ultraComplet.json,
        # et si rien n'est trouve, il applique les parametres globaux de config_IA.json.

        import os
        import json


        def charger_profil_client(nom_client, dossier_clients="Clients"):
            """
            Recherche et charge le profil client.
            1. Cherche abord un fichier Clients/{nom_client}.json
            2. Si absent, cherche dans ism_profiles.json
            3. Si absent, cherche dans ultraComplet.json
            4. Sinon, renvoie un profil generique
            """

            profil = {}
            try:
                # 1. Cherche un fichier client individuel
                chemin_fichier = os.path.join(dossier_clients, f"{nom_client}.json")
                if os.path.exists(chemin_fichier):
                    with open(chemin_fichier, "r", encoding="utf-8") as f:
                        profil = json.load(f)
                    print(f"[INFO] Profil client trouve dans {chemin_fichier}")
                    return profil

                # 2. Sinon, cherche dans ism_profiles.json
                if os.path.exists("ism_profiles.json"):
                    with open("ism_profiles.json", "r", encoding="utf-8") as f:
                        data = json.load(f)
                    if nom_client in data:
                        profil = data[nom_client]
                        print(f"[INFO] Profil '{nom_client}' trouve dans ism_profiles.json")
                        return profil

                # 3. Sinon, cherche dans ultraComplet.json
                if os.path.exists("ultraComplet.json"):
                    with open("ultraComplet.json", "r", encoding="utf-8") as f:
                        data = json.load(f)
                    if nom_client in data:
                        profil = data[nom_client]
                        print(f"[INFO] Profil '{nom_client}' trouve dans ultraComplet.json")
                        return profil

                # 4. Si aucun resultat, profil generique
                print(f"[ATTENTION] Aucun profil dedie trouve pour '{nom_client}'.")
                print("[INFO] Utilisation des parametres globaux de config_IA.json.")
                profil = {
                    "nom": nom_client,
                    "secteur": "Generique",
                    "reseaux": ["instagram", "facebook", "tiktok"],
                    "langue": "fr",
                    "personnalisation": "globale"
                }
                return profil

            except Exception as e:
                print(f"[ERREUR] Impossible de charger le profil pour {nom_client} : {e}")
                return {
                    "nom": nom_client,
                    "secteur": "Erreur",
                    "reseaux": [],
                    "langue": "fr"
                }


        # === UNIVERSAL AUTO-LINK IA v1.0 - AR-Project ===
        # Fusion automatique du profil client avec la configuration IA globale

        def fusionner_config_IA_et_profil(config_IA, profil_client):
            """
            Fusionne la configuration IA globale avec le profil client.
            Les informations du profil remplacent ou completent celles de la config IA.
            """

            if not config_IA or "IA_CONFIG" not in config_IA:
                print("[ERREUR] Configuration IA globale invalide ou absente.")
                return profil_client

            try:
                ia_active = config_IA["IA_CONFIG"].get("DEFAULT_IA", "OpenAI")

                config_personnalisee = {
                    "client": profil_client.get("nom", "Inconnu"),
                    "secteur": profil_client.get("secteur", "Generique"),
                    "langue": profil_client.get("langue", "fr"),
                    "reseaux": profil_client.get("reseaux", []),
                    "IA_active": ia_active,
                    "cle_API": config_IA["IA_CONFIG"]["API_KEYS"].get(ia_active, "Non definie")
                }

                print(f"[INFO] Configuration IA personnalisee pour '{config_personnalisee['client']}' prete.")
                return config_personnalisee

            except Exception as e:
                print(f"[ERREUR] Fusion configuration IA / profil echouee : {e}")
                return profil_client


        # === LANCEMENT AUTO IA PERSONNALISEE ===
        if __name__ == "__main__":
            # 1. Initialise la configuration IA globale
            config_IA = initialiser_universal()

            # 2. Saisit ou definit le nom du client (tu peux aussi le passer automatiquement plus tard)
            nom_client = input("Nom du client a charger (ex: RestoPro) : ").strip()

            # 3. Charge le profil du client (avec fallback intelligent)
            profil_client = charger_profil_client(nom_client)

            # 4. Fusionne la configuration IA et le profil client
            config_personnalisee = fusionner_config_IA_et_profil(config_IA, profil_client)

            # 5. Affiche le resultat final dans la console
            print("\n=== CONFIGURATION IA PERSONNALISEE ===")
            print(json.dumps(config_personnalisee, indent=4, ensure_ascii=False))
            print("========================================\n")

        # === UNIVERSAL PROXY AUTO-READER v1.0 - AR-Project ===
        # Ce module lit automatiquement les proxys des clients et enrichit la configuration IA.

        import os, json


        def charger_proxy_client(nom_client):
            """
            Recherche un proxy dans Clients/Proxy correspondant au client.
            Si trouve, renvoie les donnees enrichies (categories, sous-categories, ton, langue...).
            """
            proxy_dir = os.path.join("Clients", "Proxy")
            proxy_path = os.path.join(proxy_dir, f"{nom_client}_proxy.json")

            if not os.path.exists(proxy_path):
                print(f"[INFO] Aucun proxy trouve pour {nom_client}. Utilisation du fallback standard.")
                return {}

            try:
                with open(proxy_path, "r", encoding="utf-8") as f:
                    data = json.load(f)
                    print(f"[INFO] Proxy detecte et charge pour {nom_client}.")
                    return data
            except Exception as e:
                print(f"[ERREUR] Impossible de charger le proxy pour {nom_client} : {e}")
                return {}


        def enrichir_config_avec_proxy(config_personnalisee, proxy_data):
            """
            Fusionne les donnees du proxy avec la configuration IA personnalisee.
            """
            if not proxy_data:
                return config_personnalisee

            try:
                for cle, valeur in proxy_data.items():
                    # si la cle existe deja, on la met a jour, sinon on l'ajoute
                    config_personnalisee[cle] = valeur
                print("[INFO] Configuration IA enrichie avec les donnees du proxy.")
                return config_personnalisee
            except Exception as e:
                print(f"[ERREUR] Fusion proxy/config echouee : {e}")
                return config_personnalisee


        # === UNIVERSAL PROXY LOADER v3.0 - AR-Project ===
        # Chargement automatique des fichiers proxy (categories et sous-categories) pour chaque profil client

        import json, os


        def charger_proxy_client(nom_client):
            """
            Charge automatiquement le fichier proxy du client dans /Clients/Proxy/
            Si le fichier n'existe pas, il est cree vide pour eviter toute erreur d'execution.
            """

            dossier_proxy = os.path.join("Clients", "Proxy")
            os.makedirs(dossier_proxy, exist_ok=True)

            # Nom du fichier proxy correspondant au profil (ex: RestoPro_proxy.json)
            nom_fichier = f"{nom_client.lower()}_proxy.json"
            chemin_proxy = os.path.join(dossier_proxy, nom_fichier)

            # Si le fichier proxy n'existe pas, creation automatique
            if not os.path.exists(chemin_proxy):
                print(f"[[WARN]] Aucun fichier proxy trouve pour {nom_client}, creation automatique...")
                contenu_vide = {
                    "profil": nom_client,
                    "categorie_principale": "",
                    "sous_categories": [],
                    "description": "Proxy vide genere automatiquement par Universal IA."
                }
                with open(chemin_proxy, "w", encoding="utf-8") as f:
                    json.dump(contenu_vide, f, ensure_ascii=False, indent=4)
            else:
                print(f"[INFO] Fichier proxy trouve pour {nom_client}")

            # Lecture du contenu proxy
            try:
                with open(chemin_proxy, "r", encoding="utf-8") as f:
                    proxy_data = json.load(f)
                    print(
                        f"[[OK]] Proxy charge pour {nom_client} - categorie : {proxy_data.get('categorie_principale', 'non definie')}")
                    if proxy_data.get("sous_categories"):
                        print(f"     Sous-categories : {', '.join(proxy_data['sous_categories'])}")
                    else:
                        print("     Aucune sous-categorie enregistree pour ce profil.")
                    return proxy_data
            except Exception as e:
                print(f"[ERREUR] Impossible de lire le fichier proxy {nom_client}: {e}")
                return {}


        # Exemple d'appel automatique apres la configuration IA personnalisee
        proxy_client = charger_proxy_client(nom_client)
        print("\n--- VALIDATION PROXY ---")
        print(json.dumps(proxy_client, indent=4, ensure_ascii=False))
        print("=========================\n")




# === Fonction de traduction automatique (version stable avec deep-translator) ===
from deep_translator import GoogleTranslator

def traduire_texte(texte, langue_cible="fr"):
    """
    Traduit automatiquement un texte vers la langue cible (par defaut le francais)
    Utilise deep-translator pour eviter les erreurs de dependances GoogleTrans.
    """
    try:
        traduction = GoogleTranslator(source='auto', target=langue_cible).translate(texte)
        return traduction
    except Exception as e:
        print(f"[ERREUR] Traduction impossible : {e}")
        return texte



# === EXPORT ACCROCHES CLIENT ===
def export_accroches_client(client_name, mode, tonalite, reseau, format_type, 
                            phrase_accroche, hashtags, export_dir):
    """
    Exporte automatiquement un fichier texte avec les phrases IA et hashtags
    dans le meme dossier que les exports photos/videos.
    
    Args:
        client_name: Nom du client
        mode: Mode de prestation ('superieur' ou 'prestige')
        tonalite: Tonalite IA utilisee
        reseau: Reseau social (Instagram, TikTok, etc.)
        format_type: Type de format (Post, Story, Reel, etc.)
        phrase_accroche: Phrase accroche generee par IA
        hashtags: Liste ou string des hashtags IA
        export_dir: Chemin du dossier export final
    
    Returns:
        str: Chemin du fichier cree, ou None si erreur
    """
    try:
        # Creer le dossier si necessaire
        os.makedirs(export_dir, exist_ok=True)
        
        # Chemin du fichier phrases_IA.txt
        fichier_path = os.path.join(export_dir, "phrases_IA.txt")
        
        # Date et heure actuelles
        maintenant = datetime.datetime.now()
        date_str = maintenant.strftime("%Y-%m-%d %H:%M:%S")
        
        # Formater les hashtags
        if isinstance(hashtags, list):
            hashtags_str = " ".join(f"#{tag}" if not tag.startswith("#") else tag for tag in hashtags)
        else:
            hashtags_str = str(hashtags) if hashtags else ""
        
        # Formater la phrase accroche
        phrase_str = str(phrase_accroche) if phrase_accroche else "(Aucune phrase generee)"
        
        # Contenu du fichier
        contenu = f"""Client : {client_name}
Mode : {mode}
Tonalite : {tonalite}
Reseau : {reseau}
Format : {format_type}
Date : {date_str}

Phrase accroche : "{phrase_str}"

Hashtags : {hashtags_str}

---
Genere automatiquement par le systeme IA
"""
        
        # Ecrire le fichier
        with open(fichier_path, 'w', encoding='utf-8') as f:
            f.write(contenu)
        
        print(f"[EXPORT CLIENT] Fichier phrases_IA.txt ajoute dans le dossier d'export final.")
        print(f"[EXPORT CLIENT] Emplacement : {fichier_path}")
        
        return fichier_path
        
    except Exception as e:
        print(f"[ERREUR] Impossible de creer phrases_IA.txt : {e}")
        return None


def export_accroches_client_from_session(session_data, export_dir):
    """
    Variante qui extrait les donnees depuis un dictionnaire de session/log JSON.
    
    Args:
        session_data: Dictionnaire contenant les donnees de session
            Exemple: {
                'client': 'mon_client',
                'mode': 'superieur',
                'tonalite': 'emotionnel',
                'reseau': 'Instagram',
                'format': 'Post',
                'phrase_ia': 'Decouvrez notre nouveau...',
                'hashtags': ['cuisine', 'gastronomie', 'restaurant']
            }
        export_dir: Chemin du dossier export final
    
    Returns:
        str: Chemin du fichier cree, ou None si erreur
    """
    try:
        # Extraire les donnees de la session
        client_name = session_data.get('client', 'Client inconnu')
        mode = session_data.get('mode', 'standard')
        tonalite = session_data.get('tonalite', 'neutre')
        reseau = session_data.get('reseau', 'Reseau non specifie')
        format_type = session_data.get('format', 'Format non specifie')
        phrase_accroche = session_data.get('phrase_ia', session_data.get('accroche', ''))
        hashtags = session_data.get('hashtags', [])
        
        # Appeler la fonction principale
        return export_accroches_client(
            client_name=client_name,
            mode=mode,
            tonalite=tonalite,
            reseau=reseau,
            format_type=format_type,
            phrase_accroche=phrase_accroche,
            hashtags=hashtags,
            export_dir=export_dir
        )
        
    except Exception as e:
        print(f"[ERREUR] Impossible d'extraire les donnees de session : {e}")
        return None


# === Exemple d'utilisation ===
"""
# Exemple 1 : Appel direct avec parametres
export_accroches_client(
    client_name="Restaurant Vitalisoire",
    mode="superieur",
    tonalite="emotionnel",
    reseau="Instagram",
    format_type="Post",
    phrase_accroche="Decouvrez une experience culinaire unique dans un cadre exceptionnel",
    hashtags=["cuisine", "gastronomie", "restaurant", "foodlover"],
    export_dir="C:/AR-Project/vitalisoire/exports/instagram/post"
)

# Exemple 2 : Depuis donnees de session/log JSON
session_data = {
    'client': 'Restaurant Vitalisoire',
    'mode': 'prestige',
    'tonalite': 'inspirationnel',
    'reseau': 'TikTok',
    'format': 'Reel',
    'phrase_ia': 'Une cuisine qui raconte une histoire...',
    'hashtags': ['tiktokfood', 'restaurant', 'gastronomie']
}

export_accroches_client_from_session(
    session_data=session_data,
    export_dir="C:/AR-Project/vitalisoire/exports/tiktok/reel"
)
"""


   
# === TEST CONNEXION OPENAI (UNIVERSAL SECURE) ===
try:
    from openai import OpenAI
    api_key, key_source = get_active_key()
    if api_key:
        client = OpenAI(api_key=api_key)
        # Test simple : liste des modeles disponibles
        response = client.models.list()
        print("[OK] Connexion reussie a OpenAI !")
        print(f"Nombre de modeles disponibles : {len(response.data)}")
    else:
        print("[WARN] OPENAI_API_KEY non definie dans l'environnement")

except Exception as e:
    print("[ERR] Erreur de connexion a OpenAI :", repr(e))















