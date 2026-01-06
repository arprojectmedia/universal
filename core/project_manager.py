"""
╔════════════════════════════════════════════════════════════════════════════╗
║                                                                            ║
║                    PROJECT MANAGER - UNIVERSAL PRO                         ║
║              Gestion des projets client avec métadonnées                   ║
║                                                                            ║
║  • Création/suppression de projets                                        ║
║  • Historique des exports                                                 ║
║  • Statistiques d'activité                                                ║
║  • Support multi-client                                                   ║
║                                                                            ║
╚════════════════════════════════════════════════════════════════════════════╝
"""

import json
import os
from pathlib import Path
from typing import Dict, List, Optional, Any, Tuple
from dataclasses import dataclass, asdict
from datetime import datetime
import uuid

# ═══════════════════════════════════════════════════════════════════════════
# CONFIGURATION
# ═══════════════════════════════════════════════════════════════════════════

PROJECTS_ROOT = Path(__file__).parent.parent / "projects"
PROJECTS_STORE_FILE = Path(__file__).parent.parent / "projects_store.json"
EXPORT_HISTORY_FILE = Path(__file__).parent.parent / "export_history.json"

# ═══════════════════════════════════════════════════════════════════════════
# DATACLASSES
# ═══════════════════════════════════════════════════════════════════════════

@dataclass
class Project:
    """Structure d'un projet client"""
    project_id: str
    project_name: str
    client_name: str
    machine_id: str
    created_at: str
    last_modified: str
    project_path: str
    status: str = "active"  # active/archived/deleted
    description: str = ""
    tags: List[str] = None
    
    def __post_init__(self):
        if self.tags is None:
            self.tags = []

@dataclass
class ExportRecord:
    """Enregistrement d'un export"""
    export_id: str
    project_id: str
    project_name: str
    machine_id: str
    export_type: str  # image/video
    input_file: str
    output_file: str
    mode: str  # Lite/Superior/Prestige
    modules_used: List[str]
    processing_time: float
    file_size: int
    exported_at: str
    success: bool
    error_message: str = ""
    
    def __post_init__(self):
        if not hasattr(self, 'modules_used') or self.modules_used is None:
            self.modules_used = []

# ═══════════════════════════════════════════════════════════════════════════
# STORAGE MANAGEMENT
# ═══════════════════════════════════════════════════════════════════════════

def ensure_directories():
    """Créer les répertoires nécessaires"""
    PROJECTS_ROOT.mkdir(parents=True, exist_ok=True)

def load_projects_store() -> Dict[str, Project]:
    """Charger tous les projets depuis le fichier JSON"""
    if not PROJECTS_STORE_FILE.exists():
        return {}
    
    try:
        with open(PROJECTS_STORE_FILE, 'r', encoding='utf-8') as f:
            data = json.load(f)
            projects = {}
            for project_id, project_data in data.items():
                projects[project_id] = Project(**project_data)
            return projects
    except Exception as e:
        print(f"[PROJECT_MANAGER] ⚠ Erreur chargement projets: {e}")
        return {}

def save_projects_store(projects: Dict[str, Project]) -> bool:
    """Sauvegarder tous les projets dans le fichier JSON"""
    try:
        data = {pid: asdict(p) for pid, p in projects.items()}
        with open(PROJECTS_STORE_FILE, 'w', encoding='utf-8') as f:
            json.dump(data, f, indent=2, ensure_ascii=False)
        return True
    except Exception as e:
        print(f"[PROJECT_MANAGER] ⚠ Erreur sauvegarde projets: {e}")
        return False

def load_export_history() -> List[ExportRecord]:
    """Charger l'historique des exports"""
    if not EXPORT_HISTORY_FILE.exists():
        return []
    
    try:
        with open(EXPORT_HISTORY_FILE, 'r', encoding='utf-8') as f:
            data = json.load(f)
            return [ExportRecord(**record) for record in data]
    except Exception as e:
        print(f"[PROJECT_MANAGER] ⚠ Erreur chargement historique: {e}")
        return []

def save_export_history(history: List[ExportRecord]) -> bool:
    """Sauvegarder l'historique des exports"""
    try:
        data = [asdict(record) for record in history]
        with open(EXPORT_HISTORY_FILE, 'w', encoding='utf-8') as f:
            json.dump(data, f, indent=2, ensure_ascii=False)
        return True
    except Exception as e:
        print(f"[PROJECT_MANAGER] ⚠ Erreur sauvegarde historique: {e}")
        return False

# ═══════════════════════════════════════════════════════════════════════════
# PROJECT MANAGEMENT
# ═══════════════════════════════════════════════════════════════════════════

def create_project(
    project_name: str,
    client_name: str,
    machine_id: str,
    description: str = "",
    tags: List[str] = None
) -> Tuple[bool, str, Optional[Project]]:
    """
    Créer un nouveau projet
    
    Returns:
        (success, message, project)
    """
    try:
        ensure_directories()
        
        # Générer ID unique
        project_id = str(uuid.uuid4())
        
        # Créer dossier projet
        project_path = PROJECTS_ROOT / project_id
        project_path.mkdir(parents=True, exist_ok=True)
        
        # Créer sous-dossiers standards
        (project_path / "input").mkdir(exist_ok=True)
        (project_path / "output").mkdir(exist_ok=True)
        (project_path / "exports").mkdir(exist_ok=True)
        
        # Créer structure projet
        now = datetime.now().isoformat()
        project = Project(
            project_id=project_id,
            project_name=project_name,
            client_name=client_name,
            machine_id=machine_id,
            created_at=now,
            last_modified=now,
            project_path=str(project_path),
            status="active",
            description=description,
            tags=tags or []
        )
        
        # Sauvegarder
        projects = load_projects_store()
        projects[project_id] = project
        
        if save_projects_store(projects):
            return True, f"Projet '{project_name}' créé avec succès", project
        else:
            return False, "Erreur lors de la sauvegarde du projet", None
            
    except Exception as e:
        return False, f"Erreur création projet: {str(e)}", None

def list_projects(
    machine_id: Optional[str] = None,
    client_name: Optional[str] = None,
    status: str = "active"
) -> List[Project]:
    """
    Lister les projets avec filtres optionnels
    
    Args:
        machine_id: Filtrer par machine
        client_name: Filtrer par client
        status: Filtrer par statut (active/archived/deleted)
    
    Returns:
        Liste de projets
    """
    projects = load_projects_store()
    result = []
    
    for project in projects.values():
        # Filtres
        if status and project.status != status:
            continue
        if machine_id and project.machine_id != machine_id:
            continue
        if client_name and project.client_name != client_name:
            continue
        
        result.append(project)
    
    # Trier par date de modification (plus récent d'abord)
    result.sort(key=lambda p: p.last_modified, reverse=True)
    return result

def get_project(project_id: str) -> Optional[Project]:
    """Récupérer un projet par son ID"""
    projects = load_projects_store()
    return projects.get(project_id)

def update_project(
    project_id: str,
    project_name: Optional[str] = None,
    description: Optional[str] = None,
    tags: Optional[List[str]] = None,
    status: Optional[str] = None
) -> Tuple[bool, str]:
    """
    Mettre à jour un projet
    
    Returns:
        (success, message)
    """
    try:
        projects = load_projects_store()
        
        if project_id not in projects:
            return False, "Projet introuvable"
        
        project = projects[project_id]
        
        # Mise à jour des champs
        if project_name is not None:
            project.project_name = project_name
        if description is not None:
            project.description = description
        if tags is not None:
            project.tags = tags
        if status is not None:
            project.status = status
        
        project.last_modified = datetime.now().isoformat()
        
        if save_projects_store(projects):
            return True, "Projet mis à jour avec succès"
        else:
            return False, "Erreur lors de la sauvegarde"
            
    except Exception as e:
        return False, f"Erreur mise à jour projet: {str(e)}"

def delete_project(project_id: str, permanent: bool = False) -> Tuple[bool, str]:
    """
    Supprimer un projet (soft delete par défaut)
    
    Args:
        project_id: ID du projet
        permanent: Si True, suppression définitive
    
    Returns:
        (success, message)
    """
    try:
        projects = load_projects_store()
        
        if project_id not in projects:
            return False, "Projet introuvable"
        
        if permanent:
            # Suppression définitive
            project = projects[project_id]
            project_path = Path(project.project_path)
            
            if project_path.exists():
                import shutil
                shutil.rmtree(project_path)
            
            del projects[project_id]
            message = "Projet supprimé définitivement"
        else:
            # Soft delete
            projects[project_id].status = "deleted"
            projects[project_id].last_modified = datetime.now().isoformat()
            message = "Projet déplacé vers la corbeille"
        
        if save_projects_store(projects):
            return True, message
        else:
            return False, "Erreur lors de la sauvegarde"
            
    except Exception as e:
        return False, f"Erreur suppression projet: {str(e)}"

# ═══════════════════════════════════════════════════════════════════════════
# EXPORT HISTORY
# ═══════════════════════════════════════════════════════════════════════════

def add_export_record(
    project_id: str,
    project_name: str,
    machine_id: str,
    export_type: str,
    input_file: str,
    output_file: str,
    mode: str,
    modules_used: List[str],
    processing_time: float,
    file_size: int,
    success: bool,
    error_message: str = ""
) -> bool:
    """
    Ajouter un enregistrement d'export à l'historique
    
    Returns:
        True si succès
    """
    try:
        history = load_export_history()
        
        record = ExportRecord(
            export_id=str(uuid.uuid4()),
            project_id=project_id,
            project_name=project_name,
            machine_id=machine_id,
            export_type=export_type,
            input_file=input_file,
            output_file=output_file,
            mode=mode,
            modules_used=modules_used,
            processing_time=processing_time,
            file_size=file_size,
            exported_at=datetime.now().isoformat(),
            success=success,
            error_message=error_message
        )
        
        history.append(record)
        
        # Garder seulement les 1000 derniers exports
        if len(history) > 1000:
            history = history[-1000:]
        
        return save_export_history(history)
        
    except Exception as e:
        print(f"[PROJECT_MANAGER] ⚠ Erreur ajout export: {e}")
        return False

def get_export_history(
    machine_id: Optional[str] = None,
    project_id: Optional[str] = None,
    limit: int = 100
) -> List[ExportRecord]:
    """
    Récupérer l'historique des exports
    
    Args:
        machine_id: Filtrer par machine
        project_id: Filtrer par projet
        limit: Nombre maximum d'enregistrements
    
    Returns:
        Liste d'enregistrements d'export
    """
    history = load_export_history()
    result = []
    
    for record in history:
        if machine_id and record.machine_id != machine_id:
            continue
        if project_id and record.project_id != project_id:
            continue
        
        result.append(record)
    
    # Trier par date (plus récent d'abord)
    result.sort(key=lambda r: r.exported_at, reverse=True)
    
    # Limiter
    return result[:limit]

# ═══════════════════════════════════════════════════════════════════════════
# STATISTICS
# ═══════════════════════════════════════════════════════════════════════════

def get_project_stats(machine_id: Optional[str] = None) -> Dict[str, Any]:
    """
    Récupérer les statistiques des projets
    
    Returns:
        Statistiques agrégées
    """
    projects = list_projects(machine_id=machine_id, status="active")
    history = get_export_history(machine_id=machine_id)
    
    # Statistiques exports
    successful_exports = [r for r in history if r.success]
    failed_exports = [r for r in history if not r.success]
    
    # Temps de traitement moyen
    if successful_exports:
        avg_time = sum(r.processing_time for r in successful_exports) / len(successful_exports)
    else:
        avg_time = 0
    
    # Export le plus récent
    if history:
        last_export = history[0].exported_at
    else:
        last_export = None
    
    # Exports cette semaine
    from datetime import timedelta
    now = datetime.now()
    week_ago = (now - timedelta(days=7)).isoformat()
    recent_exports = [r for r in history if r.exported_at >= week_ago]
    
    return {
        "total_projects": len(projects),
        "total_exports": len(history),
        "successful_exports": len(successful_exports),
        "failed_exports": len(failed_exports),
        "exports_this_week": len(recent_exports),
        "avg_processing_time": round(avg_time, 2),
        "last_export": last_export
    }
