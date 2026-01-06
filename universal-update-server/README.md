# Universal Update Server - Option A

**Version:** 8.1.0  
**Type:** Serveur Statique (Fichiers uniquement)  
**Coût:** Gratuit (GitHub Pages / Netlify / Vercel)

---

## 📋 Contenu de ce Dossier

Ce dossier contient tous les fichiers nécessaires pour le **système de mise à jour automatique** d'Universal.

### Structure

```
universal-update-server/
├── server_version.json          # Métadonnées version actuelle
├── version.json                 # Version du pack serveur
├── update_manifest_8_1_0.json  # Liste fichiers de la MAJ 8.1.0
├── release_notes_8_1_0.md      # Notes de version 8.1.0
├── build_update_package.py     # Script génération packs
├── updates/
│   └── update_8_1_0.zip        # Archive mise à jour 8.1.0
└── signatures/
    └── update_8_1_0.sha256     # Checksum sécurité 8.1.0
```

---

## 🎯 À Quoi Ça Sert ?

### Pour Vous (Éditeur)

**Ce dossier permet de distribuer les mises à jour d'Universal à vos clients.**

Quand vous créez une nouvelle version (ex: 8.2.0) :
1. Lancez `python build_update_package.py`
2. Uploadez ce dossier sur GitHub Pages/Netlify
3. Vos clients recevront automatiquement la mise à jour

### Pour les Clients

**Ce dossier est invisible pour eux.**

Au démarrage, Universal :
- Vérifie `server_version.json`
- Compare avec sa version locale
- Télécharge `update_X_Y_Z.zip` si nouvelle version
- Vérifie checksum (`.sha256`)
- Installe automatiquement

---

## 🚀 Utilisation

### Mode 1 : Local (Test)

**Par défaut, Universal lit ce dossier directement sur le disque :**

```
PyCharmMiscProject/
├── core/
├── universal-update-server/     ← Universal lit ici
│   └── server_version.json      ← Version disponible
└── version.json                 ← Version installée
```

**Aucune connexion internet nécessaire.**

### Mode 2 : HTTP Statique (Production)

**Hébergez ce dossier sur un serveur de fichiers gratuit :**

**GitHub Pages :**
```bash
cd universal-update-server
git init
git add .
git commit -m "Initial update server"
git push origin main
```
→ URL : `https://<username>.github.io/universal-updates/`

**Netlify :**
- Glisser-déposer ce dossier sur netlify.com
→ URL : `https://universal-updates.netlify.app/`

**Configuration dans Universal :**
```python
# Définir URL dans environnement
export UNIVERSAL_UPDATE_SERVER="https://username.github.io/universal-updates"
```

---

## 📦 Générer un Nouveau Pack de Mise à Jour

### Étape 1 : Préparer la Nouvelle Version

```python
# Modifier version.json à la RACINE du projet
{
  "version": "8.2.0",
  "build": "20251130",
  "release_date": "2025-11-30",
  ...
}
```

### Étape 2 : Configurer les Fichiers à Inclure

```python
# Modifier build_update_package.py
VERSION = "8.2.0"

UPDATE_FILES = [
    "core/nouveau_module.py",
    "core/module_modifie.py",
    "version.json",
]
```

### Étape 3 : Générer le Pack

```powershell
# Lancer le script de build
python build_update_package.py
```

**Sortie :**
```
✓ Archive créée : updates/update_8_2_0.zip (15.3 KB)
✓ Signature créée : signatures/update_8_2_0.sha256
```

### Étape 4 : Mettre à Jour server_version.json

```json
{
  "version": "8.2.0",
  "download_url": "updates/update_8_2_0.zip",
  "signature_url": "signatures/update_8_2_0.sha256",
  "created_at": "2025-11-30T00:00:00Z"
}
```

### Étape 5 : Créer les Release Notes

```markdown
# release_notes_8_2_0.md
## Nouvelles Fonctionnalités
- Feature X
- Feature Y

## Corrections
- Bug A
- Bug B
```

### Étape 6 : Déployer

**GitHub Pages :**
```bash
git add .
git commit -m "Release 8.2.0"
git push
```

**Netlify :**
- Glisser-déposer le dossier mis à jour

---

## 🔐 Sécurité

### Checksum SHA-256

Chaque archive est signée avec un checksum SHA-256 :

```
updates/update_8_1_0.zip → signatures/update_8_1_0.sha256
```

**Universal vérifie TOUJOURS le checksum avant installation.**

### Protection Données Utilisateur

L'archive de mise à jour **ne contient JAMAIS :**
- ❌ Licences clients
- ❌ Projets archives
- ❌ Configuration utilisateur
- ❌ Fichiers `.env`

**Seuls les fichiers Python et modules sont mis à jour.**

### Patterns Protégés

```python
# Dans auto_update.py
skip_patterns = [
    'clients/',
    'config/client_profiles.json',
    'licenses_store.json',
    '.env',
    '.social_vault_secure/',
    'backup_'
]
```

**Ces fichiers ne sont JAMAIS écrasés.**

---

## 📊 Informations Techniques

### Fichier server_version.json

```json
{
  "version": "8.1.0",
  "min_supported_version": "8.0.0",
  "mandatory": false,
  "channel": "stable",
  "release_notes": "release_notes_8_1_0.md",
  "download_url": "updates/update_8_1_0.zip",
  "signature_url": "signatures/update_8_1_0.sha256",
  "created_at": "2025-11-21T00:00:00Z"
}
```

**Champs :**
- `version` : Version disponible
- `min_supported_version` : Version minimale compatible
- `mandatory` : Si `true`, installation forcée
- `channel` : `stable` ou `beta`
- `download_url` : Chemin relatif ou URL HTTP du ZIP
- `signature_url` : Chemin relatif ou URL HTTP du checksum

### Fichier .sha256

```
a1b2c3d4e5f6789012345678901234567890abcdef1234567890abcdef123456  update_8_1_0.zip
```

Format : `<checksum_sha256> <filename>`

---

## 🧪 Tester

### Test 1 : Mode Local

```powershell
# Vérifier structure
python test_option_a.py
```

**Résultat attendu :**
```
✓ server_version.json (300 bytes)
✓ updates/update_8_1_0.zip (9744 bytes)
✓ signatures/update_8_1_0.sha256 (92 bytes)
✓ OPTION A - MODE LOCAL OPÉRATIONNEL
```

### Test 2 : Serveur HTTP Local

```powershell
# Lancer serveur test
python -m http.server 8000

# Dans un autre terminal
$env:UNIVERSAL_UPDATE_SERVER = "http://localhost:8000"
python demo_auto_update_workflow.py
```

### Test 3 : Workflow Complet

```powershell
# Simuler ancienne version
$version = Get-Content "../version.json" | ConvertFrom-Json
$version.version = "8.0.0"
$version | ConvertTo-Json | Set-Content "../version.json"

# Tester mise à jour
python demo_auto_update_workflow.py

# Restaurer version
$version.version = "8.1.0"
$version | ConvertTo-Json | Set-Content "../version.json"
```

---

## 💰 Coûts d'Hébergement

| Hébergeur | Coût | Bande Passante | Capacité Clients |
|-----------|------|----------------|------------------|
| **GitHub Pages** | 0€/mois | 100 GB/mois | ~10 000 clients |
| **Netlify** | 0€/mois | 100 GB/mois | ~10 000 clients |
| **Vercel** | 0€/mois | 100 GB/mois | ~10 000 clients |

**Calcul :**
- Mise à jour moyenne : 10 MB
- 1 000 clients × 10 MB = 10 GB/mois
- **Dans la limite gratuite** pour tous les hébergeurs

---

## ❓ FAQ

### "Dois-je héberger ce dossier ?"

**Pour tests locaux :** Non, Universal lit directement depuis le disque.

**Pour distribution clients :** Oui, uploadez sur GitHub Pages/Netlify.

### "Comment savoir combien de clients ont téléchargé ?"

**GitHub Pages :** Consultez les stats dans Settings > Pages

**Netlify :** Dashboard > Analytics (gratuit)

### "Puis-je utiliser mon propre domaine ?"

**Oui :**
- GitHub Pages : Configurer CNAME dans Settings
- Netlify : Domain management > Add custom domain

**Exemple :** `updates.ar-project.com`

### "Et si je veux plusieurs versions simultanées ?"

**Créez plusieurs fichiers :**
```
updates/
├── update_8_1_0.zip  (stable)
├── update_8_2_0.zip  (stable)
└── update_8_3_0_beta.zip  (beta)
```

Modifiez `server_version.json` pour pointer vers la version stable.

### "Combien de temps pour propager une mise à jour ?"

- **GitHub Pages :** 1-5 minutes après `git push`
- **Netlify :** Instantané (quelques secondes)
- **Vérification clients :** Au prochain démarrage d'Universal

---

## 📚 Documentation Associée

- **Guide Complet :** `../OPTION_A_SETUP.md`
- **Résumé Simple :** `../OPTION_A_RESUME_EXECUTIF.md`
- **Vérification :** `../VERIFICATION_OPTION_A.md`
- **Tests :** `../test_option_a.py`

---

## ✅ Checklist Déploiement

- [ ] Pack généré (`python build_update_package.py`)
- [ ] `server_version.json` mis à jour
- [ ] Release notes créées
- [ ] Testé en local (`python test_option_a.py`)
- [ ] Compte GitHub/Netlify créé
- [ ] Dossier uploadé
- [ ] URL publique récupérée
- [ ] `UNIVERSAL_UPDATE_SERVER` configuré dans Universal
- [ ] Testé avec un client (simuler ancienne version)

---

**Créé par:** GitHub Copilot  
**Date:** 22 novembre 2025  
**Type:** Serveur Statique Option A (Zero-Cost, Local-First)  
**Propriétaire:** Alexandre Rubicondo / AR-Project
