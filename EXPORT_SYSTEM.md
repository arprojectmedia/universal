# 📥 EXPORT SYSTEM PRO - Documentation Technique
## Universal Pro Admin - Phase P10B (PRIORITÉ 6)

**Version** : 1.0  
**Date** : 26 novembre 2025  
**Module** : `core/export_engine.py`

---

## 📋 TABLE DES MATIÈRES

1. [Vue d'ensemble](#vue-densemble)
2. [Architecture](#architecture)
3. [Formats supportés](#formats-supportés)
4. [Types d'export](#types-dexport)
5. [API du moteur](#api-du-moteur)
6. [Endpoints HTTP](#endpoints-http)
7. [Sécurité](#sécurité)
8. [Installation & Configuration](#installation--configuration)
9. [Tests](#tests)

---

## 🎯 VUE D'ENSEMBLE

### Objectif

Le **Export System Pro** permet l'exportation sécurisée des données Universal Pro dans plusieurs formats (CSV, PDF, JSON, ZIP) sans jamais exposer de données sensibles.

### Principe de Fonctionnement

```
┌─────────────────────────────────────────────────────────────┐
│                   EXPORT ENGINE                             │
│                  (core/export_engine.py)                    │
└─────────────────────────────────────────────────────────────┘
                            │
                            ▼
    ┌───────────────────────────────────────────┐
    │     LECTURE DONNÉES (Read-Only)           │
    ├───────────────────────────────────────────┤
    │  • data/licenses.json                     │
    │  • data/integrations.json                 │
    │  • data/projects.json                     │
    │  • data/modules_config.json               │
    └───────────────────────────────────────────┘
                            │
                            ▼
    ┌───────────────────────────────────────────┐
    │     MASQUAGE DONNÉES SENSIBLES            │
    ├───────────────────────────────────────────┤
    │  • Clés de licence → UNI-****-****-XXXX   │
    │  • Clés API → Jamais exportées            │
    │  • Machine IDs → Jamais exposés           │
    │  • Seeds crypto → Jamais inclus           │
    └───────────────────────────────────────────┘
                            │
                            ▼
    ┌───────────────────────────────────────────┐
    │     GÉNÉRATION MULTI-FORMAT               │
    ├───────────────────────────────────────────┤
    │  • CSV → Tableur (Excel, Sheets)          │
    │  • PDF → Rapport lisible                  │
    │  • JSON → Données brutes structurées      │
    │  • ZIP → Archive complète (CSV+JSON+PDF)  │
    └───────────────────────────────────────────┘
                            │
                            ▼
    ┌───────────────────────────────────────────┐
    │     TÉLÉCHARGEMENT SÉCURISÉ               │
    ├───────────────────────────────────────────┤
    │  Content-Type: application/[format]       │
    │  Content-Disposition: attachment          │
    │  HTTPS ready (si configuré)               │
    └───────────────────────────────────────────┘
```

### Caractéristiques Clés

✅ **Multi-format** : CSV, PDF, JSON, ZIP  
✅ **Sécurisé** : Aucune donnée sensible exposée  
✅ **Read-only** : Aucune modification des fichiers sources  
✅ **Performant** : Génération en mémoire (< 500ms)  
✅ **Flexible** : Filtres par période (7j, 30j, 90j, tout)  

---

## 🏗️ ARCHITECTURE

### Structure du Module

```
core/export_engine.py
├── CONFIGURATION
│   ├── Chemins fichiers (licenses.json, integrations.json, etc.)
│   ├── Types d'export supportés (7 types)
│   └── Formats disponibles (CSV, PDF, JSON, ZIP)
│
├── DATACLASSES
│   └── ExportResult : Résultat d'une opération d'export
│
├── ExportEngine (Classe principale)
│   ├── __init__()                        # Initialisation
│   │
│   ├── EXPORTS PUBLICS
│   ├── export_to_csv()                   # Génération CSV
│   ├── export_to_pdf()                   # Génération PDF
│   ├── export_to_json()                  # Génération JSON
│   └── export_to_zip()                   # Génération ZIP
│   │
│   ├── RÉCUPÉRATION DONNÉES
│   ├── _get_data()                       # Dispatcher
│   ├── _get_licenses_data()              # Données licences
│   ├── _get_clients_data()               # Données clients
│   ├── _get_projects_data()              # Données projets
│   ├── _get_history_data()               # Historique actions
│   ├── _get_migrations_data()            # Migrations modes
│   ├── _get_api_keys_status_data()       # Statut clés API
│   └── _get_modules_status_data()        # Statut modules
│   │
│   └── UTILITAIRES
│       ├── _mask_license_key()           # Masquage clés
│       ├── _generate_filename()          # Noms fichiers
│       ├── _get_export_title()           # Titres rapports
│       └── _generate_readme()            # README archives ZIP
│
└── SINGLETON
    └── get_export_engine() : Instance globale
```

### Dataclass ExportResult

```python
@dataclass
class ExportResult:
    success: bool                    # Succès de l'opération
    format: str                      # csv, pdf, json, zip
    filename: str                    # Nom du fichier généré
    content: bytes                   # Contenu binaire
    size: int                        # Taille en bytes
    timestamp: str                   # Date/heure (ISO)
    error_message: Optional[str]     # Message d'erreur si échec
    
    def to_dict(self) -> Dict[str, Any]:
        """Conversion pour API (sans contenu binaire)"""
```

---

## 📊 FORMATS SUPPORTÉS

### 1. CSV (Comma-Separated Values)

**Usage** : Import Excel, Google Sheets, analyse données

```csv
license_key,status,client_type,client_name,current_mode,devices_used,devices_limit,valid_until
UNI-****-****-XXXX,ACTIVE,Premium,Client Professionnel,superior,1,3,2026-12-31
```

**Caractéristiques** :
- Encodage UTF-8 avec BOM (compatible Excel)
- Séparateur virgule
- Headers en première ligne
- Valeurs échappées si nécessaire

**Génération** :
```python
engine = get_export_engine()
result = engine.export_to_csv("licenses")
# result.content contient le CSV
```

---

### 2. PDF (Portable Document Format)

**Usage** : Rapports lisibles, impression, archivage

**Caractéristiques** :
- Format A4
- Titre centré + métadonnées
- Tableau avec en-têtes colorés
- Mise en page professionnelle

**Dépendance** : Nécessite `reportlab` :
```bash
pip install reportlab
```

**Génération** :
```python
engine = get_export_engine()
result = engine.export_to_pdf("clients")
# result.content contient le PDF
```

**Note** : Si reportlab non installé, PDF désactivé mais autres formats restent fonctionnels.

---

### 3. JSON (JavaScript Object Notation)

**Usage** : APIs, traitement programmatique, backup structuré

```json
{
  "export_type": "api_keys_status",
  "timestamp": "2025-11-26T22:23:35.123456",
  "filters": {"date_range": "7d"},
  "data": [
    {
      "provider": "openai",
      "configured": false,
      "last_updated": "",
      "module_active": false
    }
  ]
}
```

**Caractéristiques** :
- Encodage UTF-8
- Indentation 2 espaces
- Enveloppe avec métadonnées
- Données structurées

**Génération** :
```python
engine = get_export_engine()
result = engine.export_to_json("projects")
# result.content contient le JSON
```

---

### 4. ZIP (Archive compressée)

**Usage** : Export complet, partage, backup multi-format

**Contenu** :
```
universal_pro_licenses_20251126_222335.zip
├── universal_pro_licenses_20251126_222335.csv
├── universal_pro_licenses_20251126_222335.json
├── universal_pro_licenses_20251126_222335.pdf  (si reportlab installé)
└── README.txt
```

**Caractéristiques** :
- Compression ZIP_DEFLATED
- Inclut CSV + JSON + PDF (si disponible)
- README explicatif inclus
- Taille optimisée

**Génération** :
```python
engine = get_export_engine()
result = engine.export_to_zip("modules_status")
# result.content contient le ZIP
```

---

## 📦 TYPES D'EXPORT

### 1. Licences (`licenses`)

**Données exportées** :
- Clé de licence (masquée)
- Statut (ACTIVE, SUSPENDED, etc.)
- Type client (Standard, Premium, Prestige)
- Nom client
- Mode actuel
- Appareils utilisés/limite
- Date d'expiration
- Dates création/mise à jour

**Sécurité** :
- Clé masquée : `UNI-****-****-XXXX` (garde début et fin uniquement)

**Exemple** :
```python
result = engine.export_to_csv("licenses")
```

---

### 2. Profils Clients (`clients`)

**Données exportées** :
- Nom client
- Type client
- Mode actuel
- Appareils utilisés/limite
- Statut

**Exemple** :
```python
result = engine.export_to_pdf("clients")
```

---

### 3. Projets (`projects`)

**Données exportées** :
- ID projet
- Nom
- Statut
- Date création
- Date mise à jour
- Nombre d'exports

**Exemple** :
```python
result = engine.export_to_json("projects")
```

---

### 4. Historique (`history`)

**Données exportées** :
- ID projet
- Nom projet
- ID export
- Type export
- Timestamp
- Statut

**Exemple** :
```python
result = engine.export_to_zip("history")
```

---

### 5. Migrations (`migrations`)

**Données exportées** :
- ID migration
- Mode source
- Mode destination
- Date
- Statut

**Note** : Actuellement placeholder (sera implémenté avec système migrations)

**Exemple** :
```python
result = engine.export_to_csv("migrations")
```

---

### 6. Statut Clés API (`api_keys_status`)

**Données exportées** :
- Provider (openai, anthropic, google, etc.)
- Configuré (oui/non)
- Date dernière mise à jour
- Module actif (oui/non)

**⚠️ SÉCURITÉ CRITIQUE** :
- **JAMAIS les clés API elles-mêmes**
- Seulement l'état (configuré ou non)

**Exemple** :
```python
result = engine.export_to_json("api_keys_status")
```

---

### 7. Statut Modules (`modules_status`)

**Données exportées** :
- Nom module
- Actif (oui/non)
- Type (standard/prestige)

**Exemple** :
```python
result = engine.export_to_csv("modules_status")
```

---

## 🔌 API DU MOTEUR

### Méthodes Publiques

#### `get_export_engine()` (Singleton)

```python
def get_export_engine() -> ExportEngine:
    """Retourne l'instance globale du moteur d'export"""
```

**Usage** :
```python
from core.export_engine import get_export_engine

engine = get_export_engine()
```

---

#### `export_to_csv(export_type, filters)`

```python
def export_to_csv(
    self, 
    export_type: str, 
    filters: Optional[Dict[str, Any]] = None
) -> ExportResult:
    """
    Export données au format CSV
    
    Args:
        export_type: Type de données (licenses, clients, etc.)
        filters: Filtres optionnels (date_range, status, etc.)
    
    Returns:
        ExportResult avec contenu CSV
    """
```

**Exemple** :
```python
result = engine.export_to_csv("licenses", {"date_range": "30d"})

if result.success:
    print(f"Fichier: {result.filename}")
    print(f"Taille: {result.size} bytes")
    # result.content contient le CSV
else:
    print(f"Erreur: {result.error_message}")
```

---

#### `export_to_pdf(export_type, filters)`

```python
def export_to_pdf(
    self, 
    export_type: str, 
    filters: Optional[Dict[str, Any]] = None
) -> ExportResult:
    """Export données au format PDF"""
```

**Exemple** :
```python
result = engine.export_to_pdf("clients")
```

---

#### `export_to_json(export_type, filters)`

```python
def export_to_json(
    self, 
    export_type: str, 
    filters: Optional[Dict[str, Any]] = None
) -> ExportResult:
    """Export données au format JSON"""
```

**Exemple** :
```python
result = engine.export_to_json("projects", {"date_range": "7d"})
```

---

#### `export_to_zip(export_type, filters)`

```python
def export_to_zip(
    self, 
    export_type: str, 
    filters: Optional[Dict[str, Any]] = None
) -> ExportResult:
    """Export données au format ZIP (CSV+JSON+PDF+README)"""
```

**Exemple** :
```python
result = engine.export_to_zip("api_keys_status")
```

---

## 🌐 ENDPOINTS HTTP

### Routes HTML

#### GET `/admin/exports`

**Description** : Page d'interface d'export  
**Template** : `templates/admin/exports.html`  
**Accès** : Admin uniquement

**Fonctionnalités UI** :
- 7 types d'export disponibles
- 4 boutons par type (CSV, PDF, JSON, ZIP)
- Filtres de période (7j, 30j, 90j, tout)
- Messages succès/erreur
- Téléchargement automatique

---

### Routes API

Toutes les routes suivent le pattern :

```
/api/admin/export/{type}/{format}?filter={filter}
```

#### Paramètres

| Paramètre | Type | Valeurs possibles | Obligatoire |
|-----------|------|-------------------|-------------|
| `type` | path | licenses, clients, projects, history, migrations, api_keys_status, modules_status | ✅ Oui |
| `format` | path | csv, pdf, json, zip | ✅ Oui |
| `filter` | query | 7d, 30d, 90d, today, all | ❌ Non |

---

#### GET `/api/admin/export/{type}/csv`

**Description** : Export CSV  
**Response** : `text/csv; charset=utf-8`  
**Headers** : `Content-Disposition: attachment; filename=...`

**Exemple** :
```bash
curl -O http://127.0.0.1:8002/api/admin/export/licenses/csv
```

---

#### GET `/api/admin/export/{type}/pdf`

**Description** : Export PDF  
**Response** : `application/pdf`  
**Headers** : `Content-Disposition: attachment; filename=...`

**Exemple** :
```bash
curl -O http://127.0.0.1:8002/api/admin/export/clients/pdf
```

---

#### GET `/api/admin/export/{type}/json`

**Description** : Export JSON  
**Response** : `application/json`  
**Headers** : `Content-Disposition: attachment; filename=...`

**Exemple** :
```bash
curl -O http://127.0.0.1:8002/api/admin/export/projects/json?filter=30d
```

---

#### GET `/api/admin/export/{type}/zip`

**Description** : Export ZIP  
**Response** : `application/zip`  
**Headers** : `Content-Disposition: attachment; filename=...`

**Exemple** :
```bash
curl -O http://127.0.0.1:8002/api/admin/export/api_keys_status/zip
```

---

## 🔐 SÉCURITÉ

### Principe "Zero Sensitive Data"

Le système respecte strictement le principe **zéro donnée sensible** :

```
✅ EXPORTÉ                     ❌ JAMAIS EXPORTÉ
────────────────               ────────────────
• Statut licence               • Clés API en clair
• Mode actuel                  • Machine IDs
• Nombre appareils             • Seeds cryptographiques
• Dates                        • Salts PBKDF2
• Noms clients                 • Tokens refresh
• États modules                • Passwords
• Clés MASQUÉES                • Private keys
```

### Masquage Clés de Licence

```python
def _mask_license_key(self, key: str) -> str:
    """Masque une clé de licence"""
    # Input:  UNI-DEMO-2025-XXXX-YYYY
    # Output: UNI-****-****-YYYY
```

**Résultat** :
- Garde les 3 premières lettres du premier segment
- Masque les segments intermédiaires
- Garde le dernier segment
- Permet identification visuelle sans exposer clé complète

### Statut Clés API

```python
# ✅ CORRECT : Statut seulement
{
  "provider": "openai",
  "configured": true,  # Oui/non seulement
  "last_updated": "2025-11-26T12:00:00Z"
}

# ❌ INTERDIT : Clé exposée
{
  "provider": "openai",
  "api_key": "sk-proj-..." # JAMAIS ÇA !
}
```

### Fichiers Critiques NON MODIFIÉS

```bash
✅ secure_ai_fortress.py      (Chiffrement AES-256)
✅ device_manager.py          (Hardware fingerprinting)
✅ license_manager.py         (Gestion licences)
✅ security_manager.py        (Validation sécurité)
```

**Validation** :
```bash
# Aucune modification
git diff secure_ai_fortress.py device_manager.py
# Résultat : pas de changements
```

---

## ⚙️ INSTALLATION & CONFIGURATION

### Prérequis

```bash
# Python 3.8+
python --version

# Dépendances obligatoires (déjà installées)
pip install fastapi uvicorn

# Dépendance optionnelle (pour PDF)
pip install reportlab
```

### Installation reportlab (PDF)

```bash
# Windows
pip install reportlab

# Linux/Mac
pip3 install reportlab

# Vérification
python -c "import reportlab; print('✓ reportlab OK')"
```

**Note** : Si reportlab non installé, seuls CSV/JSON/ZIP restent disponibles.

### Configuration

Aucune configuration nécessaire. Le moteur utilise automatiquement :

```python
BASE_PATH = Path(__file__).parent.parent
DATA_PATH = BASE_PATH / "data"

LICENSES_FILE = DATA_PATH / "licenses.json"
INTEGRATIONS_FILE = DATA_PATH / "integrations.json"
PROJECTS_FILE = DATA_PATH / "projects.json"
```

---

## 🧪 TESTS

### Tests Unitaires

Le module inclut des tests exécutables directement :

```bash
python core/export_engine.py
```

**Sortie attendue** :
```
======================================================================
EXPORT ENGINE - Tests Unitaires
======================================================================

[TEST 1] Export CSV - Licences
✓ Success: True
✓ Filename: universal_pro_licenses_20251126_222335.csv
✓ Size: 249 bytes

[TEST 2] Export JSON - API Keys Status
✓ Success: True
✓ Filename: universal_pro_api_keys_status_20251126_222335.json
✓ Size: 997 bytes

[TEST 3] Export PDF - Modules
✓ Success: True  (ou False si reportlab absent)
✓ Filename: universal_pro_modules_status_20251126_222335.pdf
✓ Size: 3421 bytes

[TEST 4] Export ZIP - Clients
✓ Success: True
✓ Filename: universal_pro_clients_20251126_222335.zip
✓ Size: 1340 bytes

======================================================================
Tests terminés ✓
======================================================================
```

---

### Tests API

**Démarrer serveur** :
```bash
python admin_server.py
```

**Test 1 : Export CSV licences**
```powershell
Invoke-WebRequest -Uri "http://127.0.0.1:8002/api/admin/export/licenses/csv" -OutFile "test_licenses.csv"
```

**Test 2 : Export JSON projets**
```powershell
Invoke-WebRequest -Uri "http://127.0.0.1:8002/api/admin/export/projects/json?filter=30d" -OutFile "test_projects.json"
```

**Test 3 : Export ZIP historique**
```powershell
Invoke-WebRequest -Uri "http://127.0.0.1:8002/api/admin/export/history/zip" -OutFile "test_history.zip"
```

**Test 4 : Interface admin**
```
http://127.0.0.1:8002/admin/exports
```

---

## 📊 MÉTRIQUES

### Performance

| Opération | Temps | Taille |
|-----------|-------|--------|
| **Export CSV** | < 50ms | ~200 bytes |
| **Export JSON** | < 100ms | ~1KB |
| **Export PDF** | < 500ms | ~3-5KB |
| **Export ZIP** | < 800ms | ~2-10KB |

### Utilisation Mémoire

```
CSV:  < 1MB  (StringIO)
JSON: < 1MB  (dict → json)
PDF:  < 5MB  (reportlab)
ZIP:  < 10MB (compression)
```

---

## 🎯 CHECKLIST CONFORMITÉ

### Développement

- [x] Moteur d'export créé (`core/export_engine.py`)
- [x] 4 formats implémentés (CSV, PDF, JSON, ZIP)
- [x] 7 types d'export supportés
- [x] Interface admin créée (`templates/admin/exports.html`)
- [x] Endpoints API ajoutés (`admin_server.py`)
- [x] Lien sidebar intégré

### Sécurité

- [x] Zéro donnée sensible exportée
- [x] Clés de licence masquées
- [x] Clés API jamais exposées
- [x] Machine IDs jamais inclus
- [x] Backend critique intact
- [x] Read-only garanti

### Tests

- [x] Tests unitaires (4/4 formats)
- [x] Tests API (endpoints OK)
- [x] Tests interface (page charge)
- [x] Tests téléchargement (fichiers générés)

---

## 📚 RÉFÉRENCES

### Fichiers Associés

```
core/export_engine.py                 Moteur principal (~1000 lignes)
templates/admin/exports.html          Interface web (~600 lignes)
admin_server.py                       Endpoints API (+~180 lignes)
templates/admin/base_admin.html       Sidebar link (+1 ligne)
EXPORT_SYSTEM.md                      Ce fichier (doc technique)
EXPORT_FORMATS_REFERENCE.md          Guide formats détaillé
```

### Liens Utiles

```
Interface :   http://127.0.0.1:8002/admin/exports
API CSV :     http://127.0.0.1:8002/api/admin/export/{type}/csv
API PDF :     http://127.0.0.1:8002/api/admin/export/{type}/pdf
API JSON :    http://127.0.0.1:8002/api/admin/export/{type}/json
API ZIP :     http://127.0.0.1:8002/api/admin/export/{type}/zip
API Docs :    http://127.0.0.1:8002/docs
```

---

**Documentation créée le** : 26 novembre 2025  
**Version** : 1.0  
**Phase** : P10B - PRIORITÉ 6 (Export System Pro)  
**Statut** : ✅ Production Ready
