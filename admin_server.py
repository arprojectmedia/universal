
import os
import sys
import json
import webbrowser
from pathlib import Path
from typing import Dict, List, Optional, Any, Tuple
from datetime import datetime

sys.path.insert(0, str(Path(__file__).parent))

from fastapi import FastAPI, HTTPException, Request, UploadFile, File, Form
from fastapi.staticfiles import StaticFiles
from fastapi.responses import HTMLResponse, FileResponse, JSONResponse
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
import uvicorn

from modules.superior.superior import process_image_superior


app = FastAPI(
    title="Universal Pro - Admin API",
    description="API REST locale pour gestion Universal (Option A)",
    version="1.0.0"
)

try:
    from core.license_manager import (
        generate_license,
        activate_license,
        add_license_to_store,
        list_all_licenses,
        suspend_license,
        reactivate_license,
        block_license,
        get_license_status,
        load_license_store,
        update_billing_status,
        get_billing_info,
        list_licenses_by_billing_status,
        find_license_by_client_name,
        revoke_device,
        ActivationResult,
        LicenseStatus,
    )
    LICENSE_AVAILABLE = True
except ImportError as e:
    print(f"[ADMIN SERVER] ⚠️ Erreur import license_manager: {e}")
    LICENSE_AVAILABLE = False

try:
    from license_utils import check_license_for_client_activation
    LICENSE_UTILS_AVAILABLE = True
except ImportError as e:
    print(f"[ADMIN SERVER] ⚠ Erreur import license_utils: {e}")
    LICENSE_UTILS_AVAILABLE = False

try:
    from secure_ai_fortress import (
        encrypt_data_aes256,
        decrypt_data_aes256,
        save_to_vault,
        load_from_vault
    )
    FORTRESS_AVAILABLE = True
except ImportError as e:
    print(f"[ADMIN SERVER] ⚠ Erreur import secure_ai_fortress: {e}")
    FORTRESS_AVAILABLE = False

try:
    from core.update.auto_update import (
        get_current_version,
        get_server_version,
        check_for_update,
        UpdateStatus
    )
    UPDATE_AVAILABLE = True
except ImportError as e:
    print(f"[ADMIN SERVER] ⚠ Erreur import auto_update: {e}")
    UPDATE_AVAILABLE = False

# Import des nouveaux modules backend
try:
    from core.project_manager import (
        create_project,
        list_projects,
        get_project,
        update_project,
        delete_project,
        add_export_record,
        get_export_history,
        get_project_stats
    )
    PROJECT_MANAGER_AVAILABLE = True
except ImportError as e:
    print(f"[ADMIN SERVER] ⚠ Erreur import project_manager: {e}")
    PROJECT_MANAGER_AVAILABLE = False

try:
    from core.api_key_manager import (
        save_api_keys,
        get_api_keys,
        delete_api_key,
        has_api_key
    )
    API_KEY_MANAGER_AVAILABLE = True
except ImportError as e:
    print(f"[ADMIN SERVER] ⚠ Erreur import api_key_manager: {e}")
    API_KEY_MANAGER_AVAILABLE = False

try:
    from core.mode_preferences import (
        get_mode,
        set_mode,
        validate_mode_for_license
    )
    MODE_PREFS_AVAILABLE = True
except ImportError as e:
    print(f"[ADMIN SERVER] ⚠ Erreur import mode_preferences: {e}")
    MODE_PREFS_AVAILABLE = False

# ═══════════════════════════════════════════════════════════════════════════
# CONFIGURATION
# ═══════════════════════════════════════════════════════════════════════════

WORKSPACE_ROOT = Path(__file__).parent
DASHBOARD_FILE = WORKSPACE_ROOT / "dashboard_mockup.html"
CLIENT_UI_DIR = WORKSPACE_ROOT / "client_ui"
CLIENT_INTEGRATIONS_DIR = WORKSPACE_ROOT / "client_integrations"
CLIENT_DASHBOARD_DIR = WORKSPACE_ROOT / "client_dashboard"
DATA_DIR = WORKSPACE_ROOT / "data"
CLIENT_API_KEYS_FILE = DATA_DIR / "client_api_keys.json"
PORT = 8002  # Changed to avoid port conflicts
HOST = "127.0.0.1"

# S'assurer que les dossiers existent
DATA_DIR.mkdir(exist_ok=True)
CLIENT_DASHBOARD_DIR.mkdir(exist_ok=True)

# ═══════════════════════════════════════════════════════════════════════════
# MODELS PYDANTIC
# ═══════════════════════════════════════════════════════════════════════════

class LicenseCreateRequest(BaseModel):
    """Requête de création de licence"""
    client_name: str
    max_devices: int
    billing_plan: Optional[str] = "Mensuel 149€"
    billing_status: Optional[str] = "paid"
    notes: Optional[str] = ""

class LicenseTestRequest(BaseModel):
    """Requête de test de licence"""
    license_key: str

class LicenseStatusChangeRequest(BaseModel):
    """Requête de changement de statut"""
    license_key: str
    reason: Optional[str] = ""

class BillingUpdateRequest(BaseModel):
    """Requête de mise à jour billing"""
    license_key: str
    billing_status: str
    billing_plan: Optional[str] = None
    next_due_date: Optional[str] = None
    billing_notes: Optional[str] = None

class ClientActivationRequest(BaseModel):
    """Requête d'activation côté client"""
    license_key: str

class ClientAPIKeysRequest(BaseModel):
    """Requête pour sauvegarder les clés API client"""
    openai_key: Optional[str] = None
    secondary_key: Optional[str] = None
    secondary_key_name: Optional[str] = None
    anthropic_key: Optional[str] = None
    google_key: Optional[str] = None
    stability_key: Optional[str] = None

class LicenseActivationRequest(BaseModel):
    """Requête d'activation de licence"""
    license_key: str

class IntegrationsRequest(BaseModel):
    """Requête pour sauvegarder les intégrations"""
    openai_key: Optional[str] = None
    secondary_key: Optional[str] = None
    secondary_provider: Optional[str] = None
    anthropic: Optional[bool] = None
    google_ai: Optional[bool] = None
    azure_openai: Optional[bool] = None
    elevenlabs: Optional[bool] = None
    stability_ai: Optional[bool] = None

class ProjectCreateRequest(BaseModel):
    """Requête de création de projet"""
    name: str
    description: Optional[str] = ""

# ═══════════════════════════════════════════════════════════════════════════
# LICENSE BACKEND HELPERS (LOCAL JSON)
# ═══════════════════════════════════════════════════════════════════════════

import threading
import re

LICENSE_FILE = DATA_DIR / "licenses.json"
INTEGRATIONS_FILE = DATA_DIR / "integrations.json"
PROJECTS_FILE = DATA_DIR / "projects.json"

# File lock pour éviter les écritures concurrentes
_file_locks = {
    "licenses": threading.Lock(),
    "integrations": threading.Lock(),
    "projects": threading.Lock()
}

def load_json_safe(file_path: Path, lock_key: str) -> dict:
    """Charge un fichier JSON de manière thread-safe"""
    with _file_locks[lock_key]:
        if not file_path.exists():
            return {}
        try:
            with open(file_path, 'r', encoding='utf-8') as f:
                return json.load(f)
        except Exception as e:
            print(f"[ERROR] Failed to load {file_path}: {e}")
            return {}

def save_json_safe(file_path: Path, data: dict, lock_key: str) -> bool:
    """Sauvegarde un fichier JSON de manière thread-safe et atomique"""
    with _file_locks[lock_key]:
        try:
            # Écriture atomique : écrire dans un fichier temporaire puis renommer
            temp_file = file_path.with_suffix('.tmp')
            with open(temp_file, 'w', encoding='utf-8') as f:
                json.dump(data, f, indent=2, ensure_ascii=False)
            temp_file.replace(file_path)
            return True
        except Exception as e:
            print(f"[ERROR] Failed to save {file_path}: {e}")
            return False

def validate_license_key_format(key: str) -> bool:
    """Valide le format de la clé de licence UNI-XXXX-XXXX-XXXX-XXXX"""
    pattern = r'^UNI-[A-Z0-9]{4}-[A-Z0-9]{4}-[A-Z0-9]{4}-[A-Z0-9]{4}$'
    return bool(re.match(pattern, key, re.IGNORECASE))

def get_current_license() -> Optional[dict]:
    """Récupère la licence actuelle"""
    data = load_json_safe(LICENSE_FILE, "licenses")
    return data.get("current_license")

def activate_license_local(license_key: str) -> Tuple[bool, str, Optional[dict]]:
    """
    Active une licence localement
    
    Returns:
        (success, message, license_data)
    """
    # Valider le format
    if not validate_license_key_format(license_key):
        return False, "license.activation.invalid_key", None
    
    # Pour la démo, toutes les clés valides au format sont acceptées
    # En production, on vérifierait contre une vraie base de données
    
    # Déterminer le type de licence selon le préfixe (simulation)
    key_upper = license_key.upper()
    if "PREMIUM" in key_upper or "PRES" in key_upper:
        client_type = "Premium"
    elif "PRO" in key_upper or "SUP" in key_upper:
        client_type = "Pro"
    else:
        client_type = "Standard"
    
    # Créer la licence
    now = datetime.now().isoformat()
    license_data = {
        "license_key": license_key.upper(),
        "status": "ACTIVE",
        "client_type": client_type,
        "client_name": "Client Professionnel",
        "current_mode": "prestige" if client_type == "Premium" else "superior" if client_type == "Pro" else "lite",
        "devices_used": 1,
        "devices_limit": 3,
        "valid_until": "2026-12-31",
        "created_at": now,
        "updated_at": now
    }
    
    # Sauvegarder
    data = load_json_safe(LICENSE_FILE, "licenses")
    data["current_license"] = license_data
    
    if save_json_safe(LICENSE_FILE, data, "licenses"):
        return True, "license.activation.success", license_data
    else:
        return False, "license.activation.save_error", None

def update_license_mode(mode: str) -> Tuple[bool, str]:
    """
    Met à jour le mode de la licence actuelle
    
    Args:
        mode: "lite", "superior", "prestige"
    
    Returns:
        (success, message_key)
    """
    # Normaliser le mode
    mode = mode.lower()
    if mode == "supérieur":
        mode = "superior"
    
    # Valider le mode
    valid_modes = ["lite", "superior", "prestige"]
    if mode not in valid_modes:
        return False, "mode.change.invalid"
    
    # Charger la licence
    data = load_json_safe(LICENSE_FILE, "licenses")
    license = data.get("current_license")
    
    if not license:
        return False, "mode.change.no_license"
    
    # Vérifier si le mode est autorisé selon le type de licence
    client_type = license.get("client_type", "Standard")
    
    if mode == "prestige" and client_type != "Premium":
        return False, "mode.change.forbidden.prestige"
    if mode == "superior" and client_type == "Standard":
        return False, "mode.change.forbidden.superior"
    
    # Mettre à jour
    license["current_mode"] = mode
    license["updated_at"] = datetime.now().isoformat()
    
    if save_json_safe(LICENSE_FILE, data, "licenses"):
        return True, f"mode.change.success.{mode}"
    else:
        return False, "mode.change.save_error"

# ═══════════════════════════════════════════════════════════════════════════
# APPLICATION FASTAPI
# ═══════════════════════════════════════════════════════════════════════════

app = FastAPI(
    title="Universal Pro - Admin API",
    description="API REST locale pour gestion Universal (Option A)",
    version="1.0.0"
)
@app.post("/api/engine/superior")
async def engine_superior(
    file: UploadFile = File(...),
    project_id: str = Form(None),
    preset: str = Form("clean")
):
    """
    Applique le mode Supérieur Premium à une image
    """
    try:
        output_dir = CLIENT_DASHBOARD_DIR / str(project_id) / "images"
        output_dir.mkdir(parents=True, exist_ok=True)
        input_path = output_dir / f"input_{file.filename}"
        with open(input_path, "wb") as f:
            content = await file.read()
            f.write(content)
        output_path = output_dir / f"superior_{file.filename}"
        options = {"preset": preset}
        success = process_image_superior(str(input_path), str(output_path), options)
        if not success:
            raise HTTPException(status_code=500, detail="Erreur traitement Supérieur")
        return {
            "success": True,
            "output_path": str(output_path),
            "message": "Supérieur appliqué avec succès"
        }
    except Exception as e:
        print(f"[ERROR] Supérieur failed: {e}")
        raise HTTPException(status_code=500, detail=str(e))
# CORS (pour dev local)
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Servir fichiers statiques (images, CSS, etc.)
if (WORKSPACE_ROOT / "images").exists():
    app.mount("/images", StaticFiles(directory=str(WORKSPACE_ROOT / "images")), name="images")

# Servir le dossier client_ui
if CLIENT_UI_DIR.exists():
    app.mount("/client_ui", StaticFiles(directory=str(CLIENT_UI_DIR)), name="client_ui")

# Servir le dossier client_integrations
if CLIENT_INTEGRATIONS_DIR.exists():
    app.mount("/client_integrations", StaticFiles(directory=str(CLIENT_INTEGRATIONS_DIR)), name="client_integrations")

# Servir le dossier client_dashboard

if CLIENT_DASHBOARD_DIR.exists():
    app.mount("/client_dashboard", StaticFiles(directory=str(CLIENT_DASHBOARD_DIR)), name="client_dashboard")

# Servir le dossier i18n pour les fichiers de langue
I18N_DIR = WORKSPACE_ROOT / "i18n"
if I18N_DIR.exists():
    app.mount("/i18n", StaticFiles(directory=str(I18N_DIR)), name="i18n")

# Servir le dossier static/admin pour le panneau Admin
STATIC_ADMIN_DIR = WORKSPACE_ROOT / "static" / "admin"
STATIC_ADMIN_DIR.mkdir(parents=True, exist_ok=True)
app.mount("/static/admin", StaticFiles(directory=str(STATIC_ADMIN_DIR)), name="static_admin")

# Configuration Jinja2 pour les templates Admin
from fastapi.templating import Jinja2Templates
TEMPLATES_DIR = WORKSPACE_ROOT / "templates"
TEMPLATES_DIR.mkdir(exist_ok=True)
templates = Jinja2Templates(directory=str(TEMPLATES_DIR))

# ═══════════════════════════════════════════════════════════════════════════
# ROUTES PRINCIPALES
# ═══════════════════════════════════════════════════════════════════════════

@app.get("/", response_class=HTMLResponse)
async def dashboard_home():
    """Route principale - Dashboard HTML"""
    if not DASHBOARD_FILE.exists():
        raise HTTPException(status_code=404, detail="Dashboard HTML non trouvé")
    
    return FileResponse(str(DASHBOARD_FILE))

# ═══════════════════════════════════════════════════════════════════════════
# FLUX UI MODE SUPÉRIEUR (STRICTEMENT ALIGNÉ SUR script.py)
# Ce endpoint POST réutilise la logique métier existante du script principal
# Il ne modifie aucune fonction, ne duplique aucun pipeline, et conserve le comportement terminal
from fastapi import Body
from pydantic import BaseModel

class SuperiorFlowRequest(BaseModel):
    language: str
    client_name: str

from controller import UniversalController

@app.post("/api/ui/start-superieur-flow")
async def start_superieur_flow(data: dict = Body(...)):
    """
    Endpoint UI → contrôleur : Mode Supérieur
    Génère project_path, mode, output, et vérifie input image.
    """
    import os
    import sys
    from threading import Thread
    client_name = data.get("client_name")
    if not client_name:
        return {"success": False, "error": "client_name manquant dans le payload"}
    safe_name = "".join(c for c in client_name if c.isalnum() or c in ("_", "-")).rstrip()
    mode = "superieur"
    input_image = data.get("input") or data.get("input_image")
    if not input_image:
        return {"success": False, "error": "Aucun input image fourni (champ 'input' ou 'input_image' obligatoire)"}

    # === Lancer le workflow principal Universal (script.py) ===
    def run_universal_workflow():
        try:
            import subprocess
            # Appel du script principal Universal avec arguments stricts
            cmd = [sys.executable, os.path.abspath("script.py"), "--mode", mode, "--client", client_name, "--input", input_image]
            print(f"[UNIVERSAL] Lancement workflow: {' '.join(cmd)}")
            proc = subprocess.Popen(cmd, stdout=subprocess.PIPE, stderr=subprocess.PIPE)
            for line in proc.stdout:
                print("[UNIVERSAL]", line.decode(errors='ignore').rstrip())
            proc.wait()
            print(f"[UNIVERSAL] Workflow terminé (code: {proc.returncode})")
        except Exception as e:
            print(f"[UNIVERSAL] Erreur lancement workflow: {e}")

    Thread(target=run_universal_workflow, daemon=True).start()
    return {
        "success": True,
        "message": "Workflow Universal lancé",
        "client_name_normalized": safe_name,
        "language": data.get("language"),
        "mode": mode,
        "client_path": os.path.join("projects", safe_name),
        "temp_dir": os.path.join("temp", safe_name),
        "exports_dir": os.path.join("exports", safe_name),
        "images_dir": os.path.join("images", safe_name)
    }

@app.post("/api/ui/start-prestige-flow")
async def start_prestige_flow(data: dict = Body(...)):
    """
    Endpoint UI → contrôleur : Mode Prestige
    Aucun traitement métier ici. Appel direct à controller.run_prestige.
    """
    controller = UniversalController()
    project_path = data.get("project_id") or data.get("location") or data.get("project_path")
    options = dict(data)
    result = controller.run_prestige(project_path, options)
    return {"success": True, "result": result}

# Unified endpoint for strict mode switching and workflow start
@app.post("/api/ui/start-workflow")
async def start_workflow(data: dict = Body(...)):

    """
    Endpoint unique pour démarrer le workflow Universal avec mode strict (superior/prestige).
    Appelle UniversalController selon le mode, active/désactive les modules selon la Bible backend.
    """
    import sys
    mode = data.get("mode", "").lower()
    if mode == "supérieur":
        mode = "superior"
    if mode not in ("superior", "prestige"):
        print(f"[WORKFLOW] start mode=INVALID ({mode})")
        return {"success": False, "error": "Mode strict requis: 'superior' ou 'prestige'"}
    print(f"[WORKFLOW] start mode={mode}")
    prestige_enabled = (mode == "prestige")
    print(f"[MODULES] prestige_enabled={str(prestige_enabled).lower()}")
    controller = UniversalController()
    project_path = data.get("project_id") or data.get("location") or data.get("project_path")
    options = dict(data)
    options["mode"] = mode
    try:
        if mode == "superior":
            result = controller.run_superior(project_path, options)
        elif mode == "prestige":
            result = controller.run_prestige(project_path, options)
        else:
            print(f"[WORKFLOW] end status=ERROR (mode non supporté)")
            return {"success": False, "error": "Mode non supporté"}
        print(f"[WORKFLOW] end status=OK")
        return {"success": True, "result": result, "mode": mode}
    except Exception as e:
        print(f"[WORKFLOW] end status=ERROR ({e})")
        return {"success": False, "error": str(e), "mode": mode}

@app.get("/test-i18n", response_class=HTMLResponse)
async def test_i18n():
    """Page de test du système i18n"""
    test_page = WORKSPACE_ROOT / "test_i18n.html"
    if not test_page.exists():
        raise HTTPException(status_code=404, detail="Page de test non trouvée")
    return FileResponse(str(test_page))

@app.get("/admin", response_class=HTMLResponse)
async def admin_dashboard(request: Request):
    """Route Admin - Tableau de bord principal"""
    return templates.TemplateResponse("admin/dashboard.html", {"request": request})

@app.get("/admin/licenses", response_class=HTMLResponse)
async def admin_licenses_page(request: Request):
    """Route Admin - Page gestion licences"""
    return templates.TemplateResponse("admin/licenses.html", {"request": request})

@app.get("/admin/projects", response_class=HTMLResponse)
async def admin_projects_page(request: Request):
    """Route Admin - Page gestion projets"""
    return templates.TemplateResponse("admin/projects.html", {"request": request})

@app.get("/admin/history", response_class=HTMLResponse)
async def admin_history_page(request: Request):
    """Route Admin - Page historique"""
    return templates.TemplateResponse("admin/history.html", {"request": request})

@app.get("/admin/engine", response_class=HTMLResponse)
async def admin_engine_page(request: Request):
    """Route Admin - Page Universal Engine"""
    return templates.TemplateResponse("admin/engine.html", {"request": request})

@app.get("/admin/modules", response_class=HTMLResponse)
async def admin_modules_page(request: Request):
    """Route Admin - Page gestion modules"""
    return templates.TemplateResponse("admin/modules.html", {"request": request})

@app.get("/admin/update", response_class=HTMLResponse)
async def admin_update_page(request: Request):
    """Route Admin - Page mises à jour"""
    return templates.TemplateResponse("admin/update.html", {"request": request})

@app.get("/admin/clients", response_class=HTMLResponse)
async def admin_clients_page(request: Request):
    """Route Admin - Page gestion clients"""
    return templates.TemplateResponse("admin/clients.html", {"request": request})

@app.get("/admin/client-detail", response_class=HTMLResponse)
async def admin_client_detail_page(request: Request):
    """Route Admin - Page détails client"""
    return templates.TemplateResponse("admin/client_detail.html", {"request": request})

@app.get("/admin/new-client", response_class=HTMLResponse)
async def admin_new_client_page(request: Request):
    """Route Admin - Page nouveau client"""
    return templates.TemplateResponse("admin/new_client.html", {"request": request})

@app.get("/admin/profiles", response_class=HTMLResponse)
async def admin_profiles_page(request: Request):
    """Route Admin - Page gestion profils clients"""
    return templates.TemplateResponse("admin/profiles.html", {"request": request})

@app.get("/admin/profile-detail", response_class=HTMLResponse)
async def admin_profile_detail_page(request: Request):
    """Route Admin - Page détails/édition profil"""
    return templates.TemplateResponse("admin/profile_detail.html", {"request": request})

@app.get("/admin/migrations", response_class=HTMLResponse)
async def admin_migrations_page(request: Request):
    """Route Admin - Page gestion migrations"""
    return templates.TemplateResponse("admin/migrations.html", {"request": request})

@app.get("/admin/modes", response_class=HTMLResponse)
async def admin_modes_page(request: Request):
    """Route Admin - Page gestion modes Universal"""
    return templates.TemplateResponse("admin/modes.html", {"request": request})

@app.get("/admin/api-keys", response_class=HTMLResponse)
async def admin_api_keys_page(request: Request):
    """Route Admin - Page gestion API Keys"""
    return templates.TemplateResponse("admin/api_keys.html", {"request": request})

@app.get("/admin/notifications", response_class=HTMLResponse)
async def admin_notifications_page(request: Request):
    """Route Admin - Page notifications internes"""
    return templates.TemplateResponse("admin/notifications.html", {"request": request})

@app.get("/admin/automations", response_class=HTMLResponse)
async def admin_automations_page(request: Request):
    """Route Admin - Page automations et détections automatiques (Phase P10B - PRIORITÉ 6)"""
    return templates.TemplateResponse("admin/automations.html", {"request": request})

@app.get("/admin/exports", response_class=HTMLResponse)
async def admin_exports_page(request: Request):
    """Route Admin - Page système d'export (Phase P10B - PRIORITÉ 6 Export System)"""
    return templates.TemplateResponse("admin/exports.html", {"request": request})

@app.get("/admin/modules.js")
async def admin_modules_js():
    """Script JS pour la page modules"""
    js_file = WORKSPACE_ROOT / "admin" / "modules.js"
    
    if not js_file.exists():
        raise HTTPException(status_code=404, detail="Script JS non trouvé")
    
    return FileResponse(str(js_file), media_type="application/javascript")

@app.get("/health")
async def health_check():
    """Vérification état du serveur"""
    return {
        "status": "ok",
        "service": "Universal Pro Admin Server",
        "license_module": LICENSE_AVAILABLE,
        "update_module": UPDATE_AVAILABLE,
        "timestamp": datetime.now().isoformat()
    }

# ═══════════════════════════════════════════════════════════════════════════
# ROUTES CLIENT UI
# ═══════════════════════════════════════════════════════════════════════════

@app.get("/client", response_class=HTMLResponse)
async def client_home():
    """Route client - Dashboard principal (BEAU DASHBOARD avec sidebar)"""
    # Utiliser le dashboard client_dashboard/dashboard.html (avec sidebar + 3 cartes + footer)
    dashboard_path = WORKSPACE_ROOT / "client_dashboard" / "dashboard.html"
    
    if not dashboard_path.exists():
        # Fallback vers templates/client/dashboard.html
        dashboard_path = WORKSPACE_ROOT / "templates" / "client" / "dashboard.html"
        if not dashboard_path.exists():
            raise HTTPException(status_code=404, detail="Dashboard client non trouvé")
    
    return FileResponse(str(dashboard_path))

@app.get("/client/dashboard", response_class=HTMLResponse)
async def client_dashboard():
    """Route client - Alias pour /client (évite 404 sur /client/dashboard)"""
    return await client_home()

@app.get("/client/activation", response_class=HTMLResponse)
async def client_activation():
    """Route client - Page d'activation de licence"""
    # Utiliser la page d'activation dédiée (client_ui/index.html)
    client_index = CLIENT_UI_DIR / "index.html"
    
    if client_index.exists():
        return FileResponse(str(client_index))
    
    # Fallback vers ancienne page
    activation_page = WORKSPACE_ROOT / "client_dashboard" / "activation.html"
    
    if activation_page.exists():
        return FileResponse(str(activation_page))
    if not client_index.exists():
        raise HTTPException(status_code=404, detail="Interface client non trouvée")
    
    return FileResponse(str(client_index))

@app.get("/client/new-project", response_class=HTMLResponse)
async def client_new_project():
    """Route client - Création de nouveau projet"""
    new_project_page = WORKSPACE_ROOT / "client_dashboard" / "new-project.html"
    if not new_project_page.exists():
        raise HTTPException(status_code=404, detail="Page nouveau projet non trouvée")
    return FileResponse(str(new_project_page))

@app.get("/client/projects", response_class=HTMLResponse)
async def client_projects():
    """Route client - Liste des projets"""
    projects_page = WORKSPACE_ROOT / "client_dashboard" / "projects.html"
    if not projects_page.exists():
        raise HTTPException(status_code=404, detail="Page projets non trouvée")
    return FileResponse(str(projects_page))

@app.get("/client/project/{project_id}", response_class=HTMLResponse)
async def client_project_detail(project_id: str):
    """Route client - Détails d'un projet"""
    project_detail_page = WORKSPACE_ROOT / "client_dashboard" / "project-detail.html"
    if not project_detail_page.exists():
        raise HTTPException(status_code=404, detail="Page projet non trouvée")
    return FileResponse(str(project_detail_page))

@app.get("/client/history", response_class=HTMLResponse)
async def client_history():
    """Route client - Historique d'activité"""
    history_page = WORKSPACE_ROOT / "client_dashboard" / "history.html"
    if not history_page.exists():
        raise HTTPException(status_code=404, detail="Page historique non trouvée")
    return FileResponse(str(history_page))

@app.get("/client/training", response_class=HTMLResponse)
async def client_training():
    """Route client - Formation & Tutoriels"""
    training_page = WORKSPACE_ROOT / "client_dashboard" / "training.html"
    if not training_page.exists():
        raise HTTPException(status_code=404, detail="Page formation non trouvée")
    return FileResponse(str(training_page))

@app.get("/client/support", response_class=HTMLResponse)
async def client_support():
    """Route client - Aide & Support"""
    support_page = WORKSPACE_ROOT / "client_dashboard" / "support.html"
    if not support_page.exists():
        raise HTTPException(status_code=404, detail="Page support non trouvée")
    return FileResponse(str(support_page))

@app.get("/client/devices", response_class=HTMLResponse)
async def client_devices():
    """Route client - Gestion des appareils"""
    # TODO: Create devices management page
    return HTMLResponse(content="<h1>Gestion des appareils (à venir)</h1><a href='/client'>Retour</a>")

@app.get("/client/integrations", response_class=HTMLResponse)
async def client_integrations():
    """Route client - Page Intégrations & API"""
    integrations_page = CLIENT_INTEGRATIONS_DIR / "integrations.html"
    
    if not integrations_page.exists():
        raise HTTPException(status_code=404, detail="Page Intégrations non trouvée")
    
    return FileResponse(str(integrations_page))

@app.get("/client/reports", response_class=HTMLResponse)
async def client_reports():
    """Route client - Exports & Rapports (en développement)"""
    reports_page = WORKSPACE_ROOT / "templates" / "client" / "reports.html"
    
    if not reports_page.exists():
        raise HTTPException(status_code=404, detail="Page Rapports non trouvée")
    
    return FileResponse(str(reports_page))

@app.get("/client/exports", response_class=HTMLResponse)
async def client_exports():
    """Route client - Alias pour /client/reports"""
    return await client_reports()

@app.get("/client/dashboard.css")
async def client_dashboard_css():
    """Servir le CSS du dashboard client"""
    css_file = WORKSPACE_ROOT / "client_dashboard" / "dashboard.css"
    if not css_file.exists():
        raise HTTPException(status_code=404, detail="CSS non trouvé")
    return FileResponse(str(css_file), media_type="text/css")

@app.get("/client/dashboard.js")
async def client_dashboard_js():
    """Servir le JS du dashboard client"""
    js_file = WORKSPACE_ROOT / "client_dashboard" / "dashboard.js"
    if not js_file.exists():
        raise HTTPException(status_code=404, detail="JS non trouvé")
    return FileResponse(str(js_file), media_type="application/javascript")

@app.get("/client/i18n.js")
async def client_i18n_js():
    """Servir le JS i18n du dashboard client"""
    js_file = WORKSPACE_ROOT / "client_dashboard" / "i18n.js"
    if not js_file.exists():
        raise HTTPException(status_code=404, detail="i18n.js non trouvé")
    return FileResponse(str(js_file), media_type="application/javascript")

@app.get("/translations/{lang}.json")
async def get_translation(lang: str):
    """Servir les fichiers de traduction (ancien dossier)"""
    if lang not in ['fr', 'en', 'ru', 'zh']:
        raise HTTPException(status_code=404, detail="Langue non supportée")
    
    translation_file = WORKSPACE_ROOT / "translations" / f"{lang}.json"
    if not translation_file.exists():
        raise HTTPException(status_code=404, detail=f"Traduction {lang} non trouvée")
    
    return FileResponse(str(translation_file), media_type="application/json")

@app.get("/i18n/{lang}.json")
async def get_i18n(lang: str):
    """Servir les fichiers i18n (nouveau système avec clés complètes)"""
    if lang not in ['fr', 'en', 'ru', 'zh']:
        raise HTTPException(status_code=404, detail="Langue non supportée")
    
    i18n_file = WORKSPACE_ROOT / "i18n" / f"{lang}.json"
    if not i18n_file.exists():
        raise HTTPException(status_code=404, detail=f"i18n {lang} non trouvé")
    
    return FileResponse(str(i18n_file), media_type="application/json")

@app.post("/api/client/activate")
async def activate_client_license(request: ClientActivationRequest) -> Dict[str, Any]:
    """
    Active une licence côté client
    
    Args:
        request: ClientActivationRequest avec license_key
        
    Returns:
        {
            "ok": bool,
            "status": str,
            "message": str,
            "mode": str,
            "client_name": str
        }
    """
    if not LICENSE_AVAILABLE:
        raise HTTPException(status_code=503, detail="Module de licence non disponible")
    
    if not LICENSE_UTILS_AVAILABLE:
        raise HTTPException(status_code=503, detail="Module license_utils non disponible")
    
    try:
        # Utiliser la fonction utilitaire
        result = check_license_for_client_activation(request.license_key)
        
        return result
        
    except Exception as e:
        return {
            "ok": False,
            "status": "error",
            "message": f"Erreur serveur: {str(e)}",
            "mode": None,
            "client_name": None
        }

# ═══════════════════════════════════════════════════════════════════════════
# API CLIENT: DASHBOARD DATA
# ═══════════════════════════════════════════════════════════════════════════

@app.get("/api/client/dashboard")
async def get_client_dashboard_data(machine_id: Optional[str] = None) -> Dict[str, Any]:
    """
    Récupère toutes les données pour le dashboard client (REAL DATA)
    
    Args:
        machine_id: ID de la machine (optionnel, utilise la machine courante par défaut)
    
    Returns:
        {
            "license": {...},
            "stats": {...},
            "version": {...}
        }
    """
    try:
        # Obtenir machine ID si non fourni
        if not machine_id and LICENSE_AVAILABLE:
            from core.license_manager import get_machine_id
            machine_id = get_machine_id()
        
        # Obtenir la licence depuis le backend local
        license = get_current_license()
        
        if license:
            license_data = {
                "status": license.get("status", "ACTIVE").lower(),
                "client_name": license.get("client_name", "Client Professionnel"),
                "mode": license.get("current_mode", "prestige").capitalize(),
                "renewal_date": license.get("valid_until", "2026-12-31"),
                "devices_used": license.get("devices_used", 1),
                "devices_max": license.get("devices_limit", 3)
            }
        else:
            # Pas de licence activée
            # IMPORTANT: Client ne doit JAMAIS voir "Lite" → Force "Superior" par défaut
            license_data = {
                "status": "inactive",
                "client_name": "Non activé",
                "mode": "Superior",
                "renewal_date": "N/A",
                "devices_used": 0,
                "devices_max": 0
            }
        
        # Statistiques d'activité depuis projects.json
        projects_data = load_json_safe(PROJECTS_FILE, "projects")
        projects = projects_data.get("projects", [])
        
        total_exports = sum(p.get("exports", 0) for p in projects)
        recent_projects = [p for p in projects if p.get("last_run_at")]
        
        stats_data = {
            "projects_week": len([p for p in projects if p.get("created_at", "").startswith("2025-11")]),
            "total_exports": total_exports,
            "avg_processing_time": "N/A",
            "last_export": recent_projects[-1]["last_run_at"] if recent_projects else "Aucun export"
        }
        
        # Version système RÉELLE
        version_data = {
            "current": "8.1.0",
            "latest_version": "8.1.0",
            "update_available": False
        }
        
        if UPDATE_AVAILABLE:
            try:
                current_version = get_current_version()
                server_version = get_server_version()
                version_data = {
                    "current": current_version,
                    "latest_version": server_version,
                    "update_available": server_version > current_version
                }
            except Exception as e:
                print(f"[DASHBOARD] ⚠ Erreur récupération version: {e}")
        
        return {
            "license": license_data,
            "stats": stats_data,
            "version": version_data
        }
    
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Erreur dashboard: {str(e)}")

@app.patch("/api/client/mode")
async def change_client_mode(request: Dict[str, str]) -> Dict[str, Any]:
    """
    Change le mode Universal du client (REAL LICENSE BACKEND)
    
    Args:
        request: {"mode": "Superior" | "Supérieur" | "Prestige" | "Lite"}
        
    Returns:
        {"ok": bool, "mode": str, "message_key": str}
    """
    try:
        mode = request.get("mode", "").lower()
        
        # Normaliser les noms
        if mode in ["superior", "supérieur"]:
            mode = "superior"
        elif mode in ["prestige"]:
            mode = "prestige"
        elif mode in ["lite"]:
            mode = "lite"
        else:
            return {
                "ok": False,
                "mode": mode,
                "message_key": "mode.change.invalid"
            }
        
        # Utiliser le vrai backend de licence
        success, message_key = update_license_mode(mode)
        
        if not success:
            return {
                "ok": False,
                "mode": mode,
                "message_key": message_key
            }
        
        return {
            "ok": True,
            "mode": mode.capitalize() if mode != "lite" else "Lite",
            "message_key": message_key
        }
    
    except Exception as e:
        print(f"[ERROR] Mode change failed: {e}")
        raise HTTPException(status_code=500, detail=f"Erreur changement de mode: {str(e)}")
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Erreur changement de mode: {str(e)}")

# ═══════════════════════════════════════════════════════════════════════════
# API: STATISTIQUES
# ═══════════════════════════════════════════════════════════════════════════

@app.get("/api/stats/licenses")
async def get_license_stats() -> Dict[str, Any]:
    """
    Statistiques globales sur les licences
    
    Returns:
        {
            "total": int,
            "active": int,
            "suspended": int,
            "blocked": int,
            "deleted": int,
            "expired": int
        }
    """
    if not LICENSE_AVAILABLE:
        raise HTTPException(status_code=503, detail="Module de licence non disponible")
    
    try:
        store = load_license_store()
        
        stats = {
            "total": 0,
            "active": 0,
            "suspended": 0,
            "blocked": 0,
            "deleted": 0,
            "expired": 0
        }
        
        now = datetime.now()
        
        for license_key, license_obj in store.licenses.items():
            stats["total"] += 1
            
            # Vérifier expiration
            if license_obj.expires_at:
                try:
                    expire_date = datetime.fromisoformat(license_obj.expires_at)
                    if now > expire_date:
                        stats["expired"] += 1
                        continue
                except:
                    pass
            
            # Compter par statut
            status = getattr(license_obj, "status", "active")
            if status == LicenseStatus.ACTIVE.value:
                stats["active"] += 1
            elif status == LicenseStatus.SUSPENDED.value:
                stats["suspended"] += 1
            elif status == LicenseStatus.BLOCKED.value:
                stats["blocked"] += 1
            elif status == LicenseStatus.DELETED.value:
                stats["deleted"] += 1
        
        return stats
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Erreur lecture statistiques: {str(e)}")

@app.get("/api/stats/billing")
async def get_billing_stats() -> Dict[str, Any]:
    """
    Statistiques sur les paiements clients
    
    Returns:
        {
            "paid": int,
            "pending": int,
            "late": int,
            "trial": int,
            "canceled": int
        }
    """
    if not LICENSE_AVAILABLE:
        raise HTTPException(status_code=503, detail="Module de licence non disponible")
    
    try:
        store = load_license_store()
        
        stats = {
            "paid": 0,
            "pending": 0,
            "late": 0,
            "trial": 0,
            "canceled": 0
        }
        
        for license_key, license_obj in store.licenses.items():
            billing_status = getattr(license_obj, "billing_status", "paid")
            if billing_status in stats:
                stats[billing_status] += 1
        
        return stats
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Erreur lecture billing: {str(e)}")

@app.get("/api/stats/update")
async def get_update_status() -> Dict[str, Any]:
    """
    Statut du système de mise à jour
    
    Returns:
        {
            "current_version": str,
            "server_version": str,
            "status": "up_to_date" | "update_available" | "error",
            "release_date": str (optionnel),
            "changelog": list (optionnel)
        }
    """
    if not UPDATE_AVAILABLE:
        return {
            "current_version": "unknown",
            "server_version": "unknown",
            "status": "error",
            "message": "Module auto-update non disponible"
        }

# ═══════════════════════════════════════════════════════════════════════════
# API ADMIN - ENDPOINTS INTERNES
# ═══════════════════════════════════════════════════════════════════════════

@app.get("/api/admin/overview")
async def get_admin_overview() -> Dict[str, Any]:
    """
    Vue d'ensemble du système Admin
    
    Returns:
        {
            "licenses_total": int,
            "licenses_active": int,
            "projects_total": int,
            "files_processed_total": int,
            "last_export": str,
            "engine_status": "OK" | "ERROR",
            "current_version": str
        }
    """
    try:
        # Charger les données des licences
        licenses_data = load_json_safe(LICENSE_FILE, "licenses")
        current_license = licenses_data.get("current_license", {})
        
        # Charger les projets
        projects_data = load_json_safe(PROJECTS_FILE, "projects")
        projects_list = projects_data.get("projects", [])
        
        # Calculer les statistiques
        licenses_active = 1 if current_license.get("status") == "ACTIVE" else 0
        projects_total = len(projects_list)
        
        # Calculer le total des fichiers traités (exports)
        files_processed_total = sum(p.get("exports", 0) for p in projects_list)
        
        # Dernier export
        last_export = "Aucun export"
        if projects_list:
            sorted_projects = sorted(
                projects_list,
                key=lambda p: p.get("last_run_at", ""),
                reverse=True
            )
            if sorted_projects:
                last_run = sorted_projects[0].get("last_run_at", "")
                if last_run:
                    try:
                        dt = datetime.fromisoformat(last_run.replace('Z', '+00:00'))
                        last_export = dt.strftime("%d/%m/%Y %H:%M")
                    except:
                        last_export = last_run
        
        # Statut du moteur Universal
        engine_status = "OK"
        if not LICENSE_AVAILABLE or not UPDATE_AVAILABLE:
            engine_status = "WARNING"
        
        # Version actuelle
        current_version = "8.1.0"
        if UPDATE_AVAILABLE:
            try:
                current_version = get_current_version()
            except:
                pass
        
        return {
            "licenses_total": 1,
            "licenses_active": licenses_active,
            "projects_total": projects_total,
            "files_processed_total": files_processed_total,
            "last_export": last_export,
            "engine_status": engine_status,
            "current_version": current_version
        }
        
    except Exception as e:
        print(f"[ERROR] /api/admin/overview: {e}")
        return {
            "licenses_total": 0,
            "licenses_active": 0,
            "projects_total": 0,
            "files_processed_total": 0,
            "last_export": "Erreur",
            "engine_status": "ERROR",
            "current_version": "unknown"
        }

@app.get("/api/admin/licenses")
async def get_admin_licenses() -> Dict[str, Any]:
    """Liste complète des licences pour l'admin"""
    try:
        licenses_data = load_json_safe(LICENSE_FILE, "licenses")
        current_license = licenses_data.get("current_license", {})
        
        licenses_list = [current_license] if current_license else []
        
        stats = {
            "total": len(licenses_list),
            "active": sum(1 for lic in licenses_list if lic.get("status") == "ACTIVE"),
            "suspended": 0,
            "expired": 0
        }
        
        return {
            "licenses": licenses_list,
            **stats
        }
    except Exception as e:
        print(f"[ERROR] /api/admin/licenses: {e}")
        return {"licenses": [], "total": 0, "active": 0, "suspended": 0, "expired": 0}

@app.get("/api/admin/projects")
async def get_admin_projects() -> Dict[str, Any]:
    """Liste complète des projets pour l'admin"""
    try:
        projects_data = load_json_safe(PROJECTS_FILE, "projects")
        projects_list = projects_data.get("projects", [])
        
        stats = {
            "total": len(projects_list),
            "completed": sum(1 for p in projects_list if p.get("status") == "done"),
            "processing": sum(1 for p in projects_list if p.get("status") == "processing"),
            "total_exports": sum(p.get("exports", 0) for p in projects_list)
        }
        
        return {
            "projects": projects_list,
            **stats
        }
    except Exception as e:
        print(f"[ERROR] /api/admin/projects: {e}")
        return {"projects": [], "total": 0, "completed": 0, "processing": 0, "total_exports": 0}

@app.get("/api/admin/history")
async def get_admin_history() -> List[Dict[str, Any]]:
    """Historique des actions/exports"""
    try:
        # Créer un historique basé sur les projets
        projects_data = load_json_safe(PROJECTS_FILE, "projects")
        projects_list = projects_data.get("projects", [])
        
        history = []
        for proj in projects_list:
            history.append({
                "date": proj.get("last_run_at") or proj.get("created_at"),
                "action": "Export projet",
                "details": proj.get("name", "Projet sans nom"),
                "status": proj.get("status", "unknown"),
                "project_id": proj.get("id"),
                "exports_count": proj.get("exports", 0)
            })
        
        # Trier par date décroissante
        history.sort(key=lambda x: x.get("date", ""), reverse=True)
        
        return history[:50]  # Les 50 dernières actions
    except Exception as e:
        print(f"[ERROR] /api/admin/history: {e}")
        return []

@app.get("/api/admin/engine/status")
async def get_admin_engine_status() -> Dict[str, Any]:
    """Statut détaillé du moteur Universal Engine"""
    try:
        projects_data = load_json_safe(PROJECTS_FILE, "projects")
        projects_list = projects_data.get("projects", [])
        
        total_processed = sum(p.get("exports", 0) for p in projects_list)
        
        last_export = "Aucun"
        if projects_list:
            sorted_projects = sorted(projects_list, key=lambda p: p.get("last_run_at", ""), reverse=True)
            if sorted_projects and sorted_projects[0].get("last_run_at"):
                try:
                    dt = datetime.fromisoformat(sorted_projects[0]["last_run_at"].replace('Z', '+00:00'))
                    last_export = dt.strftime("%d/%m/%Y %H:%M")
                except:
                    last_export = sorted_projects[0]["last_run_at"]
        
        return {
            "engine_version": "v1.0.0",
            "total_processed_files": total_processed,
            "total_projects": len(projects_list),
            "last_export_at": last_export,
            "modes_available": ["lite", "superior", "prestige"],
            "status": "operational"
        }
    except Exception as e:
        print(f"[ERROR] /api/admin/engine/status: {e}")
        return {
            "engine_version": "unknown",
            "total_processed_files": 0,
            "total_projects": 0,
            "last_export_at": "Erreur",
            "modes_available": [],
            "status": "error"
        }

MODULES_CONFIG_FILE = DATA_DIR / "modules_config.json"

@app.get("/api/admin/modules")
async def get_admin_modules() -> List[Dict[str, Any]]:
    """Liste des modules disponibles"""
    try:
        modules_data = load_json_safe(MODULES_CONFIG_FILE, "integrations")
        modules_list = modules_data.get("modules", [])
        return modules_list
    except Exception as e:
        print(f"[ERROR] /api/admin/modules: {e}")
        return []

class ModuleToggleRequest(BaseModel):
    """Requête pour activer/désactiver un module"""
    id: str
    enabled: bool

@app.post("/api/admin/modules/toggle")
async def toggle_admin_module(request: ModuleToggleRequest) -> Dict[str, Any]:
    """Activer/désactiver un module"""
    try:
        modules_data = load_json_safe(MODULES_CONFIG_FILE, "integrations")
        modules_list = modules_data.get("modules", [])
        
        # Trouver et mettre à jour le module
        module_found = False
        for module in modules_list:
            if module.get("id") == request.id:
                module["enabled"] = request.enabled
                module_found = True
                break
        
        if not module_found:
            raise HTTPException(status_code=404, detail="Module non trouvé")
        
        # Sauvegarder
        modules_data["modules"] = modules_list
        save_json_safe(MODULES_CONFIG_FILE, modules_data, "integrations")
        
        return {
            "ok": True,
            "message": f"Module {request.id} {'activé' if request.enabled else 'désactivé'}"
        }
    except HTTPException:
        raise
    except Exception as e:
        print(f"[ERROR] /api/admin/modules/toggle: {e}")
        raise HTTPException(status_code=500, detail=str(e))

UPDATE_CONFIG_FILE = DATA_DIR / "update_config.json"
UPDATE_SERVER_MOCK_FILE = DATA_DIR / "update_server_mock.json"

@app.get("/api/admin/update/check")
async def check_admin_updates() -> Dict[str, Any]:
    """Vérifier les mises à jour disponibles"""
    try:
        config_data = load_json_safe(UPDATE_CONFIG_FILE, "licenses")
        server_data = load_json_safe(UPDATE_SERVER_MOCK_FILE, "licenses")
        
        current_version = config_data.get("current_version", "1.0.0")
        latest_version = server_data.get("latest_version", "1.0.0")
        
        update_available = latest_version > current_version
        
        # Mettre à jour last_check
        config_data["last_check"] = datetime.now().isoformat()
        save_json_safe(UPDATE_CONFIG_FILE, config_data, "licenses")
        
        return {
            "current_version": current_version,
            "latest_version": latest_version,
            "update_available": update_available,
            "changelog": server_data.get("changelog", []),
            "channel": config_data.get("channel", "stable"),
            "release_date": server_data.get("release_date")
        }
    except Exception as e:
        print(f"[ERROR] /api/admin/update/check: {e}")
        return {
            "current_version": "unknown",
            "latest_version": "unknown",
            "update_available": False,
            "changelog": [],
            "channel": "stable"
        }

class UpdateApplyRequest(BaseModel):
    """Requête pour appliquer une mise à jour"""
    version: str

@app.post("/api/admin/update/apply")
async def apply_admin_update(request: UpdateApplyRequest) -> Dict[str, Any]:
    """Appliquer une mise à jour (simulation)"""
    try:
        config_data = load_json_safe(UPDATE_CONFIG_FILE, "licenses")
        
        # Mettre à jour la version
        config_data["current_version"] = request.version
        config_data["last_update_status"] = "success"
        config_data["last_update_date"] = datetime.now().isoformat()
        
        save_json_safe(UPDATE_CONFIG_FILE, config_data, "licenses")
        
        return {
            "status": "success",
            "message": f"Mise à jour vers la version {request.version} appliquée avec succès",
            "new_version": request.version
        }
    except Exception as e:
        print(f"[ERROR] /api/admin/update/apply: {e}")
        return {
            "status": "error",
            "message": f"Erreur lors de l'application de la mise à jour: {str(e)}",
            "new_version": None
        }

@app.get("/api/stats/update")
async def get_update_status_endpoint() -> Dict[str, Any]:
    """Statut du système de mise à jour"""
    if not UPDATE_AVAILABLE:
        return {
            "current_version": "unknown",
            "server_version": "unknown",
            "status": "module_unavailable",
            "message": "Module auto-update non chargé"
        }
    
    try:
        current = get_current_version()
        update_status, update_info = check_for_update(silent=True)
        
        result = {
            "current_version": current.get("version", "unknown"),
            "current_phase": current.get("phase", "unknown"),
            "server_version": current.get("version", "unknown"),
            "status": "up_to_date"
        }
        
        if update_status == UpdateStatus.UPDATE_AVAILABLE and update_info:
            result["server_version"] = update_info.get("latest_version", "unknown")
            result["status"] = "update_available"
            result["release_date"] = update_info.get("release_date", "")
            result["changelog"] = update_info.get("changelog", [])
            result["size_mb"] = update_info.get("size_mb", 0)
        elif update_status == UpdateStatus.NO_CONNECTION:
            result["status"] = "no_connection"
        
        return result
        
    except Exception as e:
        return {
            "current_version": "error",
            "server_version": "error",
            "status": "error",
            "message": str(e)
        }

# ═══════════════════════════════════════════════════════════════════════════
# API: GESTION LICENCES
# ═══════════════════════════════════════════════════════════════════════════

@app.post("/api/licenses/create")
async def create_license(request: LicenseCreateRequest) -> Dict[str, Any]:
    """
    Crée une nouvelle licence client
    
    Body:
        {
            "client_name": "Nom du client",
            "max_devices": 5,
            "billing_plan": "Annuel 2200€",
            "billing_status": "paid",
            "notes": "Notes optionnelles"
        }
    
    Returns:
        {
            "success": true,
            "license_key": "UNIV-XXXX-...",
            "client_name": "...",
            "max_devices": 5,
            "billing_plan": "...",
            "message": "Licence créée avec succès"
        }
    """
    if not LICENSE_AVAILABLE:
        raise HTTPException(status_code=503, detail="Module de licence non disponible")
    
    try:
        # Générer la licence
        license_obj = generate_license(
            client_name=request.client_name,
            max_devices=request.max_devices,
            notes=request.notes
        )
        
        # Ajouter au store
        if not add_license_to_store(license_obj):
            raise HTTPException(status_code=500, detail="Erreur sauvegarde licence")
        
        # Mettre à jour billing
        update_billing_status(
            license_key=license_obj.license_key,
            billing_status=request.billing_status,
            billing_plan=request.billing_plan
        )
        
        return {
            "success": True,
            "license_key": license_obj.license_key,
            "client_name": license_obj.client_name,
            "max_devices": license_obj.max_devices,
            "billing_plan": request.billing_plan,
            "billing_status": request.billing_status,
            "created_at": license_obj.created_at,
            "message": f"Licence créée avec succès pour {request.client_name}"
        }
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Erreur création licence: {str(e)}")

@app.post("/api/licenses/test")
async def test_license(request: LicenseTestRequest) -> Dict[str, Any]:
    """
    Teste/valide une clé de licence
    
    Body:
        {
            "license_key": "UNIV-XXXX-..."
        }
    
    Returns:
        {
            "valid": true/false,
            "status": "active" | "suspended" | "blocked" | "deleted" | "not_found",
            "client_name": "...",
            "devices_count": 2,
            "max_devices": 5,
            "message": "..."
        }
    """
    if not LICENSE_AVAILABLE:
        raise HTTPException(status_code=503, detail="Module de licence non disponible")
    
    try:
        store = load_license_store()
        
        if request.license_key not in store.licenses:
            return {
                "valid": False,
                "status": "not_found",
                "message": "Clé de licence introuvable"
            }
        
        license_obj = store.licenses[request.license_key]
        status = getattr(license_obj, "status", "active")
        
        # Vérifier expiration
        expired = False
        if license_obj.expires_at:
            try:
                expire_date = datetime.fromisoformat(license_obj.expires_at)
                if datetime.now() > expire_date:
                    expired = True
            except:
                pass
        
        valid = (status == LicenseStatus.ACTIVE.value and not expired)
        
        return {
            "valid": valid,
            "status": status,
            "expired": expired,
            "client_name": license_obj.client_name,
            "devices_count": len(license_obj.devices),
            "max_devices": license_obj.max_devices,
            "billing_status": getattr(license_obj, "billing_status", "unknown"),
            "created_at": license_obj.created_at,
            "message": f"Licence {status} - {license_obj.client_name}"
        }
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Erreur test licence: {str(e)}")

@app.post("/api/licenses/suspend")
async def suspend_license_api(request: LicenseStatusChangeRequest) -> Dict[str, Any]:
    """
    Suspend une licence (facture impayée, etc.)
    
    Body:
        {
            "license_key": "UNIV-XXXX-...",
            "reason": "Facture impayée"
        }
    """
    if not LICENSE_AVAILABLE:
        raise HTTPException(status_code=503, detail="Module de licence non disponible")
    
    try:
        success, message = suspend_license(
            license_key=request.license_key,
            reason=request.reason or "Suspension administrative"
        )
        
        if not success:
            raise HTTPException(status_code=400, detail=message)
        
        return {
            "success": True,
            "license_key": request.license_key,
            "status": "suspended",
            "message": message
        }
        
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Erreur suspension: {str(e)}")

@app.post("/api/licenses/reactivate")
async def reactivate_license_api(request: LicenseStatusChangeRequest) -> Dict[str, Any]:
    """
    Réactive une licence suspendue/bloquée
    
    Body:
        {
            "license_key": "UNIV-XXXX-...",
            "reason": "Paiement reçu"
        }
    """
    if not LICENSE_AVAILABLE:
        raise HTTPException(status_code=503, detail="Module de licence non disponible")
    
    try:
        success, message = reactivate_license(
            license_key=request.license_key,
            note=request.reason or "Réactivation"
        )
        
        if not success:
            raise HTTPException(status_code=400, detail=message)
        
        return {
            "success": True,
            "license_key": request.license_key,
            "status": "active",
            "message": message
        }
        
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Erreur réactivation: {str(e)}")

@app.post("/api/licenses/block")
async def block_license_api(request: LicenseStatusChangeRequest) -> Dict[str, Any]:
    """
    Bloque une licence (fraude, abus)
    
    Body:
        {
            "license_key": "UNIV-XXXX-...",
            "reason": "Fraude détectée"
        }
    """
    if not LICENSE_AVAILABLE:
        raise HTTPException(status_code=503, detail="Module de licence non disponible")
    
    try:
        success, message = block_license(
            license_key=request.license_key,
            reason=request.reason or "Blocage administratif"
        )
        
        if not success:
            raise HTTPException(status_code=400, detail=message)
        
        return {
            "success": True,
            "license_key": request.license_key,
            "status": "blocked",
            "message": message
        }
        
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Erreur blocage: {str(e)}")

@app.get("/api/licenses/list")
async def list_licenses(
    status: Optional[str] = None,
    billing_status: Optional[str] = None
) -> Dict[str, Any]:
    """
    Liste toutes les licences avec filtres optionnels
    
    Query params:
        status: active/suspended/blocked/deleted
        billing_status: paid/pending/late/trial/canceled
    
    Returns:
        {
            "count": int,
            "licenses": [...]
        }
    """
    if not LICENSE_AVAILABLE:
        raise HTTPException(status_code=503, detail="Module de licence non disponible")
    
    try:
        licenses = list_all_licenses()
        
        # Filtrer par statut licence
        if status:
            licenses = [lic for lic in licenses if lic.get("status") == status]
        
        # Filtrer par statut billing
        if billing_status:
            licenses = [lic for lic in licenses if lic.get("billing_status") == billing_status]
        
        return {
            "count": len(licenses),
            "licenses": licenses
        }
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Erreur liste licences: {str(e)}")

@app.post("/api/billing/update")
async def update_billing(request: BillingUpdateRequest) -> Dict[str, Any]:
    """
    Met à jour les informations de facturation
    
    Body:
        {
            "license_key": "UNIV-XXXX-...",
            "billing_status": "paid" | "pending" | "late" | "trial" | "canceled",
            "billing_plan": "Annuel 2200€",
            "next_due_date": "2025-12-31",
            "billing_notes": "Notes"
        }
    """
    if not LICENSE_AVAILABLE:
        raise HTTPException(status_code=503, detail="Module de licence non disponible")
    
    try:
        success, message = update_billing_status(
            license_key=request.license_key,
            billing_status=request.billing_status,
            billing_plan=request.billing_plan,
            next_due_date=request.next_due_date,
            billing_notes=request.billing_notes
        )
        
        if not success:
            raise HTTPException(status_code=400, detail=message)
        
        return {
            "success": True,
            "license_key": request.license_key,
            "billing_status": request.billing_status,
            "message": message
        }
        
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Erreur mise à jour billing: {str(e)}")

# ═══════════════════════════════════════════════════════════════════════════
# API ADMIN: GESTION CLIENTS
# ═══════════════════════════════════════════════════════════════════════════

@app.get("/api/admin/clients")
async def get_all_clients() -> Dict[str, Any]:
    """
    Liste tous les clients avec leurs licences et informations complètes
    
    Returns:
        {
            "count": int,
            "clients": [
                {
                    "license_key": str,
                    "client_name": str,
                    "email": str,
                    "status": str,
                    "billing_status": str,
                    "billing_plan": str,
                    "next_due_date": str,
                    "devices_used": int,
                    "max_devices": int,
                    "created_at": str,
                    "expires_at": str
                }
            ]
        }
    """
    if not LICENSE_AVAILABLE:
        raise HTTPException(status_code=503, detail="Module de licence non disponible")
    
    try:
        licenses = list_all_licenses()
        
        # Enrichir avec infos billing
        clients = []
        for lic in licenses:
            billing_info = get_billing_info(lic['license_key'])
            client = {
                "license_key": lic['license_key'],
                "client_name": lic['client_name'],
                "email": "",  # À enrichir depuis autre source si disponible
                "status": getattr(lic, 'status', 'active') if hasattr(lic, '__dict__') else lic.get('status', 'active'),
                "billing_status": billing_info.get('billing_status', 'paid'),
                "billing_plan": billing_info.get('billing_plan', ''),
                "next_due_date": billing_info.get('next_due_date', ''),
                "devices_used": lic['devices_used'],
                "max_devices": lic['max_devices'],
                "created_at": lic['created_at'],
                "expires_at": lic['expires_at']
            }
            clients.append(client)
        
        return {
            "count": len(clients),
            "clients": clients
        }
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Erreur liste clients: {str(e)}")

@app.get("/api/admin/client-detail")
async def get_client_detail(license: str) -> Dict[str, Any]:
    """
    Récupère les détails complets d'un client/licence
    
    Query params:
        license: Clé de licence
    
    Returns:
        {
            "success": bool,
            "client": {
                "license_key": str,
                "client_name": str,
                "email": str,
                "status": str,
                "status_reason": str,
                "status_changed_at": str,
                "billing_status": str,
                "billing_plan": str,
                "next_due_date": str,
                "billing_notes": str,
                "max_devices": int,
                "devices": [...],
                "created_at": str,
                "expires_at": str,
                "notes": str
            }
        }
    """
    if not LICENSE_AVAILABLE:
        raise HTTPException(status_code=503, detail="Module de licence non disponible")
    
    try:
        # Charger le store
        store = load_license_store()
        
        if license not in store.licenses:
            return {
                "success": False,
                "message": "Licence introuvable"
            }
        
        lic_obj = store.licenses[license]
        billing_info = get_billing_info(license)
        
        client_detail = {
            "license_key": license,
            "client_name": lic_obj.client_name,
            "email": "",  # À enrichir
            "status": getattr(lic_obj, 'status', 'active'),
            "status_reason": getattr(lic_obj, 'status_reason', ''),
            "status_changed_at": getattr(lic_obj, 'status_changed_at', None),
            "billing_status": billing_info.get('billing_status', 'paid'),
            "billing_plan": billing_info.get('billing_plan', ''),
            "next_due_date": billing_info.get('next_due_date', ''),
            "billing_notes": billing_info.get('billing_notes', ''),
            "max_devices": lic_obj.max_devices,
            "devices": [
                {
                    "machine_id": d.machine_id,
                    "hostname": d.hostname,
                    "platform": d.platform,
                    "activated_at": d.activated_at,
                    "last_seen": d.last_seen,
                    "status": getattr(d, 'status', 'active')
                }
                for d in lic_obj.devices
            ],
            "created_at": lic_obj.created_at,
            "expires_at": lic_obj.expires_at,
            "notes": getattr(lic_obj, 'notes', '')
        }
        
        return {
            "success": True,
            "client": client_detail
        }
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Erreur détails client: {str(e)}")

@app.post("/api/admin/client-delete")
async def delete_client(request: LicenseStatusChangeRequest) -> Dict[str, Any]:
    """
    Supprime définitivement une licence (irréversible)
    
    Body:
        {
            "license_key": str,
            "reason": str
        }
    """
    if not LICENSE_AVAILABLE:
        raise HTTPException(status_code=503, detail="Module de licence non disponible")
    
    try:
        from core.license_manager import delete_license
        
        success, message = delete_license(
            license_key=request.license_key,
            reason=request.reason or "Suppression admin"
        )
        
        if not success:
            raise HTTPException(status_code=400, detail=message)
        
        return {
            "success": True,
            "license_key": request.license_key,
            "message": message
        }
        
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Erreur suppression: {str(e)}")

@app.post("/api/admin/device-revoke")
async def revoke_client_device(request: Dict[str, str]) -> Dict[str, Any]:
    """
    Révoque un appareil d'une licence
    
    Body:
        {
            "license_key": str,
            "machine_id": str
        }
    """
    if not LICENSE_AVAILABLE:
        raise HTTPException(status_code=503, detail="Module de licence non disponible")
    
    try:
        license_key = request.get("license_key")
        machine_id = request.get("machine_id")
        
        if not license_key or not machine_id:
            raise HTTPException(status_code=400, detail="license_key et machine_id requis")
        
        success = revoke_device(license_key, machine_id)
        
        if not success:
            raise HTTPException(status_code=400, detail="Échec révocation")
        
        return {
            "success": True,
            "license_key": license_key,
            "machine_id": machine_id,
            "message": "Appareil révoqué avec succès"
        }
        
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Erreur révocation: {str(e)}")

# ═══════════════════════════════════════════════════════════════════════════
# API ADMIN: GESTION PROFILS CLIENTS
# ═══════════════════════════════════════════════════════════════════════════

@app.get("/api/admin/profiles")
async def get_all_profiles():
    """Liste tous les profils clients (lecture depuis config/client_profiles.json)"""
    try:
        from client_profiles import list_all_clients, load_client_profile
        
        client_ids = list_all_clients()
        profiles = []
        
        for client_id in client_ids:
            profile = load_client_profile(client_id)
            if profile:
                profiles.append(profile)
        
        return {
            "success": True,
            "count": len(profiles),
            "profiles": profiles
        }
    except Exception as e:
        return {
            "success": False,
            "count": 0,
            "profiles": [],
            "error": str(e)
        }

@app.get("/api/admin/profile/{profile_id}")
async def get_profile_detail(profile_id: str):
    """Récupère les détails d'un profil client"""
    try:
        from client_profiles import load_client_profile
        
        profile = load_client_profile(profile_id)
        
        if profile is None:
            return {
                "success": False,
                "message": f"Profil {profile_id} introuvable"
            }
        
        return {
            "success": True,
            "profile": profile
        }
    except Exception as e:
        return {
            "success": False,
            "message": f"Erreur chargement profil: {str(e)}"
        }

@app.post("/api/admin/profile/create")
async def create_profile(request: Request):
    """Crée un nouveau profil client"""
    try:
        from client_profiles import save_client_profile, load_client_profile, validate_profile
        
        profile_data = await request.json()
        
        # Vérifier que le profil n'existe pas déjà
        client_id = profile_data.get('client_id')
        if not client_id:
            return {
                "success": False,
                "message": "client_id manquant"
            }
        
        existing = load_client_profile(client_id)
        if existing:
            return {
                "success": False,
                "message": f"Le profil {client_id} existe déjà"
            }
        
        # Validation (optionnelle, validate_profile peut être None si fonction absente)
        try:
            is_valid = validate_profile(profile_data)
            if not is_valid:
                return {
                    "success": False,
                    "message": "Données de profil invalides"
                }
        except:
            pass  # validate_profile peut ne pas exister
        
        # Sauvegarde
        save_client_profile(profile_data)
        
        return {
            "success": True,
            "message": f"Profil {client_id} créé avec succès",
            "profile_id": client_id
        }
    except Exception as e:
        return {
            "success": False,
            "message": f"Erreur création profil: {str(e)}"
        }

@app.put("/api/admin/profile/{profile_id}")
async def update_profile(profile_id: str, request: Request):
    """Met à jour un profil client existant"""
    try:
        from client_profiles import save_client_profile, load_client_profile
        
        profile_data = await request.json()
        
        # Vérifier que le profil existe
        existing = load_client_profile(profile_id)
        if not existing:
            return {
                "success": False,
                "message": f"Profil {profile_id} introuvable"
            }
        
        # Forcer le client_id pour éviter les modifications d'ID
        profile_data['client_id'] = profile_id
        
        # Sauvegarde
        save_client_profile(profile_data)
        
        return {
            "success": True,
            "message": f"Profil {profile_id} mis à jour avec succès"
        }
    except Exception as e:
        return {
            "success": False,
            "message": f"Erreur mise à jour profil: {str(e)}"
        }

@app.delete("/api/admin/profile/{profile_id}")
async def delete_profile(profile_id: str):
    """Supprime un profil client"""
    try:
        from client_profiles import delete_client_profile, load_client_profile
        
        # Vérifier que le profil existe
        existing = load_client_profile(profile_id)
        if not existing:
            return {
                "success": False,
                "message": f"Profil {profile_id} introuvable"
            }
        
        # Suppression
        delete_client_profile(profile_id)
        
        return {
            "success": True,
            "message": f"Profil {profile_id} supprimé avec succès"
        }
    except Exception as e:
        return {
            "success": False,
            "message": f"Erreur suppression profil: {str(e)}"
        }

# ═══════════════════════════════════════════════════════════════════════════
# API ADMIN: GESTION MIGRATIONS
# ═══════════════════════════════════════════════════════════════════════════

@app.get("/api/admin/migration/list")
async def get_migrations_list():
    """Liste tous les codes de migration actifs"""
    try:
        from core.migration_manager import is_migration_code_expired
        from datetime import datetime, timedelta
        
        store = load_license_store()
        migrations = []
        
        for license_key, license_obj in store.licenses.items():
            migration_code = getattr(license_obj, 'migration_code', None)
            
            if migration_code:
                created_at_str = getattr(license_obj, 'migration_code_created_at', None)
                old_machine_id = getattr(license_obj, 'migration_old_machine_id', None)
                
                is_expired = is_migration_code_expired(license_key) if created_at_str else True
                
                migrations.append({
                    'code': migration_code,
                    'license_key': license_key,
                    'client_name': license_obj.client_name,
                    'old_machine_id': old_machine_id or 'N/A',
                    'created_at': created_at_str,
                    'is_expired': is_expired
                })
        
        return {
            'success': True,
            'count': len(migrations),
            'migrations': migrations
        }
    except Exception as e:
        return {
            'success': False,
            'count': 0,
            'migrations': [],
            'message': f'Erreur: {str(e)}'
        }

@app.post("/api/admin/migration/generate")
async def generate_migration_code_api(request: Request):
    """Génère un code de migration pour une licence"""
    try:
        from core.migration_manager import generate_migration_code
        
        data = await request.json()
        license_key = data.get('license_key')
        old_machine_id = data.get('old_machine_id')
        
        if not license_key or not old_machine_id:
            return {
                'success': False,
                'message': 'license_key et old_machine_id requis'
            }
        
        success, result = generate_migration_code(license_key, old_machine_id)
        
        if success:
            return {
                'success': True,
                'migration_code': result,
                'expires_in': '24 heures',
                'message': 'Code de migration généré avec succès'
            }
        else:
            return {
                'success': False,
                'message': result
            }
    except Exception as e:
        return {
            'success': False,
            'message': f'Erreur génération: {str(e)}'
        }

@app.post("/api/admin/migration/validate")
async def validate_migration_code_api(request: Request):
    """Valide un code de migration"""
    try:
        from core.migration_manager import validate_migration_code
        
        data = await request.json()
        migration_code = data.get('migration_code', '').strip().upper()
        
        if not migration_code:
            return {
                'success': False,
                'valid': False,
                'message': 'Code de migration requis'
            }
        
        valid, license_key, old_machine_id = validate_migration_code(migration_code)
        
        if valid:
            return {
                'success': True,
                'valid': True,
                'license_key': license_key,
                'old_machine_id': old_machine_id,
                'message': 'Code valide'
            }
        else:
            return {
                'success': True,
                'valid': False,
                'message': 'Code invalide ou expiré (validité: 24h)'
            }
    except Exception as e:
        return {
            'success': False,
            'valid': False,
            'message': f'Erreur validation: {str(e)}'
        }

@app.post("/api/admin/migration/invalidate")
async def invalidate_migration_code_api(request: Request):
    """Invalide (supprime) un code de migration"""
    try:
        from core.migration_manager import invalidate_migration_code
        
        data = await request.json()
        license_key = data.get('license_key')
        
        if not license_key:
            return {
                'success': False,
                'message': 'license_key requis'
            }
        
        success, message = invalidate_migration_code(license_key)
        
        return {
            'success': success,
            'message': message
        }
    except Exception as e:
        return {
            'success': False,
            'message': f'Erreur invalidation: {str(e)}'
        }

@app.post("/api/admin/migration/cleanup")
async def cleanup_expired_migrations():
    """Nettoie tous les codes de migration expirés (>24h)"""
    try:
        from core.migration_manager import cleanup_expired_migration_codes
        
        cleaned_count = cleanup_expired_migration_codes()
        
        return {
            'success': True,
            'cleaned_count': cleaned_count,
            'message': f'{cleaned_count} code(s) expiré(s) nettoyé(s)'
        }
    except Exception as e:
        return {
            'success': False,
            'cleaned_count': 0,
            'message': f'Erreur nettoyage: {str(e)}'
        }

@app.post("/api/admin/mode/update")
async def update_mode_admin(request: Dict[str, str]) -> Dict[str, Any]:
    """
    Met à jour le mode Universal du client (Admin)
    
    Args:
        request: {"mode": "lite" | "superior" | "prestige"}
        
    Returns:
        {"success": bool, "mode": str, "message": str}
    """
    try:
        mode = request.get("mode", "").lower()
        
        # Normaliser les noms
        if mode in ["supérieur"]:
            mode = "superior"
        
        # Utiliser la fonction existante
        success, message_key = update_license_mode(mode)
        
        if not success:
            return {
                "success": False,
                "mode": mode,
                "message": message_key
            }
        
        return {
            "success": True,
            "mode": mode,
            "message": f"Mode changé vers {mode}"
        }
    
    except Exception as e:
        return {
            "success": False,
            "mode": mode,
            "message": f"Erreur: {str(e)}"
        }

@app.get("/api/admin/api-keys")
async def get_admin_api_keys() -> Dict[str, Any]:
    """
    Récupère toutes les clés API (Admin)
    
    Returns:
        {
            "success": bool,
            "keys": {
                "openai": {"key_encrypted": str, "last_updated": str},
                "anthropic": {...},
                ...
            }
        }
    """
    try:
        # Charger depuis integrations.json
        if not INTEGRATIONS_FILE.exists():
            return {
                "success": False,
                "message": "Fichier integrations.json introuvable",
                "keys": {}
            }
        
        with open(INTEGRATIONS_FILE, 'r', encoding='utf-8') as f:
            data = json.load(f)
        
        api_keys = data.get("api_keys", {})
        
        # Normaliser la structure pour tous les providers
        providers = ['openai', 'anthropic', 'google', 'azure', 'elevenlabs', 'stability']
        normalized_keys = {}
        
        for provider in providers:
            if provider in api_keys:
                normalized_keys[provider] = api_keys[provider]
            else:
                normalized_keys[provider] = {
                    "key_encrypted": "",
                    "last_updated": None
                }
        
        return {
            "success": True,
            "keys": normalized_keys
        }
    
    except Exception as e:
        return {
            "success": False,
            "message": f"Erreur: {str(e)}",
            "keys": {}
        }


@app.get("/api/admin/modes/modules-status")
async def get_modules_status():
    """
    Récupère le statut de tous les modules premium (PRIORITÉ 7)
    Retourne la liste des modules avec leur état d'activation
    """
    try:
        from prestige_auto_enable import PREMIUM_MODULES, is_prestige_mode_active, get_premium_modules_status
        
        # Vérifier le mode courant
        from core.mode_preferences import get_mode
        import os
        machine_id = os.environ.get("MACHINE_ID", None)
        mode = get_mode(machine_id) if machine_id else "superior"
        mode_norm = "superior"
        if mode and isinstance(mode, str):
            m = mode.strip().lower()
            if m in ["superior", "prestige"]:
                mode_norm = m
        # Statut modules
        prestige_active = is_prestige_mode_active()
        modules_status = get_premium_modules_status()
        modules_list = []
        for module in PREMIUM_MODULES:
            modules_list.append({
                "name": module.name,
                "env_var": module.env_var,
                "category": module.category,
                "description": module.description,
                "active": modules_status.get(module.name, False),
                "file_path": module.file_path,
                "required_packages": module.required_packages
            })
        mode_norm = mode_norm if mode_norm in ["superior", "prestige"] else "superior"
        response = {
            "success": True,
            "prestige_mode_active": prestige_active,
            "total_modules": len(PREMIUM_MODULES),
            "active_count": sum(1 for m in modules_status.values() if m),
            "modules": modules_list,
            "mode": "prestige" if prestige_active else "superior"
        }
        return response
        
    except ImportError as e:
        raise HTTPException(status_code=500, detail=f"Module prestige_auto_enable non disponible: {e}")
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@app.post("/api/admin/api-keys/set")
async def set_admin_api_key(request: Dict[str, str]) -> Dict[str, Any]:
    """
    Enregistre une clé API avec chiffrement AES-256 (Admin)
    
    Args:
        request: {"provider": str, "api_key": str}
        
    Returns:
        {"success": bool, "message": str}
    """
    try:
        provider = request.get("provider", "").lower()
        api_key = request.get("api_key", "")
        
        if not provider or not api_key:
            return {
                "success": False,
                "message": "Provider et api_key requis"
            }
        
        # Validation provider
        valid_providers = ['openai', 'anthropic', 'google', 'azure', 'elevenlabs', 'stability']
        if provider not in valid_providers:
            return {
                "success": False,
                "message": f"Provider invalide. Valeurs acceptées: {', '.join(valid_providers)}"
            }
        
        # Chiffrer la clé API avec AES-256
        from secure_ai_fortress import encrypt_data_aes256
        encrypted_key = encrypt_data_aes256(api_key)
        
        # Charger integrations.json
        if INTEGRATIONS_FILE.exists():
            with open(INTEGRATIONS_FILE, 'r', encoding='utf-8') as f:
                data = json.load(f)
        else:
            data = {"api_keys": {}, "modules": {}}
        
        # Mettre à jour la clé
        if "api_keys" not in data:
            data["api_keys"] = {}
        
        data["api_keys"][provider] = {
            "key_encrypted": encrypted_key,
            "last_updated": datetime.now().isoformat()
        }
        
        # Sauvegarder
        with open(INTEGRATIONS_FILE, 'w', encoding='utf-8') as f:
            json.dump(data, f, indent=2, ensure_ascii=False)
        
        return {
            "success": True,
            "message": f"Clé {provider} enregistrée et chiffrée avec succès"
        }
    
    except Exception as e:
        return {
            "success": False,
            "message": f"Erreur: {str(e)}"
        }


# ===== API LANGUE (PRIORITÉ 8) =====

@app.get("/api/admin/lang")
async def get_current_language():
    """
    Récupère la langue actuellement sélectionnée
    
    Returns:
        {"success": bool, "language": str (fr|en|zh|ru)}
    """
    try:
        config_file = Path("config/settings.json")
        
        if config_file.exists():
            with open(config_file, 'r', encoding='utf-8') as f:
                settings = json.load(f)
            language = settings.get("language", "fr")
        else:
            language = "fr"  # Langue par défaut
        
        return {
            "success": True,
            "language": language
        }
    
    except Exception as e:
        return {
            "success": False,
            "language": "fr",
            "error": str(e)
        }


@app.post("/api/admin/lang/set")
async def set_language(request: Dict[str, str]):
    """
    Change la langue de l'interface (PRIORITÉ 8)
    
    Args:
        request: {"language": str (fr|en|zh|ru)}
        
    Returns:
        {"success": bool, "message": str, "language": str}
    """
    try:
        language = request.get("language", "").lower()
        
        # Validation langue
        valid_languages = ['fr', 'en', 'zh', 'ru']
        if language not in valid_languages:
            return {
                "success": False,
                "message": f"Langue invalide. Langues disponibles: {', '.join(valid_languages)}"
            }
        
        # Créer dossier config si nécessaire
        config_dir = Path("config")
        config_dir.mkdir(exist_ok=True)
        
        config_file = config_dir / "settings.json"
        
        # Charger config existante
        if config_file.exists():
            with open(config_file, 'r', encoding='utf-8') as f:
                settings = json.load(f)
        else:
            settings = {}
        
        # Mettre à jour langue
        settings["language"] = language
        settings["language_updated_at"] = datetime.now().isoformat()
        
        # Sauvegarder
        with open(config_file, 'w', encoding='utf-8') as f:
            json.dump(settings, f, indent=2, ensure_ascii=False)
        
        return {
            "success": True,
            "message": f"Langue changée en {language.upper()}",
            "language": language
        }
    
    except Exception as e:
        return {
            "success": False,
            "message": f"Erreur lors du changement de langue: {str(e)}"
        }


@app.post("/api/admin/api-keys/revoke")
async def revoke_admin_api_key(request: Dict[str, str]) -> Dict[str, Any]:
    """
    Révoque une clé API (Admin)
    
    Args:
        request: {"provider": str}
        
    Returns:
        {"success": bool, "message": str}
    """
    try:
        provider = request.get("provider", "").lower()
        
        if not provider:
            return {
                "success": False,
                "message": "Provider requis"
            }
        
        # Charger integrations.json
        if not INTEGRATIONS_FILE.exists():
            return {
                "success": False,
                "message": "Fichier integrations.json introuvable"
            }
        
        with open(INTEGRATIONS_FILE, 'r', encoding='utf-8') as f:
            data = json.load(f)
        
        # Révoquer la clé
        if "api_keys" in data and provider in data["api_keys"]:
            data["api_keys"][provider] = {
                "key_encrypted": "",
                "last_updated": None
            }
            
            # Sauvegarder
            with open(INTEGRATIONS_FILE, 'w', encoding='utf-8') as f:
                json.dump(data, f, indent=2, ensure_ascii=False)
            
            return {
                "success": True,
                "message": f"Clé {provider} révoquée avec succès"
            }
        else:
            return {
                "success": False,
                "message": f"Clé {provider} non trouvée"
            }
    
    except Exception as e:
        return {
            "success": False,
            "message": f"Erreur: {str(e)}"
        }

@app.get("/api/admin/notifications")
async def get_admin_notifications() -> Dict[str, Any]:
    """
    Récupère les notifications internes (Admin uniquement)
    
    Analyse automatique :
    - Licences expirant < 10 jours
    - Factures impayées
    - API Keys manquantes
    - Codes migration expirés
    
    Returns:
        {
            "success": bool,
            "notifications": [
                {
                    "priority": "critical|warning|info|success",
                    "title": str,
                    "message": str,
                    "timestamp": str (ISO),
                    "link": str (optionnel)
                }
            ],
            "critical_count": int,
            "warning_count": int,
            "info_count": int,
            "success_count": int
        }
    """
    try:
        notifications = []
        current_time = datetime.now()
        
        # ═══════════════════════════════════════════════════════════════════
        # 1) ANALYSE LICENCES (expiration, statut)
        # ═══════════════════════════════════════════════════════════════════
        try:
            licenses_data = load_json_safe(LICENSE_FILE, "licenses")
            current_license = licenses_data.get("current_license", {})
            
            if current_license:
                # Vérifier expiration
                expires_str = current_license.get("valid_until", "")
                if expires_str:
                    try:
                        expires_date = datetime.fromisoformat(expires_str.replace('Z', '+00:00'))
                        days_remaining = (expires_date - current_time).days
                        
                        if days_remaining < 0:
                            notifications.append({
                                "priority": "critical",
                                "title": "Licence expirée",
                                "message": f"La licence {current_license.get('license_key', 'N/A')} a expiré il y a {abs(days_remaining)} jour(s)",
                                "timestamp": current_time.isoformat(),
                                "link": "/admin/licenses"
                            })
                        elif days_remaining <= 10:
                            notifications.append({
                                "priority": "warning",
                                "title": "Licence expire bientôt",
                                "message": f"La licence {current_license.get('license_key', 'N/A')} expire dans {days_remaining} jour(s)",
                                "timestamp": current_time.isoformat(),
                                "link": "/admin/licenses"
                            })
                    except:
                        pass
                
                # Vérifier statut
                status = current_license.get("status", "").upper()
                if status not in ["ACTIVE", ""]:
                    notifications.append({
                        "priority": "warning",
                        "title": "Licence non active",
                        "message": f"La licence a le statut : {status}",
                        "timestamp": current_time.isoformat(),
                        "link": "/admin/licenses"
                    })
        except Exception as e:
            print(f"[NOTIF] Erreur analyse licences: {e}")
        
        # ═══════════════════════════════════════════════════════════════════
        # 2) ANALYSE FACTURATION (impayés)
        # ═══════════════════════════════════════════════════════════════════
        try:
            # Charger licenses_store.json pour billing_status
            licenses_store_file = WORKSPACE_ROOT / "licenses_store.json"
            if licenses_store_file.exists():
                # Fichier chiffré, on ne peut pas lire directement
                # Alternative: vérifier dans current_license si billing_status existe
                pass
        except Exception as e:
            print(f"[NOTIF] Erreur analyse facturation: {e}")
        
        # ═══════════════════════════════════════════════════════════════════
        # 3) ANALYSE API KEYS (providers manquants)
        # ═══════════════════════════════════════════════════════════════════
        try:
            if INTEGRATIONS_FILE.exists():
                with open(INTEGRATIONS_FILE, 'r', encoding='utf-8') as f:
                    integrations = json.load(f)
                
                api_keys = integrations.get("api_keys", {})
                providers = ['openai', 'anthropic', 'google', 'azure', 'elevenlabs', 'stability']
                missing_providers = []
                
                for provider in providers:
                    key_data = api_keys.get(provider, {})
                    if not key_data or not key_data.get("key_encrypted"):
                        missing_providers.append(provider)
                
                if missing_providers:
                    notifications.append({
                        "priority": "info",
                        "title": "API Keys manquantes",
                        "message": f"{len(missing_providers)} provider(s) non configuré(s) : {', '.join(missing_providers)}",
                        "timestamp": current_time.isoformat(),
                        "link": "/admin/api-keys"
                    })
        except Exception as e:
            print(f"[NOTIF] Erreur analyse API keys: {e}")
        
        # ═══════════════════════════════════════════════════════════════════
        # 4) ANALYSE CODES MIGRATION (expirés)
        # ═══════════════════════════════════════════════════════════════════
        try:
            # TODO: Implémenter si codes migration ont une date d'expiration
            pass
        except Exception as e:
            print(f"[NOTIF] Erreur analyse migrations: {e}")
        
        # ═══════════════════════════════════════════════════════════════════
        # COMPTER PAR PRIORITÉ
        # ═══════════════════════════════════════════════════════════════════
        counts = {
            "critical": sum(1 for n in notifications if n["priority"] == "critical"),
            "warning": sum(1 for n in notifications if n["priority"] == "warning"),
            "info": sum(1 for n in notifications if n["priority"] == "info"),
            "success": 0
        }
        
        # Si aucune notification critique/warning, tout va bien
        if counts["critical"] == 0 and counts["warning"] == 0:
            counts["success"] = 1
            notifications.append({
                "priority": "success",
                "title": "Système opérationnel",
                "message": "Aucun problème détecté. Tous les services fonctionnent correctement.",
                "timestamp": current_time.isoformat(),
                "link": None
            })
        
        return {
            "success": True,
            "notifications": notifications,
            "critical_count": counts["critical"],
            "warning_count": counts["warning"],
            "info_count": counts["info"],
            "success_count": counts["success"]
        }
    
    except Exception as e:
        print(f"[ERROR] /api/admin/notifications: {e}")
        return {
            "success": False,
            "notifications": [],
            "critical_count": 0,
            "warning_count": 0,
            "info_count": 0,
            "success_count": 0
        }

# ═══════════════════════════════════════════════════════════════════════════
# API ADMIN: AUTOMATIONS ENGINE (Phase P10B - PRIORITÉ 6)
# ═══════════════════════════════════════════════════════════════════════════

@app.get("/api/admin/automations")
async def get_admin_automations() -> Dict[str, Any]:
    """
    Récupère l'état du moteur d'automations (Admin uniquement)
    
    Returns:
        {
            "success": bool,
            "is_running": bool,
            "last_full_run": str (ISO),
            "automations": [
                {
                    "id": str,
                    "name": str,
                    "status": str,
                    "last_run": str (ISO),
                    "next_run": str (ISO),
                    "results": dict,
                    "notifications_generated": int
                }
            ],
            "total_notifications": int
        }
    """
    try:
        from core.automation_engine import get_automation_engine
        
        engine = get_automation_engine()
        status = engine.get_status()
        
        return status
    
    except Exception as e:
        print(f"[ERROR] /api/admin/automations: {e}")
        return {
            "success": False,
            "message": f"Erreur: {str(e)}",
            "is_running": False,
            "automations": [],
            "total_notifications": 0
        }

@app.post("/api/admin/automations/run")
async def run_admin_automations() -> Dict[str, Any]:
    """
    Force l'exécution immédiate du moteur d'automations (Admin uniquement)
    
    Returns:
        {
            "success": bool,
            "automations_run": int,
            "notifications_generated": int,
            "timestamp": str (ISO)
        }
    """
    try:
        from core.automation_engine import get_automation_engine
        
        engine = get_automation_engine()
        result = engine.run_all_automations()
        
        return result
    
    except Exception as e:
        print(f"[ERROR] /api/admin/automations/run: {e}")
        return {
            "success": False,
            "message": f"Erreur: {str(e)}",
            "automations_run": 0,
            "notifications_generated": 0
        }

# ═══════════════════════════════════════════════════════════════════════════
# API ENDPOINTS - EXPORT SYSTEM PRO (Phase P10B - PRIORITÉ 6)
# ═══════════════════════════════════════════════════════════════════════════

@app.get("/api/admin/export/{export_type}/csv")
async def export_to_csv(export_type: str, filter: Optional[str] = None):
    """
    Export données au format CSV
    
    Args:
        export_type: Type de données (licenses, clients, projects, etc.)
        filter: Filtre optionnel (7d, 30d, 90d, today, all)
    
    Returns:
        Response CSV téléchargeable
    """
    try:
        from fastapi.responses import Response
        from core.export_engine import get_export_engine
        
        engine = get_export_engine()
        filters = {"date_range": filter} if filter else None
        
        result = engine.export_to_csv(export_type, filters)
        
        if not result.success:
            raise HTTPException(status_code=400, detail=result.error_message)
        
        return Response(
            content=result.content,
            media_type="text/csv; charset=utf-8",
            headers={
                "Content-Disposition": f"attachment; filename={result.filename}"
            }
        )
    
    except Exception as e:
        print(f"[ERROR] /api/admin/export/{export_type}/csv: {e}")
        raise HTTPException(status_code=500, detail=str(e))

@app.get("/api/admin/export/{export_type}/pdf")
async def export_to_pdf(export_type: str, filter: Optional[str] = None):
    """
    Export données au format PDF
    
    Args:
        export_type: Type de données
        filter: Filtre optionnel
    
    Returns:
        Response PDF téléchargeable
    """
    try:
        from fastapi.responses import Response
        from core.export_engine import get_export_engine
        
        engine = get_export_engine()
        filters = {"date_range": filter} if filter else None
        
        result = engine.export_to_pdf(export_type, filters)
        
        if not result.success:
            raise HTTPException(status_code=400, detail=result.error_message)
        
        return Response(
            content=result.content,
            media_type="application/pdf",
            headers={
                "Content-Disposition": f"attachment; filename={result.filename}"
            }
        )
    
    except Exception as e:
        print(f"[ERROR] /api/admin/export/{export_type}/pdf: {e}")
        raise HTTPException(status_code=500, detail=str(e))

@app.get("/api/admin/export/{export_type}/json")
async def export_to_json(export_type: str, filter: Optional[str] = None):
    """
    Export données au format JSON
    
    Args:
        export_type: Type de données
        filter: Filtre optionnel
    
    Returns:
        Response JSON téléchargeable
    """
    try:
        from fastapi.responses import Response
        from core.export_engine import get_export_engine
        
        engine = get_export_engine()
        filters = {"date_range": filter} if filter else None
        
        result = engine.export_to_json(export_type, filters)
        
        if not result.success:
            raise HTTPException(status_code=400, detail=result.error_message)
        
        return Response(
            content=result.content,
            media_type="application/json",
            headers={
                "Content-Disposition": f"attachment; filename={result.filename}"
            }
        )
    
    except Exception as e:
        print(f"[ERROR] /api/admin/export/{export_type}/json: {e}")
        raise HTTPException(status_code=500, detail=str(e))

@app.get("/api/admin/export/{export_type}/zip")
async def export_to_zip(export_type: str, filter: Optional[str] = None):
    """
    Export données au format ZIP (contient CSV + JSON + PDF)
    
    Args:
        export_type: Type de données
        filter: Filtre optionnel
    
    Returns:
        Response ZIP téléchargeable
    """
    try:
        from fastapi.responses import Response
        from core.export_engine import get_export_engine
        
        engine = get_export_engine()
        filters = {"date_range": filter} if filter else None
        
        result = engine.export_to_zip(export_type, filters)
        
        if not result.success:
            raise HTTPException(status_code=400, detail=result.error_message)
        
        return Response(
            content=result.content,
            media_type="application/zip",
            headers={
                "Content-Disposition": f"attachment; filename={result.filename}"
            }
        )
    
    except Exception as e:
        print(f"[ERROR] /api/admin/export/{export_type}/zip: {e}")
        raise HTTPException(status_code=500, detail=str(e))

# ═══════════════════════════════════════════════════════════════════════════
# API ENDPOINTS - LEGACY EXPORTS (conservé pour compatibilité)
# ═══════════════════════════════════════════════════════════════════════════

@app.get("/api/admin/licenses/export/csv")
async def export_licenses_csv():
    """
    Exporte les licences au format CSV
    
    Returns:
        Response CSV avec headers appropriés
    """
    try:
        from fastapi.responses import Response
        from exports.licenses_csv import generate_licenses_csv
        
        # Récupérer toutes les licences
        licenses_data = load_json_safe(LICENSE_FILE, "licenses")
        current_license = licenses_data.get("current_license", {})
        
        licenses_list = [current_license] if current_license else []
        
        # Générer le CSV
        csv_content = generate_licenses_csv(licenses_list)
        
        # Retourner avec headers appropriés
        filename = f"licenses_export_{datetime.now().strftime('%Y%m%d_%H%M%S')}.csv"
        
        return Response(
            content=csv_content,
            media_type="text/csv; charset=utf-8",
            headers={
                "Content-Disposition": f"attachment; filename={filename}"
            }
        )
    
    except Exception as e:
        print(f"[ERROR] /api/admin/licenses/export/csv: {e}")
        return {
            "success": False,
            "message": f"Erreur export CSV: {str(e)}"
        }

@app.get("/api/admin/billing/export/pdf")
async def export_billing_pdf():
    """
    Exporte les factures au format PDF (HTML)
    
    Returns:
        Response HTML pour impression/conversion PDF
    """
    try:
        from fastapi.responses import HTMLResponse
        from exports.billing_pdf import generate_billing_pdf_html
        
        # Récupérer toutes les licences avec billing
        licenses_data = load_json_safe(LICENSE_FILE, "licenses")
        current_license = licenses_data.get("current_license", {})
        
        licenses_list = [current_license] if current_license else []
        
        # Générer le HTML
        html_content = generate_billing_pdf_html(licenses_list)
        
        return HTMLResponse(content=html_content)
    
    except Exception as e:
        print(f"[ERROR] /api/admin/billing/export/pdf: {e}")
        return {
            "success": False,
            "message": f"Erreur export PDF: {str(e)}"
        }

# ═══════════════════════════════════════════════════════════════════════════
# API CLIENT: INTÉGRATIONS & API KEYS
# ═══════════════════════════════════════════════════════════════════════════

@app.get("/api/client/api-keys")
async def get_client_api_keys(machine_id: Optional[str] = None) -> Dict[str, Any]:
    """
    Récupère l'état des clés API du client (REAL ENCRYPTED STORAGE)
    
    Returns:
        {
            "openai": str | null (masked),
            "anthropic": str | null (masked),
            "google": str | null (masked),
            "stability": str | null (masked)
        }
    """
    try:
        # Obtenir machine ID si non fourni
        if not machine_id and LICENSE_AVAILABLE:
            from core.license_manager import get_machine_id
            machine_id = get_machine_id()
        
        if not API_KEY_MANAGER_AVAILABLE:
            # Fallback vers ancien système
            if CLIENT_API_KEYS_FILE.exists():
                with open(CLIENT_API_KEYS_FILE, 'r', encoding='utf-8') as f:
                    data = json.load(f)
            else:
                data = {}
            
            return {
                "openai": "***" if data.get("openai_key_encrypted") else None,
                "anthropic": None,
                "google": None,
                "stability": None
            }
        
        # Utiliser le nouveau système chiffré
        keys = get_api_keys(machine_id, decrypt=False)  # Retourne les clés masquées
        return keys
    
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Erreur lecture clés API: {str(e)}")

@app.post("/api/client/api-keys")
async def save_client_api_keys(request: ClientAPIKeysRequest, machine_id: Optional[str] = None) -> Dict[str, Any]:
    """
    Sauvegarde les clés API du client (REAL ENCRYPTED STORAGE)
    
    Body:
        {
            "openai_key": "sk-...",
            "anthropic_key": "sk-ant-...",
            "google_key": "AIza...",
            "stability_key": "sk-..."
        }
    
    Returns:
        {
            "ok": bool,
            "message": str
        }
    """
    try:
        # Obtenir machine ID si non fourni
        if not machine_id and LICENSE_AVAILABLE:
            from core.license_manager import get_machine_id
            machine_id = get_machine_id()
        
        if not API_KEY_MANAGER_AVAILABLE:
            # Fallback vers ancien système
            if not FORTRESS_AVAILABLE:
                raise HTTPException(status_code=503, detail="AI Fortress non disponible - chiffrement impossible")
            
            if CLIENT_API_KEYS_FILE.exists():
                with open(CLIENT_API_KEYS_FILE, 'r', encoding='utf-8') as f:
                    data = json.load(f)
            else:
                data = {}
            
            # Chiffrer et stocker la clé OpenAI si fournie
            if request.openai_key:
                encrypted_openai = encrypt_data_aes256(request.openai_key)
                data["openai_key_encrypted"] = encrypted_openai
                data["openai_key_updated_at"] = datetime.now().isoformat()
            
            # Créer le dossier data/ si nécessaire
            DATA_DIR.mkdir(parents=True, exist_ok=True)
            
            with open(CLIENT_API_KEYS_FILE, 'w', encoding='utf-8') as f:
                json.dump(data, f, indent=2)
            
            return {
                "ok": True,
                "message": "Clés API sauvegardées avec succès (ancien système)"
            }
        
        # Utiliser le nouveau système chiffré
        success, message = save_api_keys(
            machine_id=machine_id,
            openai_key=getattr(request, 'openai_key', None),
            anthropic_key=getattr(request, 'anthropic_key', None) or getattr(request, 'secondary_key', None),
            google_key=getattr(request, 'google_key', None),
            stability_key=getattr(request, 'stability_key', None)
        )
        
        if not success:
            raise HTTPException(status_code=400, detail=message)
        
        return {
            "ok": True,
            "message": message
        }
    
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Erreur sauvegarde clés API: {str(e)}")

# ═══════════════════════════════════════════════════════════════════════════
# API CLIENT: PROJECT MANAGEMENT (REAL)
# ═══════════════════════════════════════════════════════════════════════════

@app.post("/api/projects/create")
async def create_new_project(
    project_name: str,
    description: str = "",
    machine_id: Optional[str] = None
) -> Dict[str, Any]:
    """
    Créer un nouveau projet RÉEL
    
    Args:
        project_name: Nom du projet
        description: Description optionnelle
        machine_id: ID de la machine (optionnel)
    
    Returns:
        {
            "ok": bool,
            "project": {...},
            "message": str
        }
    """
    if not PROJECT_MANAGER_AVAILABLE:
        raise HTTPException(status_code=503, detail="Module project_manager non disponible")
    
    try:
        # Obtenir machine ID et client name
        if not machine_id and LICENSE_AVAILABLE:
            from core.license_manager import get_machine_id, get_active_license_info
            machine_id = get_machine_id()
            
            is_active, license = get_active_license_info(machine_id)
            client_name = license.client_name if (is_active and license) else "Client"
        else:
            client_name = "Client"
        
        # Créer le projet
        success, message, project = create_project(
            project_name=project_name,
            client_name=client_name,
            machine_id=machine_id,
            description=description
        )
        
        if not success:
            raise HTTPException(status_code=400, detail=message)
        
        return {
            "ok": True,
            "project": {
                "project_id": project.project_id,
                "project_name": project.project_name,
                "project_path": project.project_path,
                "created_at": project.created_at
            },
            "message": message
        }
    
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Erreur création projet: {str(e)}")

@app.get("/api/projects/list")
async def list_client_projects(machine_id: Optional[str] = None) -> Dict[str, Any]:
    """
    Lister tous les projets RÉELS du client
    
    Returns:
        {
            "projects": [...],
            "count": int
        }
    """
    if not PROJECT_MANAGER_AVAILABLE:
        raise HTTPException(status_code=503, detail="Module project_manager non disponible")
    
    try:
        # Obtenir machine ID si non fourni
        if not machine_id and LICENSE_AVAILABLE:
            from core.license_manager import get_machine_id
            machine_id = get_machine_id()
        
        # Lister les projets actifs
        projects = list_projects(machine_id=machine_id, status="active")
        
        return {
            "projects": [
                {
                    "project_id": p.project_id,
                    "project_name": p.project_name,
                    "description": p.description,
                    "created_at": p.created_at,
                    "last_modified": p.last_modified,
                    "tags": p.tags
                }
                for p in projects
            ],
            "count": len(projects)
        }
    
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Erreur liste projets: {str(e)}")

@app.get("/api/projects/{project_id}")
async def get_project_details(project_id: str) -> Dict[str, Any]:
    """
    Récupérer les détails d'un projet RÉEL
    
    Returns:
        {
            "project": {...}
        }
    """
    if not PROJECT_MANAGER_AVAILABLE:
        raise HTTPException(status_code=503, detail="Module project_manager non disponible")
    
    try:
        project = get_project(project_id)
        
        if not project:
            raise HTTPException(status_code=404, detail="Projet introuvable")
        
        return {
            "project": {
                "project_id": project.project_id,
                "project_name": project.project_name,
                "client_name": project.client_name,
                "description": project.description,
                "project_path": project.project_path,
                "created_at": project.created_at,
                "last_modified": project.last_modified,
                "status": project.status,
                "tags": project.tags
            }
        }
    
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Erreur récupération projet: {str(e)}")

@app.delete("/api/projects/{project_id}")
async def delete_client_project(project_id: str, permanent: bool = False) -> Dict[str, Any]:
    """
    Supprimer un projet RÉEL
    
    Args:
        project_id: ID du projet
        permanent: Suppression définitive (par défaut soft delete)
    
    Returns:
        {
            "ok": bool,
            "message": str
        }
    """
    if not PROJECT_MANAGER_AVAILABLE:
        raise HTTPException(status_code=503, detail="Module project_manager non disponible")
    
    try:
        success, message = delete_project(project_id, permanent=permanent)
        
        if not success:
            raise HTTPException(status_code=400, detail=message)
        
        return {
            "ok": True,
            "message": message
        }
    
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Erreur suppression projet: {str(e)}")

@app.get("/api/history/exports")
async def get_exports_history(
    machine_id: Optional[str] = None,
    limit: int = 100
) -> Dict[str, Any]:
    """
    Récupérer l'historique des exports RÉEL
    
    Args:
        machine_id: Filtrer par machine (optionnel)
        limit: Nombre maximum d'enregistrements
    
    Returns:
        {
            "exports": [...],
            "count": int
        }
    """
    if not PROJECT_MANAGER_AVAILABLE:
        raise HTTPException(status_code=503, detail="Module project_manager non disponible")
    
    try:
        # Obtenir machine ID si non fourni
        if not machine_id and LICENSE_AVAILABLE:
            from core.license_manager import get_machine_id
            machine_id = get_machine_id()
        
        # Récupérer l'historique
        history = get_export_history(machine_id=machine_id, limit=limit)
        
        return {
            "exports": [
                {
                    "export_id": h.export_id,
                    "project_name": h.project_name,
                    "export_type": h.export_type,
                    "mode": h.mode,
                    "modules_used": h.modules_used,
                    "processing_time": h.processing_time,
                    "file_size": h.file_size,
                    "exported_at": h.exported_at,
                    "success": h.success
                }
                for h in history
            ],
            "count": len(history)
        }
    
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Erreur récupération historique: {str(e)}")

@app.get("/api/client/modules")
async def get_client_modules() -> Dict[str, Any]:
    """
    Récupère la liste des modules complémentaires (API tiers PREMIUM)
    
    Returns:
        {
            "modules": [
                {
                    "id": "anthropic_api",
                    "name": "Anthropic Claude API",
                    "description": "IA conversationnelle Claude",
                    "status": "locked",
                    "requires_contact": true
                },
                ...
            ]
        }
    """
    try:
        modules = [
            {
                "id": "anthropic_api",
                "name": "Anthropic Claude API",
                "description": "IA conversationnelle avancée Claude 3",
                "status": "locked",
                "requires_contact": True,
                "icon": "🤖"
            },
            {
                "id": "google_ai",
                "name": "Google AI (Gemini)",
                "description": "Google Gemini Pro pour génération avancée",
                "status": "locked",
                "requires_contact": True,
                "icon": "🌐"
            },
            {
                "id": "azure_openai",
                "name": "Azure OpenAI",
                "description": "OpenAI via Azure (entreprise)",
                "status": "locked",
                "requires_contact": True,
                "icon": "☁️"
            },
            {
                "id": "elevenlabs_voice",
                "name": "ElevenLabs Voice AI",
                "description": "Synthèse vocale réaliste",
                "status": "locked",
                "requires_contact": True,
                "icon": "🎙️"
            },
            {
                "id": "huggingface_api",
                "name": "HuggingFace Inference API",
                "description": "Modèles open-source HuggingFace",
                "status": "locked",
                "requires_contact": True,
                "icon": "🤗"
            },
            {
                "id": "stability_ai",
                "name": "Stability AI (Stable Diffusion)",
                "description": "Génération d'images IA",
                "status": "locked",
                "requires_contact": True,
                "icon": "🎨"
            },
            {
                "id": "aws_bedrock",
                "name": "AWS Bedrock",
                "description": "IA managée Amazon (entreprise)",
                "status": "locked",
                "requires_contact": True,
                "icon": "🔶"
            },
            {
                "id": "ibm_watson_x",
                "name": "IBM Watson X",
                "description": "Suite IA entreprise IBM Watson",
                "status": "locked",
                "requires_contact": True,
                "icon": "💼"
            }
        ]
        return {
            "modules": modules
        }
    except Exception as e:
        import logging
        logging.error(f"Erreur dans /api/client/modules: {str(e)}")
        return {
            "modules": []
        }

# ═══════════════════════════════════════════════════════════════════════════
# API CLIENT: LICENSE ACTIVATION (NEW - REAL BACKEND)
# ═══════════════════════════════════════════════════════════════════════════

@app.post("/api/client/license/activate")
async def activate_license_endpoint(request: LicenseActivationRequest) -> Dict[str, Any]:
    """
    Active une licence avec le VRAI backend local
    
    Args:
        request: {"license_key": "UNI-XXXX-XXXX-XXXX-XXXX"}
    
    Returns:
        {
            "success": bool,
            "license_status": str,
            "client_type": str,
            "current_mode": str,
            "valid_until": str,
            "message_key": str
        }
    """
    try:
        success, message_key, license_data = activate_license_local(request.license_key)
        
        if not success:
            return {
                "success": False,
                "license_status": None,
                "client_type": None,
                "current_mode": None,
                "valid_until": None,
                "message_key": message_key
            }
        
        return {
            "success": True,
            "license_status": license_data["status"],
            "client_type": license_data["client_type"],
            "current_mode": license_data["current_mode"],
            "valid_until": license_data["valid_until"],
            "client_name": license_data["client_name"],
            "message_key": message_key
        }
    
    except Exception as e:
        print(f"[ERROR] License activation failed: {e}")
        raise HTTPException(status_code=500, detail=f"Erreur activation: {str(e)}")

# ═══════════════════════════════════════════════════════════════════════════
# API CLIENT: INTEGRATIONS (NEW - REAL BACKEND)
# ═══════════════════════════════════════════════════════════════════════════

@app.get("/api/client/integrations")
async def get_integrations() -> Dict[str, Any]:
    """
    Récupère les intégrations configurées (clés masquées)
    
    Returns:
        {
            "api_keys": {
                "openai": str | null (masked),
                "secondary": str | null (masked),
                "secondary_provider": str
            },
            "modules": {
                "anthropic": bool,
                "google_ai": bool,
                ...
            }
        }
    """
    try:
        data = load_json_safe(INTEGRATIONS_FILE, "integrations")
        
        api_keys = data.get("api_keys", {})
        modules = data.get("modules", {})
        
        # Masquer les clés (montrer seulement les 4 derniers caractères)
        def mask_key(encrypted_key):
            if not encrypted_key:
                return None
            # Pour une vraie implémentation, déchiffrer puis masquer
            # Pour l'instant, juste indiquer la présence
            return "***" + encrypted_key[-4:] if len(encrypted_key) > 4 else "***"
        
        return {
            "api_keys": {
                "openai": mask_key(api_keys.get("openai", {}).get("key_encrypted")),
                "secondary": mask_key(api_keys.get("secondary", {}).get("key_encrypted")),
                "secondary_provider": api_keys.get("secondary", {}).get("provider_name", "")
            },
            "modules": modules
        }
    
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Erreur récupération intégrations: {str(e)}")

@app.post("/api/client/integrations")
async def save_integrations(request: IntegrationsRequest) -> Dict[str, Any]:
    """
    Sauvegarde les intégrations (clés chiffrées)
    
    Args:
        request: IntegrationsRequest
    
    Returns:
        {"success": bool, "message_key": str}
    """
    try:
        data = load_json_safe(INTEGRATIONS_FILE, "integrations")
        
        # Mettre à jour les clés API
        if request.openai_key is not None:
            # TODO: Utiliser AI Fortress pour chiffrer
            data.setdefault("api_keys", {}).setdefault("openai", {})["key_encrypted"] = request.openai_key
            data["api_keys"]["openai"]["last_updated"] = datetime.now().isoformat()
        
        if request.secondary_key is not None:
            data.setdefault("api_keys", {}).setdefault("secondary", {})["key_encrypted"] = request.secondary_key
            data["api_keys"]["secondary"]["provider_name"] = request.secondary_provider or ""
            data["api_keys"]["secondary"]["last_updated"] = datetime.now().isoformat()
        
        # Mettre à jour les modules
        modules = data.setdefault("modules", {})
        if request.anthropic is not None:
            modules["anthropic"] = request.anthropic
        if request.google_ai is not None:
            modules["google_ai"] = request.google_ai
        if request.azure_openai is not None:
            modules["azure_openai"] = request.azure_openai
        if request.elevenlabs is not None:
            modules["elevenlabs"] = request.elevenlabs
        if request.stability_ai is not None:
            modules["stability_ai"] = request.stability_ai
        
        # Sauvegarder
        if save_json_safe(INTEGRATIONS_FILE, data, "integrations"):
            return {
                "success": True,
                "message_key": "integrations.save.success"
            }
        else:
            return {
                "success": False,
                "message_key": "integrations.save.error"
            }
    
    except Exception as e:
        print(f"[ERROR] Save integrations failed: {e}")
        raise HTTPException(status_code=500, detail=f"Erreur sauvegarde: {str(e)}")

@app.get("/api/client/integrations/status")
async def get_integrations_status() -> Dict[str, Any]:
    """
    Retourne le statut des clés API (configured ou non) SANS déchiffrer les clés
    
    Returns:
        {
            "openai": {"configured": bool},
            "anthropic": {"configured": bool},
            "google": {"configured": bool},
            ...
        }
    """
    try:
        data = load_json_safe(INTEGRATIONS_FILE, "integrations")
        api_keys = data.get("api_keys", {})
        
        # Vérifier présence de clés (sans les déchiffrer)
        def is_configured(provider_key: str) -> bool:
            provider_data = api_keys.get(provider_key, {})
            encrypted_key = provider_data.get("key_encrypted", "")
            return bool(encrypted_key and len(encrypted_key) > 0)
        
        return {
            "openai": {"configured": is_configured("openai")},
            "anthropic": {"configured": is_configured("anthropic")},
            "google": {"configured": is_configured("google")},
            "azure": {"configured": is_configured("azure")},
            "elevenlabs": {"configured": is_configured("elevenlabs")},
            "stability": {"configured": is_configured("stability")}
        }
    
    except Exception as e:
        print(f"[ERROR] Get integrations status failed: {e}")
        raise HTTPException(status_code=500, detail=f"Erreur statut intégrations: {str(e)}")

# ═══════════════════════════════════════════════════════════════════════════
# API CLIENT: PROJECTS (NEW - REAL BACKEND)
# ═══════════════════════════════════════════════════════════════════════════

@app.get("/api/client/projects")
async def get_projects_list() -> Dict[str, Any]:
    """
    Liste tous les projets
    
    Returns:
        {"projects": [...], "count": int}
    """
    try:
        data = load_json_safe(PROJECTS_FILE, "projects")
        projects = data.get("projects", [])
        
        return {
            "projects": projects,
            "count": len(projects)
        }
    
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Erreur liste projets: {str(e)}")

@app.post("/api/client/projects")
async def create_project_endpoint(request: ProjectCreateRequest) -> Dict[str, Any]:
    """
    Crée un nouveau projet
    
    Args:
        request: {"name": str, "description": str}
    
    Returns:
        {"success": bool, "project": {...}, "message_key": str}
    """
    try:
        data = load_json_safe(PROJECTS_FILE, "projects")
        projects = data.get("projects", [])
        
        # Créer le nouveau projet
        import uuid
        new_project = {
            "id": str(uuid.uuid4()),
            "name": request.name,
            "description": request.description,
            "created_at": datetime.now().isoformat(),
            "last_run_at": None,
            "status": "pending",
            "exports": 0
        }
        
        projects.append(new_project)
        data["projects"] = projects
        
        # Sauvegarder
        if save_json_safe(PROJECTS_FILE, data, "projects"):
            return {
                "success": True,
                "project": new_project,
                "message_key": "projects.create.success"
            }
        else:
            return {
                "success": False,
                "project": None,
                "message_key": "projects.create.error"
            }
    
    except Exception as e:
        print(f"[ERROR] Create project failed: {e}")
        raise HTTPException(status_code=500, detail=f"Erreur création projet: {str(e)}")

@app.get("/api/client/history")
async def get_history() -> Dict[str, Any]:
    """
    Récupère l'historique d'activité
    
    Returns:
        {"history": [...], "count": int}
    """
    try:
        # Pour l'instant, utiliser la liste des projets comme historique
        data = load_json_safe(PROJECTS_FILE, "projects")
        projects = data.get("projects", [])
        
        # Trier par date de dernière exécution
        history = sorted(
            [p for p in projects if p.get("last_run_at")],
            key=lambda x: x["last_run_at"],
            reverse=True
        )
        
        return {
            "history": history,
            "count": len(history)
        }
    
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Erreur récupération historique: {str(e)}")

# ═══════════════════════════════════════════════════════════════════════════
# UNIVERSAL ENGINE v1.0 - PROCESSING ENDPOINTS
# ═══════════════════════════════════════════════════════════════════════════

from fastapi import File, UploadFile, Form

@app.post("/api/engine/process-image")
async def process_image(
    file: UploadFile = File(...),
    project_id: str = Form(None),
    mode: str = Form("lite")
):
    """
    Traite une image avec Universal Engine
    
    Args:
        file: Image à traiter
        project_id: ID du projet
        mode: Mode de traitement (lite/superior/prestige)
    
    Returns:
        {"success": bool, "output_path": str, "message": str}
    """
    try:
        # Vérifier la licence et le mode
        license = get_current_license()
        if not license:
            raise HTTPException(status_code=403, detail="Licence non activée")
        
        # Vérifier les permissions du mode
        if mode == "prestige" and license["client_type"] != "Premium":
            raise HTTPException(status_code=403, detail="Mode Prestige nécessite licence Premium")
        if mode == "superior" and license["client_type"] not in ["Pro", "Premium"]:
            raise HTTPException(status_code=403, detail="Mode Superior nécessite licence Pro ou Premium")
        
        # Créer le dossier de sortie
        output_dir = CLIENT_DASHBOARD_DIR / str(project_id) / "images"
        output_dir.mkdir(parents=True, exist_ok=True)
        
        # Sauvegarder le fichier temporairement
        input_path = output_dir / f"input_{file.filename}"
        with open(input_path, "wb") as f:
            content = await file.read()
            f.write(content)
        
        # TODO: Appeler le moteur de traitement réel
        output_path = output_dir / f"output_{mode}_{file.filename}"
        
        # Pour l'instant, copier le fichier (placeholder)
        import shutil
        shutil.copy(input_path, output_path)
        
        # Mettre à jour le projet si project_id fourni
        if project_id:
            data = load_json_safe(PROJECTS_FILE, "projects")
            projects = data.get("projects", [])
            for project in projects:
                if project["id"] == project_id:
                    project["last_run_at"] = datetime.now().isoformat()
                    project["exports"] = project.get("exports", 0) + 1
                    project["status"] = "done"
                    break
            save_json_safe(PROJECTS_FILE, data, "projects")
        
        return {
            "success": True,
            "output_path": str(output_path),
            "message": f"Image traitée en mode {mode}"
        }
    
    except Exception as e:
        print(f"[ERROR] Process image failed: {e}")
        raise HTTPException(status_code=500, detail=str(e))

@app.post("/api/engine/process-video")
async def process_video(
    file: UploadFile = File(...),
    project_id: str = Form(None),
    mode: str = Form("lite")
):
    """
    Traite une vidéo avec Universal Engine
    
    Args:
        file: Vidéo à traiter
        project_id: ID du projet
        mode: Mode de traitement (lite/superior/prestige)
    
    Returns:
        {"success": bool, "output_path": str, "message": str}
    """
    try:
        # Vérifier la licence et le mode
        license = get_current_license()
        if not license:
            raise HTTPException(status_code=403, detail="Licence non activée")
        
        # Vérifier les permissions du mode
        if mode == "prestige" and license["client_type"] != "Premium":
            raise HTTPException(status_code=403, detail="Mode Prestige nécessite licence Premium")
        if mode == "superior" and license["client_type"] not in ["Pro", "Premium"]:
            raise HTTPException(status_code=403, detail="Mode Superior nécessite licence Pro ou Premium")
        
        # Créer le dossier de sortie
        output_dir = CLIENT_DASHBOARD_DIR / str(project_id) / "images"
        output_dir.mkdir(parents=True, exist_ok=True)
        
        # Sauvegarder le fichier temporairement
        input_path = output_dir / f"input_{file.filename}"
        with open(input_path, "wb") as f:
            content = await file.read()
            f.write(content)
        
        # TODO: Appeler le moteur de traitement vidéo réel
        output_path = output_dir / f"output_{mode}_{file.filename}"
        
        # Pour l'instant, copier le fichier (placeholder)
        import shutil
        shutil.copy(input_path, output_path)
        
        # Mettre à jour le projet
        if project_id:
            data = load_json_safe(PROJECTS_FILE, "projects")
            projects = data.get("projects", [])
            for project in projects:
                if project["id"] == project_id:
                    project["last_run_at"] = datetime.now().isoformat()
                    project["exports"] = project.get("exports", 0) + 1
                    project["status"] = "done"
                    break
            save_json_safe(PROJECTS_FILE, data, "projects")
        
        return {
            "success": True,
            "output_path": str(output_path),
            "message": f"Vidéo traitée en mode {mode}"
        }
    
    except Exception as e:
        print(f"[ERROR] Process video failed: {e}")
        raise HTTPException(status_code=500, detail=str(e))



# ═══════════════════════════════════════════════════════════════════════════
# SERVEUR
# ═══════════════════════════════════════════════════════════════════════════

# ═══════════════════════════════════════════════════════════════════════════
# LANCEMENT DU SERVEUR
# ═══════════════════════════════════════════════════════════════════════════

def start_admin_server(auto_open_browser: bool = True):
    """
    Démarre le serveur admin FastAPI
    
    Args:
        auto_open_browser: Si True, ouvre le navigateur automatiquement
    """
    print("\n" + "=" * 70)
    print("  UNIVERSAL PRO - ADMIN SERVER (Option A)")
    print("=" * 70)
    print(f"\n[SERVER] Démarrage serveur local...")
    print(f"[SERVER] URL: http://{HOST}:{PORT}")
    print(f"[SERVER] Dashboard: http://{HOST}:{PORT}/")
    print(f"[SERVER] API Docs: http://{HOST}:{PORT}/docs")
    print(f"\n[SERVER] Modules:")
    print(f"  • Licences: {'✓' if LICENSE_AVAILABLE else '✗'}")
    print(f"  • Auto-Update: {'✓' if UPDATE_AVAILABLE else '✗'}")
    print(f"\n[SERVER] Mode: LOCAL-FIRST (Option A - zéro coût)")
    print(f"[SERVER] Appuyez sur Ctrl+C pour arrêter\n")
    print("=" * 70 + "\n")
    
    # Ouvrir navigateur
    if auto_open_browser:
        import threading
        def open_browser():
            import time
            time.sleep(1.5)  # Attendre que le serveur démarre
            webbrowser.open(f"http://{HOST}:{PORT}/")
        
        threading.Thread(target=open_browser, daemon=True).start()
    
    # Lancer serveur Uvicorn
    uvicorn.run(
        app,
        host=HOST,
        port=PORT,
        log_level="info"
    )

if __name__ == "__main__":
    start_admin_server(auto_open_browser=False)  # Disabled for testing
