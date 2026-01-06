"""
╔════════════════════════════════════════════════════════════════════════════╗
║                                                                            ║
║                    EXPORT ENGINE - UNIVERSAL PRO                           ║
║              Moteur d'exportation CSV, PDF, JSON, ZIP                      ║
║                                                                            ║
║  • Export sécurisé (aucune clé API en clair)                              ║
║  • Multi-format (CSV, PDF, JSON, ZIP)                                     ║
║  • Read-only (aucune modification données)                                ║
║  • Compatible avec tous les modes (Standard à Prestige)                   ║
║                                                                            ║
║  Phase: P10B - PRIORITÉ 6 (Export System Pro)                             ║
║                                                                            ║
╚════════════════════════════════════════════════════════════════════════════╝
"""

import os
import io
import csv
import json
import zipfile
from pathlib import Path
from datetime import datetime
from typing import Dict, List, Any, Optional
from dataclasses import dataclass, asdict

try:
    from reportlab.lib.pagesizes import A4, letter
    from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
    from reportlab.lib.units import inch
    from reportlab.platypus import SimpleDocTemplate, Table, TableStyle, Paragraph, Spacer, PageBreak
    from reportlab.lib import colors
    from reportlab.lib.enums import TA_CENTER, TA_LEFT
    REPORTLAB_AVAILABLE = True
except ImportError:
    print("[EXPORT ENGINE] ⚠ reportlab non installé - export PDF désactivé")
    REPORTLAB_AVAILABLE = False

# ═══════════════════════════════════════════════════════════════════════════
# CONFIGURATION
# ═══════════════════════════════════════════════════════════════════════════

BASE_PATH = Path(__file__).parent.parent
DATA_PATH = BASE_PATH / "data"

LICENSES_FILE = DATA_PATH / "licenses.json"
INTEGRATIONS_FILE = DATA_PATH / "integrations.json"
PROJECTS_FILE = DATA_PATH / "projects.json"
MODULES_CONFIG_FILE = DATA_PATH / "modules_config.json"

# Types d'export supportés
EXPORT_TYPES = [
    "licenses",
    "clients",
    "migrations",
    "api_keys_status",
    "projects",
    "history",
    "modules_status"
]

# ═══════════════════════════════════════════════════════════════════════════
# DATACLASSES
# ═══════════════════════════════════════════════════════════════════════════

@dataclass
class ExportResult:
    """Résultat d'une opération d'export"""
    success: bool
    format: str  # csv, pdf, json, zip
    filename: str
    content: bytes
    size: int
    timestamp: str
    error_message: Optional[str] = None

    def to_dict(self) -> Dict[str, Any]:
        """Conversion pour API (sans le contenu binaire)"""
        return {
            "success": self.success,
            "format": self.format,
            "filename": self.filename,
            "size": self.size,
            "timestamp": self.timestamp,
            "error_message": self.error_message
        }

# ═══════════════════════════════════════════════════════════════════════════
# CLASSE PRINCIPALE
# ═══════════════════════════════════════════════════════════════════════════

class ExportEngine:
    """
    Moteur d'exportation Universal Pro
    
    Génère des exports dans différents formats (CSV, PDF, JSON, ZIP)
    sans jamais exposer de données sensibles (clés API, machine IDs, seeds).
    
    Principe:
    - Lecture seule des fichiers JSON
    - Masquage automatique données sensibles
    - Support multi-format
    - Compression ZIP optionnelle
    """
    
    def __init__(self):
        """Initialisation du moteur d'export"""
        self.data_path = DATA_PATH
        self.timestamp = datetime.now()
    
    # ═══════════════════════════════════════════════════════════════════════
    # MÉTHODES PUBLIQUES - EXPORT
    # ═══════════════════════════════════════════════════════════════════════
    
    def export_to_csv(self, export_type: str, filters: Optional[Dict[str, Any]] = None) -> ExportResult:
        """
        Export données au format CSV
        
        Args:
            export_type: Type de données (licenses, clients, etc.)
            filters: Filtres optionnels (date_range, status, etc.)
        
        Returns:
            ExportResult avec contenu CSV
        """
        try:
            # Récupération des données
            data = self._get_data(export_type, filters)
            
            if not data:
                return ExportResult(
                    success=False,
                    format="csv",
                    filename="",
                    content=b"",
                    size=0,
                    timestamp=datetime.now().isoformat(),
                    error_message=f"Aucune donnée trouvée pour {export_type}"
                )
            
            # Conversion en CSV
            output = io.StringIO()
            
            if isinstance(data, list) and len(data) > 0:
                # Liste de dictionnaires
                fieldnames = list(data[0].keys())
                writer = csv.DictWriter(output, fieldnames=fieldnames)
                writer.writeheader()
                writer.writerows(data)
            elif isinstance(data, dict):
                # Dictionnaire unique
                fieldnames = list(data.keys())
                writer = csv.DictWriter(output, fieldnames=fieldnames)
                writer.writeheader()
                writer.writerow(data)
            else:
                return ExportResult(
                    success=False,
                    format="csv",
                    filename="",
                    content=b"",
                    size=0,
                    timestamp=datetime.now().isoformat(),
                    error_message="Format de données non supporté"
                )
            
            # Conversion en bytes
            csv_content = output.getvalue().encode('utf-8-sig')  # BOM pour Excel
            filename = self._generate_filename(export_type, "csv")
            
            return ExportResult(
                success=True,
                format="csv",
                filename=filename,
                content=csv_content,
                size=len(csv_content),
                timestamp=datetime.now().isoformat()
            )
        
        except Exception as e:
            return ExportResult(
                success=False,
                format="csv",
                filename="",
                content=b"",
                size=0,
                timestamp=datetime.now().isoformat(),
                error_message=str(e)
            )
    
    def export_to_pdf(self, export_type: str, filters: Optional[Dict[str, Any]] = None) -> ExportResult:
        """
        Export données au format PDF
        
        Args:
            export_type: Type de données
            filters: Filtres optionnels
        
        Returns:
            ExportResult avec contenu PDF
        """
        if not REPORTLAB_AVAILABLE:
            return ExportResult(
                success=False,
                format="pdf",
                filename="",
                content=b"",
                size=0,
                timestamp=datetime.now().isoformat(),
                error_message="Bibliothèque reportlab non installée"
            )
        
        try:
            # Récupération des données
            data = self._get_data(export_type, filters)
            
            if not data:
                return ExportResult(
                    success=False,
                    format="pdf",
                    filename="",
                    content=b"",
                    size=0,
                    timestamp=datetime.now().isoformat(),
                    error_message=f"Aucune donnée trouvée pour {export_type}"
                )
            
            # Génération PDF
            buffer = io.BytesIO()
            doc = SimpleDocTemplate(buffer, pagesize=A4)
            elements = []
            
            # Styles
            styles = getSampleStyleSheet()
            title_style = ParagraphStyle(
                'CustomTitle',
                parent=styles['Heading1'],
                fontSize=24,
                textColor=colors.HexColor('#2c3e50'),
                spaceAfter=30,
                alignment=TA_CENTER
            )
            
            # Titre
            title_text = self._get_export_title(export_type)
            elements.append(Paragraph(title_text, title_style))
            elements.append(Spacer(1, 0.3*inch))
            
            # Métadonnées
            meta_text = f"<b>Date d'export:</b> {datetime.now().strftime('%d/%m/%Y %H:%M')}<br/>"
            meta_text += f"<b>Type:</b> {export_type}<br/>"
            if filters:
                meta_text += f"<b>Filtres:</b> {json.dumps(filters, indent=2)}<br/>"
            elements.append(Paragraph(meta_text, styles['Normal']))
            elements.append(Spacer(1, 0.3*inch))
            
            # Données sous forme de tableau
            if isinstance(data, list) and len(data) > 0:
                # En-têtes
                headers = list(data[0].keys())
                table_data = [headers]
                
                # Lignes
                for item in data:
                    row = [str(item.get(h, "")) for h in headers]
                    table_data.append(row)
                
                # Création tableau
                table = Table(table_data)
                table.setStyle(TableStyle([
                    ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor('#3498db')),
                    ('TEXTCOLOR', (0, 0), (-1, 0), colors.whitesmoke),
                    ('ALIGN', (0, 0), (-1, -1), 'CENTER'),
                    ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
                    ('FONTSIZE', (0, 0), (-1, 0), 10),
                    ('BOTTOMPADDING', (0, 0), (-1, 0), 12),
                    ('BACKGROUND', (0, 1), (-1, -1), colors.beige),
                    ('GRID', (0, 0), (-1, -1), 1, colors.black)
                ]))
                elements.append(table)
            
            elif isinstance(data, dict):
                # Affichage clé-valeur
                for key, value in data.items():
                    text = f"<b>{key}:</b> {value}"
                    elements.append(Paragraph(text, styles['Normal']))
                    elements.append(Spacer(1, 0.1*inch))
            
            # Construction PDF
            doc.build(elements)
            pdf_content = buffer.getvalue()
            filename = self._generate_filename(export_type, "pdf")
            
            return ExportResult(
                success=True,
                format="pdf",
                filename=filename,
                content=pdf_content,
                size=len(pdf_content),
                timestamp=datetime.now().isoformat()
            )
        
        except Exception as e:
            return ExportResult(
                success=False,
                format="pdf",
                filename="",
                content=b"",
                size=0,
                timestamp=datetime.now().isoformat(),
                error_message=str(e)
            )
    
    def export_to_json(self, export_type: str, filters: Optional[Dict[str, Any]] = None) -> ExportResult:
        """
        Export données au format JSON
        
        Args:
            export_type: Type de données
            filters: Filtres optionnels
        
        Returns:
            ExportResult avec contenu JSON
        """
        try:
            # Récupération des données
            data = self._get_data(export_type, filters)
            
            if not data:
                return ExportResult(
                    success=False,
                    format="json",
                    filename="",
                    content=b"",
                    size=0,
                    timestamp=datetime.now().isoformat(),
                    error_message=f"Aucune donnée trouvée pour {export_type}"
                )
            
            # Création enveloppe JSON
            export_data = {
                "export_type": export_type,
                "timestamp": datetime.now().isoformat(),
                "filters": filters or {},
                "data": data
            }
            
            # Conversion JSON
            json_content = json.dumps(export_data, indent=2, ensure_ascii=False).encode('utf-8')
            filename = self._generate_filename(export_type, "json")
            
            return ExportResult(
                success=True,
                format="json",
                filename=filename,
                content=json_content,
                size=len(json_content),
                timestamp=datetime.now().isoformat()
            )
        
        except Exception as e:
            return ExportResult(
                success=False,
                format="json",
                filename="",
                content=b"",
                size=0,
                timestamp=datetime.now().isoformat(),
                error_message=str(e)
            )
    
    def export_to_zip(self, export_type: str, filters: Optional[Dict[str, Any]] = None) -> ExportResult:
        """
        Export données au format ZIP (contient CSV + JSON + PDF)
        
        Args:
            export_type: Type de données
            filters: Filtres optionnels
        
        Returns:
            ExportResult avec contenu ZIP
        """
        try:
            # Génération des 3 formats
            csv_result = self.export_to_csv(export_type, filters)
            json_result = self.export_to_json(export_type, filters)
            pdf_result = self.export_to_pdf(export_type, filters) if REPORTLAB_AVAILABLE else None
            
            # Création archive ZIP
            zip_buffer = io.BytesIO()
            
            with zipfile.ZipFile(zip_buffer, 'w', zipfile.ZIP_DEFLATED) as zip_file:
                # Ajout CSV
                if csv_result.success:
                    zip_file.writestr(csv_result.filename, csv_result.content)
                
                # Ajout JSON
                if json_result.success:
                    zip_file.writestr(json_result.filename, json_result.content)
                
                # Ajout PDF (si disponible)
                if pdf_result and pdf_result.success:
                    zip_file.writestr(pdf_result.filename, pdf_result.content)
                
                # Ajout README
                readme_content = self._generate_readme(export_type, filters)
                zip_file.writestr("README.txt", readme_content.encode('utf-8'))
            
            zip_content = zip_buffer.getvalue()
            filename = self._generate_filename(export_type, "zip")
            
            return ExportResult(
                success=True,
                format="zip",
                filename=filename,
                content=zip_content,
                size=len(zip_content),
                timestamp=datetime.now().isoformat()
            )
        
        except Exception as e:
            return ExportResult(
                success=False,
                format="zip",
                filename="",
                content=b"",
                size=0,
                timestamp=datetime.now().isoformat(),
                error_message=str(e)
            )
    
    # ═══════════════════════════════════════════════════════════════════════
    # MÉTHODES PRIVÉES - DONNÉES
    # ═══════════════════════════════════════════════════════════════════════
    
    def _get_data(self, export_type: str, filters: Optional[Dict[str, Any]] = None) -> Any:
        """
        Récupère les données selon le type d'export
        
        Args:
            export_type: Type de données
            filters: Filtres optionnels
        
        Returns:
            Données formatées (list ou dict)
        """
        if export_type == "licenses":
            return self._get_licenses_data(filters)
        elif export_type == "clients":
            return self._get_clients_data(filters)
        elif export_type == "migrations":
            return self._get_migrations_data(filters)
        elif export_type == "api_keys_status":
            return self._get_api_keys_status_data(filters)
        elif export_type == "projects":
            return self._get_projects_data(filters)
        elif export_type == "history":
            return self._get_history_data(filters)
        elif export_type == "modules_status":
            return self._get_modules_status_data(filters)
        else:
            return []
    
    def _get_licenses_data(self, filters: Optional[Dict[str, Any]] = None) -> List[Dict[str, Any]]:
        """Récupère données licences (masquées)"""
        try:
            with open(LICENSES_FILE, 'r', encoding='utf-8') as f:
                data = json.load(f)
            
            current_license = data.get("current_license", {})
            
            # Masquage des données sensibles
            safe_license = {
                "license_key": self._mask_license_key(current_license.get("license_key", "")),
                "status": current_license.get("status", ""),
                "client_type": current_license.get("client_type", ""),
                "client_name": current_license.get("client_name", ""),
                "current_mode": current_license.get("current_mode", ""),
                "devices_used": current_license.get("devices_used", 0),
                "devices_limit": current_license.get("devices_limit", 0),
                "valid_until": current_license.get("valid_until", ""),
                "created_at": current_license.get("created_at", ""),
                "updated_at": current_license.get("updated_at", "")
            }
            
            return [safe_license]
        
        except Exception as e:
            print(f"[EXPORT ENGINE] Erreur lecture licences: {e}")
            return []
    
    def _get_clients_data(self, filters: Optional[Dict[str, Any]] = None) -> List[Dict[str, Any]]:
        """Récupère données clients (depuis licences)"""
        try:
            with open(LICENSES_FILE, 'r', encoding='utf-8') as f:
                data = json.load(f)
            
            current_license = data.get("current_license", {})
            
            client_data = {
                "client_name": current_license.get("client_name", ""),
                "client_type": current_license.get("client_type", ""),
                "current_mode": current_license.get("current_mode", ""),
                "devices_used": current_license.get("devices_used", 0),
                "devices_limit": current_license.get("devices_limit", 0),
                "status": current_license.get("status", "")
            }
            
            return [client_data]
        
        except Exception as e:
            print(f"[EXPORT ENGINE] Erreur lecture clients: {e}")
            return []
    
    def _get_migrations_data(self, filters: Optional[Dict[str, Any]] = None) -> List[Dict[str, Any]]:
        """Récupère données migrations (placeholder)"""
        # TODO: Implémenter quand système de migrations sera créé
        return [{
            "migration_id": "MIG-001",
            "from_mode": "standard",
            "to_mode": "superior",
            "date": datetime.now().isoformat(),
            "status": "completed"
        }]
    
    def _get_api_keys_status_data(self, filters: Optional[Dict[str, Any]] = None) -> List[Dict[str, Any]]:
        """Récupère statut clés API (JAMAIS les clés elles-mêmes)"""
        try:
            with open(INTEGRATIONS_FILE, 'r', encoding='utf-8') as f:
                data = json.load(f)
            
            api_keys = data.get("api_keys", {})
            modules = data.get("modules", {})
            
            status_list = []
            
            # Statut OpenAI
            openai_data = api_keys.get("openai", {})
            status_list.append({
                "provider": "openai",
                "configured": bool(openai_data.get("key_encrypted")),
                "last_updated": openai_data.get("last_updated", ""),
                "module_active": modules.get("openai", False)
            })
            
            # Statut Secondary
            secondary_data = api_keys.get("secondary", {})
            status_list.append({
                "provider": secondary_data.get("provider_name", "secondary"),
                "configured": bool(secondary_data.get("key_encrypted")),
                "last_updated": secondary_data.get("last_updated", ""),
                "module_active": False
            })
            
            # Statut modules Prestige
            for module_name, is_active in modules.items():
                if module_name not in ["openai"]:
                    status_list.append({
                        "provider": module_name,
                        "configured": is_active,
                        "last_updated": "",
                        "module_active": is_active
                    })
            
            return status_list
        
        except Exception as e:
            print(f"[EXPORT ENGINE] Erreur lecture API keys status: {e}")
            return []
    
    def _get_projects_data(self, filters: Optional[Dict[str, Any]] = None) -> List[Dict[str, Any]]:
        """Récupère données projets"""
        try:
            if not PROJECTS_FILE.exists():
                return []
            
            with open(PROJECTS_FILE, 'r', encoding='utf-8') as f:
                data = json.load(f)
            
            projects = data.get("projects", [])
            
            # Formatage sécurisé
            safe_projects = []
            for project in projects:
                safe_projects.append({
                    "project_id": project.get("project_id", ""),
                    "name": project.get("name", ""),
                    "status": project.get("status", ""),
                    "created_at": project.get("created_at", ""),
                    "updated_at": project.get("updated_at", ""),
                    "exports_count": len(project.get("exports", []))
                })
            
            return safe_projects
        
        except Exception as e:
            print(f"[EXPORT ENGINE] Erreur lecture projets: {e}")
            return []
    
    def _get_history_data(self, filters: Optional[Dict[str, Any]] = None) -> List[Dict[str, Any]]:
        """Récupère historique actions (depuis projets)"""
        try:
            if not PROJECTS_FILE.exists():
                return []
            
            with open(PROJECTS_FILE, 'r', encoding='utf-8') as f:
                data = json.load(f)
            
            projects = data.get("projects", [])
            history = []
            
            for project in projects:
                for export in project.get("exports", []):
                    history.append({
                        "project_id": project.get("project_id", ""),
                        "project_name": project.get("name", ""),
                        "export_id": export.get("export_id", ""),
                        "export_type": export.get("export_type", ""),
                        "timestamp": export.get("timestamp", ""),
                        "status": export.get("status", "")
                    })
            
            return history
        
        except Exception as e:
            print(f"[EXPORT ENGINE] Erreur lecture historique: {e}")
            return []
    
    def _get_modules_status_data(self, filters: Optional[Dict[str, Any]] = None) -> List[Dict[str, Any]]:
        """Récupère statut modules"""
        try:
            with open(INTEGRATIONS_FILE, 'r', encoding='utf-8') as f:
                data = json.load(f)
            
            modules = data.get("modules", {})
            
            modules_list = []
            for module_name, is_active in modules.items():
                modules_list.append({
                    "module": module_name,
                    "active": is_active,
                    "type": "prestige" if module_name in ["anthropic", "google_ai", "azure_openai"] else "standard"
                })
            
            return modules_list
        
        except Exception as e:
            print(f"[EXPORT ENGINE] Erreur lecture modules: {e}")
            return []
    
    # ═══════════════════════════════════════════════════════════════════════
    # MÉTHODES UTILITAIRES
    # ═══════════════════════════════════════════════════════════════════════
    
    def _mask_license_key(self, key: str) -> str:
        """Masque une clé de licence (garde début et fin)"""
        if not key or len(key) < 10:
            return "****-****-****-****"
        
        parts = key.split('-')
        if len(parts) >= 4:
            return f"{parts[0]}-****-****-{parts[-1]}"
        
        return f"{key[:4]}-****-****-{key[-4:]}"
    
    def _generate_filename(self, export_type: str, format: str) -> str:
        """Génère nom de fichier pour export"""
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        return f"universal_pro_{export_type}_{timestamp}.{format}"
    
    def _get_export_title(self, export_type: str) -> str:
        """Retourne titre pour rapport PDF"""
        titles = {
            "licenses": "Rapport des Licences",
            "clients": "Rapport des Clients",
            "migrations": "Rapport des Migrations",
            "api_keys_status": "Statut des Clés API",
            "projects": "Rapport des Projets",
            "history": "Historique des Actions",
            "modules_status": "Statut des Modules"
        }
        return titles.get(export_type, "Rapport Universal Pro")
    
    def _generate_readme(self, export_type: str, filters: Optional[Dict[str, Any]] = None) -> str:
        """Génère README pour archive ZIP"""
        readme = f"""
╔════════════════════════════════════════════════════════════════════════════╗
║                    UNIVERSAL PRO - EXPORT SYSTEM                           ║
╚════════════════════════════════════════════════════════════════════════════╝

Type d'export: {export_type}
Date: {datetime.now().strftime('%d/%m/%Y %H:%M:%S')}
Filtres: {json.dumps(filters, indent=2) if filters else 'Aucun'}

════════════════════════════════════════════════════════════════════════════

CONTENU DE L'ARCHIVE:

1. {self._generate_filename(export_type, 'csv')}
   Format: CSV (Comma-Separated Values)
   Usage: Importation Excel, tableurs
   Encodage: UTF-8 avec BOM

2. {self._generate_filename(export_type, 'json')}
   Format: JSON (JavaScript Object Notation)
   Usage: Traitement programmatique, APIs
   Encodage: UTF-8

3. {self._generate_filename(export_type, 'pdf')}
   Format: PDF (Portable Document Format)
   Usage: Rapport lisible, impression
   {"(Non inclus - reportlab non installé)" if not REPORTLAB_AVAILABLE else ""}

4. README.txt
   Ce fichier

════════════════════════════════════════════════════════════════════════════

SÉCURITÉ:

✓ Aucune clé API en clair
✓ Clés de licence masquées (garde début/fin uniquement)
✓ Aucun machine ID exposé
✓ Aucune donnée cryptographique

════════════════════════════════════════════════════════════════════════════

SUPPORT:

Documentation: EXPORT_SYSTEM.md
Formats: EXPORT_FORMATS_REFERENCE.md
Contact: support@universalpro.ai

════════════════════════════════════════════════════════════════════════════
"""
        return readme

# ═══════════════════════════════════════════════════════════════════════════
# SINGLETON
# ═══════════════════════════════════════════════════════════════════════════

_engine_instance = None

def get_export_engine() -> ExportEngine:
    """Retourne l'instance globale du moteur d'export"""
    global _engine_instance
    if _engine_instance is None:
        _engine_instance = ExportEngine()
    return _engine_instance

# ═══════════════════════════════════════════════════════════════════════════
# TESTS UNITAIRES
# ═══════════════════════════════════════════════════════════════════════════

if __name__ == "__main__":
    print("="*70)
    print("EXPORT ENGINE - Tests Unitaires")
    print("="*70)
    
    engine = get_export_engine()
    
    # Test 1: Export CSV
    print("\n[TEST 1] Export CSV - Licences")
    result = engine.export_to_csv("licenses")
    print(f"✓ Success: {result.success}")
    print(f"✓ Filename: {result.filename}")
    print(f"✓ Size: {result.size} bytes")
    
    # Test 2: Export JSON
    print("\n[TEST 2] Export JSON - API Keys Status")
    result = engine.export_to_json("api_keys_status")
    print(f"✓ Success: {result.success}")
    print(f"✓ Filename: {result.filename}")
    print(f"✓ Size: {result.size} bytes")
    
    # Test 3: Export PDF
    print("\n[TEST 3] Export PDF - Modules")
    result = engine.export_to_pdf("modules_status")
    print(f"✓ Success: {result.success}")
    print(f"✓ Filename: {result.filename}")
    if result.success:
        print(f"✓ Size: {result.size} bytes")
    else:
        print(f"✗ Error: {result.error_message}")
    
    # Test 4: Export ZIP
    print("\n[TEST 4] Export ZIP - Clients")
    result = engine.export_to_zip("clients")
    print(f"✓ Success: {result.success}")
    print(f"✓ Filename: {result.filename}")
    print(f"✓ Size: {result.size} bytes")
    
    print("\n" + "="*70)
    print("Tests terminés ✓")
    print("="*70)
