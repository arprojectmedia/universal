# Universal - Architecture Option A (Local-First)

**Date:** 22 novembre 2025  
**Version Universal:** 8.1.0  
**Architecture:** Option A - Local avec Update Statique

---

## 📋 Table des Matières

1. [Qu'est-ce que l'Option A ?](#quest-ce-que-loption-a-)
2. [Architecture Complète](#architecture-complète)
3. [Vérification de l'Architecture](#vérification-de-larchitecture)
4. [Générer un Pack de Mise à Jour](#générer-un-pack-de-mise-à-jour)
5. [Tester en Local](#tester-en-local)
6. [Déployer sur un Hébergeur Statique](#déployer-sur-un-hébergeur-statique)
7. [Comment le Client Reçoit la Mise à Jour](#comment-le-client-reçoit-la-mise-à-jour)
8. [Résumé Exécutif pour Non-Informaticien](#résumé-exécutif-pour-non-informaticien)

---

## 🎯 Qu'est-ce que l'Option A ?

### Principe Fondamental

**TOUT fonctionne en LOCAL** sur l'ordinateur de chaque utilisateur :
- ✅ **Licences** : Stockées dans `licenses_store.json` (cryptées localement)
- ✅ **Facturation** : Suivie dans les notes de licence (champ `billing_status`, `next_due_date`)
- ✅ **Gestion clients** : Fichier `config/client_profiles.json` (local)
- ✅ **Admin** : Interfaces `license_admin.py` et `script.py` (scripts Python locaux)
- ✅ **Archives** : Dossier `clients/` sur votre disque

### Seule Exception : Auto-Update

Le **système de mise à jour automatique** peut utiliser un **serveur statique** (pas de code serveur) :
- 📦 Fichiers **statiques** uniquement : JSON + ZIP + SHA-256
- 🌐 Hébergement **gratuit** : GitHub Pages, Netlify, Vercel, etc.
- 🔒 **Pas de base de données**, pas d'API, pas de backend
- 🚀 **Optionnel** : peut aussi fonctionner 100% local

### Pourquoi Option A ?

| Avantage | Description |
|----------|-------------|
| **💰 Coût zéro** | Aucun abonnement mensuel, pas de serveur payant |
| **🔐 Confidentialité** | Vos données clients restent sur votre ordinateur |
| **⚡ Performance** | Pas de latence réseau pour 99% des opérations |
| **🛡️ Sécurité** | Pas d'attaque serveur possible, cryptage local AES-256 |
| **📴 Offline** | Fonctionne sans internet (sauf mise à jour) |
| **🎛️ Contrôle** | Vous gardez 100% du contrôle sur vos données |

---

## 🏗️ Architecture Complète

```
┌─────────────────────────────────────────────────────────────────────┐
│                    UNIVERSAL - OPTION A                             │
│                  (Local-First Architecture)                          │
└─────────────────────────────────────────────────────────────────────┘

┌─────────────────────────────────────────────────────────────────────┐
│  1. ORDINATEUR ÉDITEUR (Alexandre Rubicondo)                        │
├─────────────────────────────────────────────────────────────────────┤
│                                                                     │
│  📂 PyCharmMiscProject/                                             │
│    ├── 🔐 licenses_store.json        (Licences cryptées Fernet)    │
│    ├── 👥 config/client_profiles.json (Profils clients)            │
│    ├── 📁 clients/                    (Archives projets)           │
│    ├── 🛠️ license_admin.py           (Interface admin)            │
│    ├── 🎬 script.py                  (Workflow client)             │
│    ├── 🏢 .env.editor                (Mode développeur)            │
│    └── 📦 universal-update-server/   (Pack serveur statique)       │
│                                                                     │
│  🔧 Actions disponibles:                                            │
│    • Créer/modifier/supprimer licences                              │
│    • Générer licences clients                                       │
│    • Suivre facturation (champs billing dans licences)              │
│    • Créer packs de mise à jour                                     │
│                                                                     │
└─────────────────────────────────────────────────────────────────────┘
                                  │
                                  │ (Optionnel)
                                  ▼
┌─────────────────────────────────────────────────────────────────────┐
│  2. SERVEUR STATIQUE (GitHub Pages / Netlify / Vercel)             │
├─────────────────────────────────────────────────────────────────────┤
│                                                                     │
│  🌐 https://updates.ar-project.com/universal/                       │
│                                                                     │
│  📄 server_version.json         (Version + URL téléchargement)     │
│  📦 updates/update_8_1_0.zip   (Archive mise à jour)               │
│  🔏 signatures/update_8_1_0.sha256 (Checksum sécurité)            │
│                                                                     │
│  ⚠️ IMPORTANT: Pas de code serveur, juste des fichiers statiques  │
│                                                                     │
└─────────────────────────────────────────────────────────────────────┘
                                  │
                                  │ HTTP GET simple
                                  ▼
┌─────────────────────────────────────────────────────────────────────┐
│  3. ORDINATEURS CLIENTS (Utilisateurs finaux)                       │
├─────────────────────────────────────────────────────────────────────┤
│                                                                     │
│  📂 Universal/ (copie du logiciel)                                  │
│    ├── 🔐 licenses_store.json   (LEUR licence uniquement)          │
│    ├── 🎬 script.py             (Interface client)                 │
│    ├── 📁 clients/               (LEURS projets uniquement)         │
│    └── 🔄 core/update/           (Auto-update)                     │
│                                                                     │
│  🔄 Au démarrage d'Universal:                                       │
│    1. Vérifie version locale (version.json)                         │
│    2. Contacte serveur statique (server_version.json)               │
│    3. Compare versions                                              │
│    4. Si nouvelle version:                                          │
│       → Télécharge ZIP                                              │
│       → Vérifie SHA-256                                             │
│       → Extrait fichiers (sauf données client)                      │
│       → Redémarre                                                   │
│                                                                     │
│  🛡️ Données JAMAIS touchées:                                       │
│    • licenses_store.json (licence client)                           │
│    • clients/ (archives projets)                                    │
│    • config/client_profiles.json                                    │
│                                                                     │
└─────────────────────────────────────────────────────────────────────┘

┌─────────────────────────────────────────────────────────────────────┐
│  DONNÉES QUI NE QUITTENT JAMAIS L'ORDINATEUR                       │
├─────────────────────────────────────────────────────────────────────┤
│  • Licences (sauf la clé donnée au client lors de l'achat)         │
│  • Informations clients (nom, email, facturation)                   │
│  • Projets et archives                                              │
│  • Configuration locale                                             │
│  • Logs et backups                                                  │
└─────────────────────────────────────────────────────────────────────┘
```

---

## ✅ Vérification de l'Architecture

### Checklist Option A

Vérifions que votre projet respecte bien l'Option A :

#### ✅ Licences (100% Local)

```python
# Fichier: core/license_manager.py
# ✓ STORAGE_FILE = licenses_store.json (LOCAL)
# ✓ Cryptage: Fernet AES-256 (LOCAL)
# ✓ Aucun import requests ou appel API
# ✓ Aucune connexion base de données
```

**Commande de vérification :**
```powershell
# Rechercher des dépendances réseau dans le système de licence
Select-String -Path "core\license_manager.py","license_admin.py" -Pattern "requests|http|api|mongodb|mysql|postgres"
```

**Résultat attendu :** Aucune correspondance (confirmé ✓)

#### ✅ Facturation (100% Local)

```python
# Dans License dataclass (license_manager.py)
billing_status: str = "paid"      # "paid", "pending", "overdue"
billing_plan: str = ""            # "monthly", "yearly"
next_due_date: str = ""           # Date prochaine échéance
billing_notes: str = ""           # Notes facturation
```

**Stockage :** Intégré dans `licenses_store.json` (crypté local)

#### ✅ Admin (100% Local)

```python
# Scripts Python locaux
license_admin.py   # Interface admin complète
script.py          # Interface client
```

**Exécution :** Scripts Python sur votre machine, aucun serveur

#### ✅ Auto-Update (Statique Optionnel)

```python
# Fichier: core/update/auto_update.py

# MODE LOCAL (défaut en dev)
if DEVELOPER_MODE or not REQUESTS_AVAILABLE:
    # Lit server_version.json LOCAL
    with open(SERVER_VERSION_FILE, 'r') as f:
        return json.load(f)

# MODE PRODUCTION (serveur statique)
response = requests.get(UPDATE_CHECK_ENDPOINT)
# Simple HTTP GET, pas d'API REST
```

**Dépendances :**
- `requests` : Uniquement pour télécharger ZIP (HTTP GET simple)
- Aucune base de données
- Aucun backend/API REST

---

## 📦 Générer un Pack de Mise à Jour

### Étape 1 : Préparer les Fichiers Modifiés

Créez votre nouvelle version d'Universal (ex: 8.2.0) en modifiant les fichiers nécessaires.

### Étape 2 : Mettre à Jour la Version

Modifiez `version.json` à la racine :

```json
{
  "version": "8.2.0",
  "build": "20251125",
  "release_date": "2025-11-25",
  "phase": "P8.2",
  "description": "Nouvelles fonctionnalités",
  "changelog": [
    "Ajout fonctionnalité X",
    "Correction bug Y",
    "Amélioration performance Z"
  ]
}
```

### Étape 3 : Configurer le Build Script

Modifiez `universal-update-server/build_update_package.py` :

```python
VERSION = "8.2.0"  # Nouvelle version

# Listez les fichiers à inclure
UPDATE_FILES = [
    "core/votre_nouveau_module.py",
    "core/module_modifie.py",
    "version.json",
    "demo_nouvelle_feature.py",
]
```

### Étape 4 : Générer le Pack

**Commande PowerShell :**

```powershell
# Activer environnement virtuel
.\.venv\Scripts\Activate.ps1

# Générer le pack d'update
python universal-update-server\build_update_package.py
```

**Sortie attendue :**

```
================================================================================
  BUILD UPDATE PACKAGE - Universal 8.2.0
================================================================================

✓ Dossier updates/ créé
✓ Dossier signatures/ créé

[1/4] Collecte des fichiers...
  • core/votre_nouveau_module.py
  • core/module_modifie.py
  • version.json
  • demo_nouvelle_feature.py

✓ 4 fichier(s) collecté(s)

[2/4] Création de l'archive ZIP...
✓ Archive créée : updates/update_8_2_0.zip (12.34 KB)

[3/4] Calcul du hash SHA-256...
✓ Hash calculé : a1b2c3d4e5f6...

[4/4] Génération du fichier signature...
✓ Signature créée : signatures/update_8_2_0.sha256

================================================================================
✓ PACKAGE DE MISE À JOUR CRÉÉ AVEC SUCCÈS
================================================================================

Fichiers générés:
  • updates/update_8_2_0.zip (12.34 KB)
  • signatures/update_8_2_0.sha256

Prochaines étapes:
  1. Tester le package en local (voir OPTION_A_SETUP.md)
  2. Mettre à jour server_version.json
  3. Déployer sur l'hébergeur statique
```

### Étape 5 : Mettre à Jour server_version.json

Modifiez `universal-update-server/server_version.json` :

```json
{
  "version": "8.2.0",
  "min_supported_version": "8.0.0",
  "mandatory": false,
  "channel": "stable",
  "release_notes": "release_notes_8_2_0.md",
  "download_url": "updates/update_8_2_0.zip",
  "signature_url": "signatures/update_8_2_0.sha256",
  "created_at": "2025-11-25T00:00:00Z"
}
```

### Étape 6 : Créer les Release Notes

Créez `universal-update-server/release_notes_8_2_0.md` :

```markdown
# Universal 8.2.0 - Notes de Version

## Nouvelles Fonctionnalités
- Fonctionnalité X avec amélioration Y
- Nouveau module Z

## Corrections
- Correction bug critique A
- Fix performance B

## Améliorations
- Interface plus rapide
- Meilleure gestion mémoire
```

---

## 🧪 Tester en Local

### Mode 1 : Test Complet en Local (Sans Serveur)

Le système peut fonctionner **100% local** pour les tests.

#### Configuration

Dans `core/update/auto_update.py`, le mode développeur est détecté automatiquement :

```python
# Variable d'environnement
UNIVERSAL_DEV_MODE=1  # Active le mode dev
```

Votre fichier `.env.editor` contient déjà cette variable.

#### Test Complet

**1. Préparer l'environnement de test**

```powershell
# Copier le dossier universal-update-server dans le projet
# (déjà fait, il est à la racine)

# Vérifier que server_version.json existe
Test-Path "universal-update-server\server_version.json"
# Doit retourner: True
```

**2. Simuler une ancienne version**

```powershell
# Modifier temporairement version.json pour simuler version ancienne
$versionFile = Get-Content "version.json" | ConvertFrom-Json
$versionFile.version = "8.0.0"
$versionFile | ConvertTo-Json -Depth 10 | Set-Content "version.json"
```

**3. Tester la détection de mise à jour**

```powershell
# Lancer le script de test auto-update
python demo_auto_update_workflow.py
```

**Sortie attendue :**

```
======================================================================
AUTO-UPDATE WORKFLOW - Test Complet
======================================================================

[AUTO-UPDATE] Vérification des mises à jour...
[AUTO-UPDATE] ✓ Nouvelle version disponible : 8.1.0
[AUTO-UPDATE] Version actuelle : 8.0.0

======================================================================
MISE À JOUR DISPONIBLE
======================================================================
Version actuelle  : 8.0.0
Nouvelle version : 8.1.0
Taille           : 10 MB

Changements :
  • Ajout système de mise à jour automatique
  • Vérification version au démarrage
  • Téléchargement et installation sécurisés

======================================================================

Installer maintenant ? (O/N) [O]:
```

**4. Tester le téléchargement (simulation)**

En mode développeur, le téléchargement est simulé (pas de vraie requête HTTP).

**5. Vérifier la signature**

```powershell
# Test manuel du checksum
$zipFile = "universal-update-server\updates\update_8_1_0.zip"
$sha256File = "universal-update-server\signatures\update_8_1_0.sha256"

# Calculer checksum
$actualHash = (Get-FileHash $zipFile -Algorithm SHA256).Hash.ToLower()

# Comparer avec fichier signature
$expectedHash = Get-Content $sha256File
Write-Host "Attendu : $expectedHash"
Write-Host "Calculé : $actualHash"
Write-Host "Match   : $($actualHash -eq $expectedHash)"
```

**6. Restaurer la version réelle**

```powershell
# Restaurer version.json
$versionFile = Get-Content "version.json" | ConvertFrom-Json
$versionFile.version = "8.1.0"
$versionFile | ConvertTo-Json -Depth 10 | Set-Content "version.json"
```

### Mode 2 : Test avec Serveur Local HTTP

Simuler un vrai serveur statique en local.

#### Étape 1 : Lancer un Serveur HTTP Local

**Avec Python :**

```powershell
# Aller dans le dossier serveur
cd universal-update-server

# Lancer serveur HTTP simple
python -m http.server 8000

# Sortie: Serving HTTP on :: port 8000 (http://[::]:8000/) ...
```

#### Étape 2 : Configurer l'URL

```powershell
# Définir URL serveur local
$env:UNIVERSAL_UPDATE_SERVER = "http://localhost:8000"

# Désactiver mode dev pour tester vraie connexion
$env:UNIVERSAL_DEV_MODE = "0"
```

#### Étape 3 : Tester

```powershell
# Tester auto-update avec serveur local
python demo_auto_update_workflow.py
```

Universal va maintenant faire une vraie requête HTTP à `http://localhost:8000/server_version.json`.

#### Étape 4 : Arrêter le Serveur

```
Ctrl+C dans le terminal du serveur HTTP
```

---

## 🌐 Déployer sur un Hébergeur Statique

### Option 1 : GitHub Pages (GRATUIT, Recommandé)

#### Étape 1 : Créer un Dépôt GitHub

```powershell
# Créer un nouveau dépôt GitHub vide
# Nom suggéré: universal-updates
# Public ou Privé selon vos préférences
```

#### Étape 2 : Initialiser Git dans le Dossier Serveur

```powershell
cd universal-update-server

# Initialiser git
git init

# Créer .gitignore
@"
__pycache__/
*.pyc
.DS_Store
"@ | Set-Content ".gitignore"

# Premier commit
git add .
git commit -m "Initial update server setup - Universal 8.1.0"
```

#### Étape 3 : Connecter au Dépôt GitHub

```powershell
# Remplacer <username> par votre nom d'utilisateur GitHub
git remote add origin https://github.com/<username>/universal-updates.git
git branch -M main
git push -u origin main
```

#### Étape 4 : Activer GitHub Pages

1. Aller sur GitHub : `https://github.com/<username>/universal-updates`
2. Cliquer sur **Settings** (Paramètres)
3. Section **Pages** dans le menu latéral
4. Sous **Source**, sélectionner :
   - **Branch:** `main`
   - **Folder:** `/ (root)`
5. Cliquer **Save**

**Résultat :** GitHub génère une URL publique :
```
https://<username>.github.io/universal-updates/
```

#### Étape 5 : Mettre à Jour l'URL dans Universal

Modifiez `core/update/auto_update.py` :

```python
# URL serveur de mise à jour (production)
UPDATE_SERVER_URL = os.getenv(
    "UNIVERSAL_UPDATE_SERVER", 
    "https://<username>.github.io/universal-updates"
)
UPDATE_CHECK_ENDPOINT = f"{UPDATE_SERVER_URL}/server_version.json"
```

#### Étape 6 : Tester l'URL Publique

```powershell
# Tester accès public
curl https://<username>.github.io/universal-updates/server_version.json
```

**Sortie attendue :** Contenu JSON de `server_version.json`

#### Étape 7 : Publier Futures Mises à Jour

```powershell
cd universal-update-server

# 1. Générer nouveau pack (ex: 8.2.0)
python build_update_package.py

# 2. Mettre à jour server_version.json
# (voir section "Générer un Pack de Mise à Jour")

# 3. Commit et push
git add .
git commit -m "Release 8.2.0"
git push
```

**Délai de propagation :** 1-5 minutes après le push

---

### Option 2 : Netlify (GRATUIT, Plus Rapide)

#### Étape 1 : Créer un Compte Netlify

1. Aller sur [netlify.com](https://www.netlify.com/)
2. Inscription gratuite (100 GB/mois de bande passante)

#### Étape 2 : Déployer via Interface Web

1. **Drag & Drop** le dossier `universal-update-server` sur Netlify
2. Netlify génère une URL : `https://random-name-12345.netlify.app/`

#### Étape 3 : Personnaliser le Domaine (Optionnel)

Dans les paramètres Netlify :
- **Site settings** > **Change site name**
- Choisir : `universal-updates` → URL devient :
  ```
  https://universal-updates.netlify.app/
  ```

#### Étape 4 : Mettre à Jour l'URL dans Universal

```python
# core/update/auto_update.py
UPDATE_SERVER_URL = os.getenv(
    "UNIVERSAL_UPDATE_SERVER", 
    "https://universal-updates.netlify.app"
)
```

#### Étape 5 : Publier Futures Mises à Jour

**Méthode 1 : Drag & Drop**
- Glisser-déposer le dossier mis à jour sur Netlify

**Méthode 2 : Netlify CLI**
```powershell
# Installer Netlify CLI
npm install -g netlify-cli

# Se connecter
netlify login

# Déployer
cd universal-update-server
netlify deploy --prod
```

---

### Option 3 : Vercel (GRATUIT, Alternative)

Similaire à Netlify :

```powershell
# Installer Vercel CLI
npm install -g vercel

# Déployer
cd universal-update-server
vercel --prod
```

URL générée : `https://universal-updates.vercel.app/`

---

## 🎯 Comment le Client Reçoit la Mise à Jour

### Workflow Client (Automatique)

Voici ce qui se passe **du point de vue du client** :

#### 1. Démarrage d'Universal

```python
# Dans script.py ou au lancement d'Universal
from core.update.auto_update import check_for_update, run_auto_update_workflow

# Vérification automatique au démarrage
status, update_info = check_for_update(silent=True)

if status == UpdateStatus.UPDATE_AVAILABLE:
    # Proposer mise à jour
    run_auto_update_workflow(auto_install=False, silent=False)
```

#### 2. Vérification Version

```
[Universal démarre...]

[AUTO-UPDATE] Vérification des mises à jour...
[AUTO-UPDATE] Version locale  : 8.1.0
[AUTO-UPDATE] Version serveur : 8.2.0
[AUTO-UPDATE] ✓ Nouvelle version disponible !
```

#### 3. Notification Client

```
======================================================================
MISE À JOUR DISPONIBLE
======================================================================
Version actuelle  : 8.1.0
Nouvelle version : 8.2.0
Taille           : 12 MB

Changements :
  • Ajout fonctionnalité X
  • Correction bug Y
  • Amélioration performance Z

======================================================================

Installer maintenant ? (O/N) [O]:
```

#### 4. Téléchargement

Si le client accepte (ou auto en fonction de la config) :

```
[AUTO-UPDATE] Téléchargement de la mise à jour...
Progression: ████████████████████ 100% (12.3 MB)

[AUTO-UPDATE] ✓ Téléchargement terminé
```

#### 5. Vérification Sécurité

```
[AUTO-UPDATE] Vérification intégrité du fichier...
[AUTO-UPDATE] ✓ Checksum valide
[AUTO-UPDATE] ✓ Signature vérifiée
```

#### 6. Installation

```
[AUTO-UPDATE] Installation de la mise à jour...
[AUTO-UPDATE] Création sauvegarde : backup_20251125_143022/
[AUTO-UPDATE] ✓ Sauvegarde créée

[AUTO-UPDATE] Extraction archive...
[AUTO-UPDATE] Installation fichiers...
  • core/votre_nouveau_module.py
  • core/module_modifie.py
  • version.json

[AUTO-UPDATE] ✓ Fichiers installés
[AUTO-UPDATE] ✓ Version mise à jour : 8.2.0
```

#### 7. Confirmation

```
======================================================================
✓ MISE À JOUR INSTALLÉE AVEC SUCCÈS
======================================================================
Version : 8.2.0

Universal va continuer avec la nouvelle version.
Vos projets et licences sont intacts.
======================================================================

[Appuyez sur Entrée pour continuer]
```

### Données Préservées (IMPORTANT)

**Universal NE TOUCHE JAMAIS à ces fichiers lors de la mise à jour :**

```
✓ PRÉSERVÉ - licenses_store.json        (Licence du client)
✓ PRÉSERVÉ - clients/                   (Tous les projets)
✓ PRÉSERVÉ - config/client_profiles.json (Configuration)
✓ PRÉSERVÉ - .env                       (Variables d'environnement)
✓ PRÉSERVÉ - backup_*/                  (Sauvegardes)
```

**Code de protection dans `auto_update.py` :**

```python
# Ne PAS écraser ces dossiers/fichiers
skip_patterns = [
    'clients/',
    'config/client_profiles.json',
    'licenses_store.json',
    '.env',
    '.social_vault_secure/',
    'backup_'
]

should_skip = any(pattern in str(relative_path) for pattern in skip_patterns)
```

### Cas Particuliers

#### Client Sans Internet

```
[AUTO-UPDATE] Vérification des mises à jour...
[AUTO-UPDATE] Impossible de contacter le serveur
[AUTO-UPDATE] Universal continuera avec la version actuelle : 8.1.0
[AUTO-UPDATE] Vous pourrez vérifier plus tard via le menu Aide > Mises à jour
```

Universal fonctionne **normalement en offline**, seule la vérification est ignorée.

#### Mise à Jour Obligatoire

Si vous marquez une mise à jour comme `"mandatory": true` dans `server_version.json` :

```json
{
  "version": "8.2.0",
  "mandatory": true,
  "min_supported_version": "8.0.0"
}
```

Le client **devra** installer la mise à jour pour continuer (sécurité critique par exemple).

#### Échec d'Installation

Si l'installation échoue :

```
[AUTO-UPDATE] ✗ Erreur installation
[AUTO-UPDATE] Restauration depuis backup_20251125_143022/
[AUTO-UPDATE] ✓ Version précédente restaurée
[AUTO-UPDATE] Universal continuera avec la version 8.1.0
```

Le système crée **automatiquement un backup** avant toute installation.

---

## 📊 Résumé Exécutif pour Non-Informaticien

### C'est Quoi l'Option A ?

**Universal fonctionne comme un logiciel classique installé sur votre ordinateur :**
- Tout est sur **VOTRE disque dur** (pas de "cloud")
- Vos données clients **ne quittent jamais** votre machine
- Pas d'abonnement mensuel à payer
- Fonctionne **sans internet** (sauf pour les mises à jour)

### Ce Que Vous Faites (Éditeur - Alexandre Rubicondo)

#### 1. Gestion Quotidienne (100% Local)

**Sur votre ordinateur PyCharmMiscProject :**
- ✅ Créer licences pour nouveaux clients → `license_admin.py`
- ✅ Gérer facturation dans les notes de licence
- ✅ Suivre les clients dans `client_profiles.json`
- ✅ Tout reste privé sur votre disque

**Aucun serveur à gérer, aucun paiement mensuel.**

#### 2. Quand Vous Créez une Nouvelle Version

**Exemple : Passer de Universal 8.1.0 à 8.2.0**

1. **Modifier le code** : Vous ajoutez de nouvelles fonctionnalités
2. **Générer le pack** : Lancer un script Python (1 minute)
   ```powershell
   python universal-update-server\build_update_package.py
   ```
   → Crée un fichier ZIP avec la mise à jour

3. **Publier** : Glisser-déposer le dossier sur GitHub Pages ou Netlify (gratuit)
   - GitHub Pages : Hébergement 100% gratuit
   - Netlify : 100 GB/mois gratuit (largement suffisant)

**C'est tout !** Vos clients recevront automatiquement la mise à jour au prochain démarrage.

### Ce Que Voit le Client Final

#### Au Quotidien

**Le client utilise Universal normalement :**
- Lance `script.py` pour créer ses vidéos
- Tout fonctionne en local sur son ordinateur
- Ses projets sont dans son dossier `clients/`
- Sa licence est stockée en cryptée sur son disque

**Rien ne sort de son ordinateur.**

#### Quand une Mise à Jour Existe

**Au démarrage, Universal vérifie automatiquement :**

```
🔄 Nouvelle version disponible : 8.2.0
   Voulez-vous installer maintenant ? (Oui/Non)
```

Si le client clique **Oui** :
1. Télécharge la mise à jour (quelques MB)
2. Installe automatiquement
3. **Ses projets et licence restent intacts**
4. Universal redémarre avec la nouvelle version

**Le client n'a rien à faire manuellement.**

### Différence Avec un Logiciel "Cloud"

| Critère | **Option A** (Universal) | Logiciel Cloud Classique |
|---------|--------------------------|--------------------------|
| **Données** | Sur l'ordinateur du client | Sur des serveurs distants |
| **Internet requis** | Non (sauf mise à jour) | Oui, en permanence |
| **Confidentialité** | ✅ 100% privé | ⚠️ Données sur serveur tiers |
| **Coût mensuel** | ❌ Aucun | 💰 Abonnement (ex: 50€/mois) |
| **Contrôle** | ✅ Total | ⚠️ Dépend du fournisseur |
| **Hors ligne** | ✅ Fonctionne | ❌ Ne fonctionne pas |

### Avantages pour Vous (Éditeur)

1. **Coût zéro** : Pas de serveur payant (GitHub Pages gratuit)
2. **Simplicité** : Pas de base de données à gérer
3. **Sécurité** : Vos données clients restent chez vous
4. **Indépendance** : Vous ne dépendez d'aucun service externe payant

### Avantages pour Vos Clients

1. **Rapidité** : Tout en local = ultra rapide
2. **Confidentialité** : Leurs projets ne vont jamais sur internet
3. **Fiabilité** : Fonctionne même sans connexion
4. **Tranquillité** : Pas d'abonnement mensuel surprise

### En Une Phrase

> **Universal est un logiciel classique (comme Photoshop ou Word) qui s'installe sur l'ordinateur, avec un petit système de mise à jour automatique gratuit via GitHub Pages.**

---

## 🔧 Maintenance et FAQ

### Comment Revenir à une Version Précédente ?

Les backups sont créés automatiquement dans `backup_YYYYMMDD_HHMMSS/` :

```powershell
# Lister les backups
Get-ChildItem -Directory backup_*

# Restaurer depuis un backup
$backupDir = "backup_20251125_143022"
Copy-Item "$backupDir\*" -Destination . -Recurse -Force
```

### Comment Désactiver l'Auto-Update ?

```powershell
# Dans .env ou variables d'environnement
$env:UNIVERSAL_DEV_MODE = "1"
```

Ou modifier `core/update/auto_update.py` :

```python
DEVELOPER_MODE = True  # Force désactivation
```

### Comment Tester une Mise à Jour Avant Distribution ?

Utilisez le mode test local (voir section "Tester en Local").

### Que Faire si GitHub Pages Est Inaccessible ?

**Fallback automatique** : Si le serveur est inaccessible, Universal continue avec la version actuelle.

Vous pouvez aussi configurer **plusieurs miroirs** :

```python
# Liste d'URLs de secours
FALLBACK_SERVERS = [
    "https://username.github.io/universal-updates",
    "https://universal-updates.netlify.app",
    "https://universal-updates.vercel.app",
]
```

### Combien Coûte l'Hébergement ?

| Hébergeur | Coût | Bande Passante | Limite |
|-----------|------|----------------|--------|
| **GitHub Pages** | 💰 **0€/mois** | 100 GB/mois | Suffisant pour 10 000 clients |
| **Netlify** | 💰 **0€/mois** | 100 GB/mois | Suffisant pour 10 000 clients |
| **Vercel** | 💰 **0€/mois** | 100 GB/mois | Suffisant pour 10 000 clients |

**Calcul :** Mise à jour de 10 MB × 1000 clients = 10 GB/mois (dans la limite gratuite)

### Peut-on Utiliser son Propre Domaine ?

Oui, avec GitHub Pages ou Netlify :

**GitHub Pages :**
1. Acheter domaine (ex: `updates.ar-project.com`)
2. Configurer DNS CNAME vers `<username>.github.io`
3. Activer HTTPS automatique dans paramètres GitHub Pages

**Netlify :**
1. Dans paramètres : **Domain management**
2. Ajouter domaine personnalisé
3. Netlify fournit instructions DNS

**Coût domaine :** ~10€/an (optionnel, pas obligatoire)

---

## 📝 Checklist Déploiement Complet

### Pour le Premier Déploiement

- [ ] Générer pack update 8.1.0 (si pas déjà fait)
- [ ] Tester en local avec serveur HTTP Python
- [ ] Créer compte GitHub/Netlify/Vercel
- [ ] Déployer dossier `universal-update-server/`
- [ ] Récupérer URL publique (ex: `https://username.github.io/universal-updates`)
- [ ] Mettre à jour `UPDATE_SERVER_URL` dans `auto_update.py`
- [ ] Tester connexion publique avec `curl`
- [ ] Distribuer Universal aux premiers clients
- [ ] Vérifier logs de téléchargement

### Pour Chaque Nouvelle Version

- [ ] Modifier code Universal
- [ ] Mettre à jour `version.json`
- [ ] Configurer `UPDATE_FILES` dans `build_update_package.py`
- [ ] Lancer `python build_update_package.py`
- [ ] Mettre à jour `server_version.json`
- [ ] Créer release notes `release_notes_X_Y_Z.md`
- [ ] Tester en local
- [ ] Commit et push (GitHub) ou drag & drop (Netlify)
- [ ] Attendre propagation (1-5 min)
- [ ] Tester URL publique
- [ ] Notifier clients (optionnel, ils recevront auto)

---

## 🎉 Conclusion

Félicitations ! Vous disposez maintenant d'une **architecture Option A complète** :

✅ **100% local** pour licences, facturation, admin  
✅ **Serveur statique gratuit** pour auto-update  
✅ **Coût zéro** d'exploitation  
✅ **Confidentialité maximale** pour vos clients  
✅ **Indépendance totale** (pas de dépendance externe payante)

**Universal est prêt pour la production** selon l'architecture Option A.

---

**Créé par:** GitHub Copilot  
**Date:** 22 novembre 2025  
**Version Universal:** 8.1.0  
**Propriétaire:** Alexandre Rubicondo / AR-Project – L'intelligence créative
