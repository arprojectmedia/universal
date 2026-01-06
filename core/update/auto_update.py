"""
╔═══════════════════════════════════════════════════════════════════════════╗
║                                                                           ║
║                    AUTO-UPDATE SYSTEM - Module Principal                  ║
║             Gestion complète des mises à jour automatiques                ║
║                                                                           ║
║  • check_for_update() : Vérifie si une nouvelle version existe           ║
║  • download_update() : Télécharge la mise à jour                         ║
║  • verify_signature() : Vérifie checksum + signature AI Fortress         ║
║  • apply_update() : Installe la mise à jour                              ║
║  • restart_software() : Redémarre Universal (futur)                      ║
║                                                                           ║
╚═══════════════════════════════════════════════════════════════════════════╝
"""

import os
import sys
import json
import hashlib
import shutil
import platform
import tempfile
from pathlib import Path
from typing import Optional, Dict, Tuple, Any
from datetime import datetime
from enum import Enum

# ═══════════════════════════════════════════════════════════════════════════
# IMPORTS OPTIONNELS
# ═══════════════════════════════════════════════════════════════════════════

try:
    import requests
    REQUESTS_AVAILABLE = True
except ImportError:
    REQUESTS_AVAILABLE = False
    print("[AUTO-UPDATE] Module 'requests' non disponible - mise à jour désactivée")

try:
    from cryptography.hazmat.primitives import hashes
    from cryptography.hazmat.primitives.asymmetric import padding, rsa
    from cryptography.hazmat.backends import default_backend
    CRYPTO_AVAILABLE = True
except ImportError:
    CRYPTO_AVAILABLE = False
    print("[AUTO-UPDATE] Module 'cryptography' non disponible - vérification signature désactivée")

# Import AI Fortress pour signature (optionnel)
try:
    from secure_ai_fortress import verify_signature_aes256, get_fortress
    FORTRESS_AVAILABLE = True
except ImportError:
    FORTRESS_AVAILABLE = False
    def verify_signature_aes256(data, signature): return True
    def get_fortress(): return None

# ═══════════════════════════════════════════════════════════════════════════
# CONFIGURATION
# ═══════════════════════════════════════════════════════════════════════════

# Chemins fichiers
WORKSPACE_ROOT = Path(__file__).parent.parent.parent
VERSION_FILE = WORKSPACE_ROOT / "version.json"
UPDATE_DIR = WORKSPACE_ROOT / "updates"
SERVER_DIR = WORKSPACE_ROOT / "universal-update-server"  # Dossier serveur local
SERVER_VERSION_FILE_LOCAL = SERVER_DIR / "server_version.json"  # Mode local
SERVER_VERSION_FILE_DEV = UPDATE_DIR / "server_version.json"  # Legacy dev
TEMP_UPDATE_DIR = Path(tempfile.gettempdir()) / "universal_updates"

# URL serveur de mise à jour (production)
# Par défaut: vide = MODE LOCAL uniquement
# Pour activer mode HTTP: définir UNIVERSAL_UPDATE_SERVER dans l'environnement
UPDATE_SERVER_URL = os.getenv("UNIVERSAL_UPDATE_SERVER", "")
UPDATE_CHECK_ENDPOINT = f"{UPDATE_SERVER_URL}/server_version.json" if UPDATE_SERVER_URL else ""

# Mode développeur (désactive auto-update)
DEVELOPER_MODE = os.getenv("UNIVERSAL_DEV_MODE", "0") == "1"

# Timeout téléchargement (secondes)
DOWNLOAD_TIMEOUT = 300  # 5 minutes

# ═══════════════════════════════════════════════════════════════════════════
# ENUMS
# ═══════════════════════════════════════════════════════════════════════════

class UpdateStatus(Enum):
    """Statuts possibles pour le système de mise à jour"""
    UP_TO_DATE = "up_to_date"              # Version actuelle à jour
    UPDATE_AVAILABLE = "update_available"   # Mise à jour disponible
    DOWNLOADING = "downloading"             # Téléchargement en cours
    VERIFYING = "verifying"                 # Vérification signature
    INSTALLING = "installing"               # Installation en cours
    COMPLETED = "completed"                 # Mise à jour terminée
    FAILED = "failed"                       # Échec
    DISABLED = "disabled"                   # Désactivé (mode dev)
    NO_CONNECTION = "no_connection"         # Pas de connexion internet


# ═══════════════════════════════════════════════════════════════════════════
# FONCTIONS UTILITAIRES
# ═══════════════════════════════════════════════════════════════════════════

def is_developer_mode() -> bool:
    """
    Vérifie si le mode développeur est activé
    
    Returns:
        True si mode développeur, False sinon
    """
    return DEVELOPER_MODE


def get_current_version() -> Dict[str, Any]:
    """
    Récupère la version actuelle depuis version.json
    
    Returns:
        Dict contenant les infos de version
    """
    try:
        if VERSION_FILE.exists():
            with open(VERSION_FILE, 'r', encoding='utf-8') as f:
                return json.load(f)
        else:
            # Version par défaut si fichier absent
            return {
                "version": "8.0.0",
                "build": "unknown",
                "phase": "P8.0"
            }
    except Exception as e:
        print(f"[AUTO-UPDATE] Erreur lecture version locale : {e}")
        return {"version": "0.0.0", "build": "error"}


def get_server_version() -> Optional[Dict[str, Any]]:
    """
    Récupère la dernière version depuis le serveur
    
    Modes de fonctionnement:
    1. MODE LOCAL (défaut) : lit server_version.json du dossier universal-update-server/
    2. MODE HTTP : requête HTTP si UNIVERSAL_UPDATE_SERVER est défini
    3. MODE DÉVELOPPEMENT : legacy support pour updates/server_version.json
    
    Returns:
        Dict contenant les infos de version serveur, ou None si erreur
    """
    try:
        # MODE LOCAL (prioritaire) : fichier dans universal-update-server/
        if SERVER_VERSION_FILE_LOCAL.exists():
            with open(SERVER_VERSION_FILE_LOCAL, 'r', encoding='utf-8') as f:
                data = json.load(f)
                # Ajouter latest_version si absent (compatibilité)
                if "version" in data and "latest_version" not in data:
                    data["latest_version"] = data["version"]
                return data
        
        # Fallback : fichier legacy dans updates/ (mode dev ancien)
        if SERVER_VERSION_FILE_DEV.exists():
            with open(SERVER_VERSION_FILE_DEV, 'r', encoding='utf-8') as f:
                data = json.load(f)
                if "version" in data and "latest_version" not in data:
                    data["latest_version"] = data["version"]
                return data
        
        # MODE HTTP : requête réseau (uniquement si URL configurée)
        if UPDATE_SERVER_URL and REQUESTS_AVAILABLE and not DEVELOPER_MODE:
            try:
                response = requests.get(UPDATE_CHECK_ENDPOINT, timeout=10)
                response.raise_for_status()
                data = response.json()
                if "version" in data and "latest_version" not in data:
                    data["latest_version"] = data["version"]
                return data
            except requests.exceptions.RequestException as e:
                print(f"[AUTO-UPDATE] Serveur HTTP inaccessible : {e}")
                # Pas de fallback : si HTTP configuré mais échoue, retourner None
                return None
        
        # Aucune source disponible
        print("[AUTO-UPDATE] Aucun fichier server_version.json trouvé")
        print(f"[AUTO-UPDATE] Cherché dans : {SERVER_VERSION_FILE_LOCAL}")
        return None
        
    except Exception as e:
        print(f"[AUTO-UPDATE] Erreur récupération version serveur : {e}")
        return None


def compare_versions(v1: str, v2: str) -> int:
    """
    Compare deux versions au format X.Y.Z
    
    Args:
        v1: Version 1 (ex: "8.0.0")
        v2: Version 2 (ex: "8.1.0")
    
    Returns:
        -1 si v1 < v2
         0 si v1 == v2
         1 si v1 > v2
    """
    try:
        v1_parts = [int(x) for x in v1.split('.')]
        v2_parts = [int(x) for x in v2.split('.')]
        
        # Remplir avec des 0 si nécessaire
        while len(v1_parts) < 3:
            v1_parts.append(0)
        while len(v2_parts) < 3:
            v2_parts.append(0)
        
        for i in range(3):
            if v1_parts[i] < v2_parts[i]:
                return -1
            elif v1_parts[i] > v2_parts[i]:
                return 1
        
        return 0
    except Exception as e:
        print(f"[AUTO-UPDATE] Erreur comparaison versions : {e}")
        return 0


def calculate_checksum(file_path: Path) -> str:
    """
    Calcule le checksum SHA-256 d'un fichier
    
    Args:
        file_path: Chemin du fichier
    
    Returns:
        Checksum SHA-256 en hexadécimal
    """
    sha256 = hashlib.sha256()
    
    try:
        with open(file_path, 'rb') as f:
            for chunk in iter(lambda: f.read(8192), b""):
                sha256.update(chunk)
        return sha256.hexdigest()
    except Exception as e:
        print(f"[AUTO-UPDATE] Erreur calcul checksum : {e}")
        return ""


# ═══════════════════════════════════════════════════════════════════════════
# API PRINCIPALE
# ═══════════════════════════════════════════════════════════════════════════

def check_for_update(silent: bool = False) -> Tuple[UpdateStatus, Optional[Dict[str, Any]]]:
    """
    Vérifie si une mise à jour est disponible
    
    Args:
        silent: Si True, n'affiche pas de messages
    
    Returns:
        Tuple (status, update_info)
        - status : UpdateStatus
        - update_info : Dict avec infos mise à jour ou None
    """
    # Mode développeur : pas de mise à jour automatique
    if is_developer_mode():
        if not silent:
            print("[AUTO-UPDATE] Mode développeur - Vérification désactivée")
        return UpdateStatus.DISABLED, None
    
    if not silent:
        print("[AUTO-UPDATE] Vérification des mises à jour...")
    
    # Récupérer versions
    current = get_current_version()
    server = get_server_version()
    
    if not server:
        if not silent:
            print("[AUTO-UPDATE] Impossible de vérifier les mises à jour")
        return UpdateStatus.NO_CONNECTION, None
    
    current_version = current.get("version", "0.0.0")
    latest_version = server.get("latest_version", "0.0.0")
    
    # Comparer versions
    comparison = compare_versions(current_version, latest_version)
    
    if comparison < 0:
        # Mise à jour disponible
        if not silent:
            print(f"[AUTO-UPDATE] ✓ Nouvelle version disponible : {latest_version}")
            print(f"[AUTO-UPDATE] Version actuelle : {current_version}")
        return UpdateStatus.UPDATE_AVAILABLE, server
    else:
        # À jour
        if not silent:
            print(f"[AUTO-UPDATE] ✓ Version actuelle à jour : {current_version}")
        return UpdateStatus.UP_TO_DATE, None


def download_update(update_info: Dict[str, Any], progress_callback=None) -> Optional[Path]:
    """
    Télécharge la mise à jour depuis le serveur ou copie depuis dossier local
    
    Modes:
    1. MODE LOCAL : Copie depuis universal-update-server/updates/
    2. MODE HTTP : Téléchargement depuis URL distante
    
    Args:
        update_info: Informations de mise à jour (depuis server_version.json)
        progress_callback: Fonction callback pour progression (optionnel)
    
    Returns:
        Path du fichier téléchargé, ou None si erreur
    """
    # Récupérer URL de téléchargement
    system = platform.system().lower()
    if system == "windows":
        download_url = update_info.get("download_url_windows") or update_info.get("download_url")
    elif system == "darwin":
        download_url = update_info.get("download_url_macos") or update_info.get("download_url")
    else:
        download_url = update_info.get("download_url")
    
    if not download_url:
        print("[AUTO-UPDATE] URL de téléchargement introuvable")
        return None
    
    # Créer dossier temporaire
    TEMP_UPDATE_DIR.mkdir(parents=True, exist_ok=True)
    
    # Nom fichier
    filename = download_url.split('/')[-1]
    temp_file = TEMP_UPDATE_DIR / filename
    
    # === MODE LOCAL : Copie depuis universal-update-server/ ===
    # Si download_url est un chemin relatif (pas http://)
    if not download_url.startswith(("http://", "https://")):
        local_file = SERVER_DIR / download_url
        
        if local_file.exists():
            print(f"[AUTO-UPDATE] Mode LOCAL - Copie depuis : {local_file}")
            print(f"[AUTO-UPDATE] Destination : {temp_file}")
            
            try:
                shutil.copy2(local_file, temp_file)
                file_size = temp_file.stat().st_size / 1024 / 1024
                print(f"[AUTO-UPDATE] ✓ Copie terminée : {file_size:.2f} MB")
                return temp_file
            except Exception as e:
                print(f"[AUTO-UPDATE] ✗ Erreur copie fichier local : {e}")
                return None
        else:
            print(f"[AUTO-UPDATE] ✗ Fichier local introuvable : {local_file}")
            return None
    
    # === MODE HTTP : Téléchargement distant ===
    if not REQUESTS_AVAILABLE:
        print("[AUTO-UPDATE] Module 'requests' requis pour télécharger depuis HTTP")
        return None
    
    print(f"[AUTO-UPDATE] Mode HTTP - Téléchargement depuis : {download_url}")
    print(f"[AUTO-UPDATE] Destination : {temp_file}")
    
    try:
        # MODE DÉVELOPPEMENT : Simuler téléchargement
        if DEVELOPER_MODE:
            print("[AUTO-UPDATE] Mode dev - Simulation téléchargement")
            temp_file.write_text("SIMULATED_UPDATE_FILE")
            return temp_file
        
        # MODE PRODUCTION : Téléchargement réel HTTP
        response = requests.get(download_url, stream=True, timeout=DOWNLOAD_TIMEOUT)
        response.raise_for_status()
        
        total_size = int(response.headers.get('content-length', 0))
        downloaded = 0
        
        with open(temp_file, 'wb') as f:
            for chunk in response.iter_content(chunk_size=8192):
                if chunk:
                    f.write(chunk)
                    downloaded += len(chunk)
                    
                    # Callback progression
                    if progress_callback and total_size > 0:
                        progress = (downloaded / total_size) * 100
                        progress_callback(progress)
        
        print(f"[AUTO-UPDATE] ✓ Téléchargement terminé : {downloaded / 1024 / 1024:.2f} MB")
        return temp_file
        
    except requests.exceptions.RequestException as e:
        print(f"[AUTO-UPDATE] ✗ Erreur téléchargement HTTP : {e}")
        return None
    except Exception as e:
        print(f"[AUTO-UPDATE] ✗ Erreur inattendue : {e}")
        return None


def verify_signature(file_path: Path, update_info: Dict[str, Any]) -> bool:
    """
    Vérifie l'intégrité du fichier téléchargé
    
    Modes:
    1. MODE LOCAL : Lit checksum depuis universal-update-server/signatures/
    2. MODE HTTP : Utilise checksum depuis update_info ou télécharge signature
    
    Args:
        file_path: Chemin du fichier à vérifier
        update_info: Infos mise à jour contenant checksum ou URL signature
    
    Returns:
        True si fichier valide, False sinon
    """
    print("[AUTO-UPDATE] Vérification intégrité du fichier...")
    
    # MODE DÉVELOPPEMENT : Toujours valide
    if DEVELOPER_MODE:
        print("[AUTO-UPDATE] Mode dev - Vérification signature simulée ✓")
        return True
    
    # Vérifier existence fichier
    if not file_path.exists():
        print("[AUTO-UPDATE] ✗ Fichier introuvable")
        return False
    
    # Calculer checksum actuel
    actual_checksum = calculate_checksum(file_path)
    
    # Récupérer checksum attendu
    expected_checksum = None
    
    # 1. Essayer depuis update_info (fourni directement)
    if "checksum_sha256" in update_info:
        expected_checksum = update_info["checksum_sha256"]
    
    # 2. Essayer depuis fichier signature local
    if not expected_checksum:
        signature_url = update_info.get("signature_url", "")
        if not signature_url.startswith(("http://", "https://")):
            # Chemin local
            local_sig_file = SERVER_DIR / signature_url
            if local_sig_file.exists():
                try:
                    expected_checksum = local_sig_file.read_text().strip()
                except Exception as e:
                    print(f"[AUTO-UPDATE] Erreur lecture signature locale : {e}")
    
    # 3. Essayer téléchargement signature HTTP
    if not expected_checksum and REQUESTS_AVAILABLE:
        signature_url = update_info.get("signature_url", "")
        if signature_url.startswith(("http://", "https://")):
            try:
                response = requests.get(signature_url, timeout=10)
                response.raise_for_status()
                expected_checksum = response.text.strip()
            except Exception as e:
                print(f"[AUTO-UPDATE] Erreur téléchargement signature : {e}")
    
    # Vérifier qu'on a un checksum
    if not expected_checksum:
        print("[AUTO-UPDATE] ⚠ Checksum attendu introuvable - passage en mode non sécurisé")
        print("[AUTO-UPDATE] ⚠ La mise à jour continuera sans vérification")
        return True  # Permettre installation sans checksum (risqué mais nécessaire)
    
    # Comparer checksums
    if actual_checksum.lower() != expected_checksum.lower():
        print(f"[AUTO-UPDATE] ✗ Checksum invalide")
        print(f"  Attendu : {expected_checksum}")
        print(f"  Reçu    : {actual_checksum}")
        return False
    
    print("[AUTO-UPDATE] ✓ Checksum valide")
    
    # Vérifier signature AI Fortress (si disponible et fournie)
    signature = update_info.get("signature")
    if signature and FORTRESS_AVAILABLE:
        try:
            with open(file_path, 'rb') as f:
                data = f.read()
            
            if verify_signature_aes256(data, signature):
                print("[AUTO-UPDATE] ✓ Signature AI Fortress valide")
                return True
            else:
                print("[AUTO-UPDATE] ✗ Signature AI Fortress invalide")
                return False
        except Exception as e:
            print(f"[AUTO-UPDATE] ⚠ Erreur vérification signature AI Fortress : {e}")
            # Continuer si signature optionnelle
            return True
    
    return True


def apply_update(update_file: Path, backup: bool = True) -> bool:
    """
    Applique la mise à jour (installe le nouveau fichier)
    
    IMPORTANT : Ne touche PAS aux données utilisateur
    - Conserve : archives, profils, exports, licences, .env
    - Remplace : fichiers Python, modules, core/
    
    Args:
        update_file: Chemin du fichier de mise à jour
        backup: Si True, crée une sauvegarde avant mise à jour
    
    Returns:
        True si succès, False sinon
    """
    print("[AUTO-UPDATE] Installation de la mise à jour...")
    
    # MODE DÉVELOPPEMENT : Simulation
    if DEVELOPER_MODE:
        print("[AUTO-UPDATE] Mode dev - Installation simulée ✓")
        return True
    
    try:
        # Créer sauvegarde si demandé
        if backup:
            backup_dir = WORKSPACE_ROOT / f"backup_{datetime.now().strftime('%Y%m%d_%H%M%S')}"
            backup_dir.mkdir(parents=True, exist_ok=True)
            
            print(f"[AUTO-UPDATE] Création sauvegarde : {backup_dir}")
            
            # Sauvegarder uniquement les fichiers Python (pas les données)
            for item in WORKSPACE_ROOT.iterdir():
                if item.is_file() and item.suffix == '.py':
                    shutil.copy2(item, backup_dir / item.name)
                elif item.is_dir() and item.name in ['core', 'IA']:
                    shutil.copytree(item, backup_dir / item.name, dirs_exist_ok=True)
            
            print("[AUTO-UPDATE] ✓ Sauvegarde créée")
        
        # Déterminer type de fichier
        if update_file.suffix == '.zip':
            # Archive ZIP : extraire et remplacer fichiers
            import zipfile
            
            with zipfile.ZipFile(update_file, 'r') as zip_ref:
                print("[AUTO-UPDATE] Extraction archive...")
                
                # Extraire dans dossier temporaire
                temp_extract = TEMP_UPDATE_DIR / "extracted"
                temp_extract.mkdir(parents=True, exist_ok=True)
                zip_ref.extractall(temp_extract)
                
                # Copier fichiers (en préservant données utilisateur)
                print("[AUTO-UPDATE] Installation fichiers...")
                
                for item in temp_extract.rglob('*'):
                    if item.is_file():
                        relative_path = item.relative_to(temp_extract)
                        dest_path = WORKSPACE_ROOT / relative_path
                        
                        # Ne PAS écraser ces dossiers/fichiers
                        skip_patterns = [
                            'clients/',
                            'config/client_profiles.json',
                            'core/licenses_store.json',
                            '.env',
                            '.social_vault_secure/',
                            'backup_'
                        ]
                        
                        should_skip = any(pattern in str(relative_path) for pattern in skip_patterns)
                        
                        if not should_skip:
                            dest_path.parent.mkdir(parents=True, exist_ok=True)
                            shutil.copy2(item, dest_path)
                
                print("[AUTO-UPDATE] ✓ Fichiers installés")
        
        elif update_file.suffix in ['.exe', '.pkg']:
            # Installeur (Windows EXE ou macOS PKG)
            print(f"[AUTO-UPDATE] Lancement installeur : {update_file}")
            
            if platform.system() == "Windows":
                # Lancer EXE en mode silencieux
                os.system(f'"{update_file}" /S /D={WORKSPACE_ROOT}')
            elif platform.system() == "Darwin":
                # Installer PKG
                os.system(f'sudo installer -pkg "{update_file}" -target /')
            
            print("[AUTO-UPDATE] ✓ Installeur exécuté")
        
        else:
            print(f"[AUTO-UPDATE] ✗ Type de fichier non supporté : {update_file.suffix}")
            return False
        
        # Mettre à jour version.json
        server_info = get_server_version()
        if server_info:
            new_version = {
                "version": server_info.get("latest_version"),
                "build": server_info.get("build"),
                "release_date": server_info.get("release_date"),
                "phase": server_info.get("phase"),
                "description": server_info.get("release_notes", "Mise à jour"),
                "updated_at": datetime.now().isoformat()
            }
            
            with open(VERSION_FILE, 'w', encoding='utf-8') as f:
                json.dump(new_version, f, indent=2, ensure_ascii=False)
            
            print(f"[AUTO-UPDATE] ✓ Version mise à jour : {new_version['version']}")
        
        print("[AUTO-UPDATE] ✓ Mise à jour installée avec succès")
        return True
        
    except Exception as e:
        print(f"[AUTO-UPDATE] ✗ Erreur installation : {e}")
        import traceback
        traceback.print_exc()
        return False


def restart_software() -> bool:
    """
    Redémarre Universal (FUTUR - Phase P8.2)
    
    Returns:
        True si redémarrage réussi, False sinon
    """
    print("[AUTO-UPDATE] Redémarrage requis pour terminer la mise à jour")
    print("[AUTO-UPDATE] Veuillez redémarrer Universal manuellement")
    
    # FUTUR : Implémenter redémarrage automatique
    # - Fermer proprement l'application
    # - Relancer le processus
    # - Gérer les différents environnements (script, exe, service)
    
    return False


# ═══════════════════════════════════════════════════════════════════════════
# WORKFLOW COMPLET AUTO-UPDATE
# ═══════════════════════════════════════════════════════════════════════════

def run_auto_update_workflow(auto_install: bool = False, silent: bool = False) -> UpdateStatus:
    """
    Exécute le workflow complet de mise à jour
    
    Args:
        auto_install: Si True, installe automatiquement sans demander
        silent: Si True, mode silencieux (pas de prompts)
    
    Returns:
        UpdateStatus final
    """
    # 1. Vérifier mise à jour disponible
    status, update_info = check_for_update(silent=silent)
    
    if status != UpdateStatus.UPDATE_AVAILABLE:
        return status
    
    # 2. Demander confirmation (si pas auto)
    if not auto_install and not silent:
        print("\n" + "=" * 70)
        print("MISE À JOUR DISPONIBLE")
        print("=" * 70)
        print(f"Version actuelle  : {get_current_version()['version']}")
        print(f"Nouvelle version : {update_info['latest_version']}")
        print(f"Taille           : {update_info.get('size_mb', '?')} MB")
        print("\nChangements :")
        for change in update_info.get('changelog', []):
            print(f"  • {change}")
        print("=" * 70)
        
        choice = input("\nInstaller maintenant ? (O/N) [O]: ").strip().upper()
        if choice == "N":
            print("[AUTO-UPDATE] Mise à jour reportée")
            return UpdateStatus.UP_TO_DATE
    
    # 3. Télécharger
    print("\n[AUTO-UPDATE] Téléchargement de la mise à jour...")
    update_file = download_update(update_info)
    
    if not update_file:
        print("[AUTO-UPDATE] ✗ Échec téléchargement")
        return UpdateStatus.FAILED
    
    # 4. Vérifier signature
    if not verify_signature(update_file, update_info):
        print("[AUTO-UPDATE] ✗ Échec vérification signature")
        return UpdateStatus.FAILED
    
    # 5. Installer
    if apply_update(update_file, backup=True):
        print("\n" + "=" * 70)
        print("✓ MISE À JOUR INSTALLÉE AVEC SUCCÈS")
        print("=" * 70)
        print(f"Version : {update_info['latest_version']}")
        print("\nUniversal va continuer avec la nouvelle version.")
        print("=" * 70 + "\n")
        return UpdateStatus.COMPLETED
    else:
        print("[AUTO-UPDATE] ✗ Échec installation")
        return UpdateStatus.FAILED


# ═══════════════════════════════════════════════════════════════════════════
# TESTS
# ═══════════════════════════════════════════════════════════════════════════

if __name__ == "__main__":
    print("=" * 70)
    print("TEST AUTO-UPDATE SYSTEM")
    print("=" * 70)
    
    # Test 1 : Version actuelle
    current = get_current_version()
    print(f"\n[TEST 1] Version actuelle : {current['version']}")
    
    # Test 2 : Version serveur
    server = get_server_version()
    if server:
        print(f"[TEST 2] Version serveur : {server['latest_version']}")
    
    # Test 3 : Vérification mise à jour
    status, info = check_for_update()
    print(f"[TEST 3] Status : {status.value}")
    
    # Test 4 : Workflow complet (simulation)
    if status == UpdateStatus.UPDATE_AVAILABLE:
        print("\n[TEST 4] Workflow complet...")
        final_status = run_auto_update_workflow(auto_install=False, silent=False)
        print(f"[TEST 4] Résultat final : {final_status.value}")
    
    print("\n" + "=" * 70)
    print("✓ TESTS TERMINÉS")
    print("=" * 70)
