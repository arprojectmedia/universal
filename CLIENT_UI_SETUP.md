# 🚀 INTERFACE CLIENT - UNIVERSAL PRO (Option A)

## 📋 Vue d'ensemble

L'interface client Universal Pro permet aux utilisateurs finaux d'activer leur licence directement depuis leur navigateur, sans passer par l'interface admin.

**Architecture :** Option A (Local-First, Zéro Coût)
- Backend : FastAPI (même serveur que le dashboard admin)
- Frontend : HTML/CSS/JavaScript vanilla (aucune dépendance framework)
- Données : `licenses_store.json` (système de licence existant)

---

## 🗂️ Structure des fichiers

```
PyCharmMiscProject/
├── client_ui/                    # 📁 Dossier interface client
│   ├── index.html               # Page d'activation de licence
│   ├── client.css               # Styles (thème Universal Pro)
│   └── client.js                # Logique d'activation
│
├── license_utils.py             # 🔧 Fonctions utilitaires partagées
├── admin_server.py              # 🖥️ Serveur FastAPI (routes admin + client)
├── test_client_ui.py            # ✅ Tests automatisés
└── CLIENT_UI_SETUP.md           # 📖 Ce fichier
```

---

## 🚀 Lancement rapide

### 1️⃣ Démarrer le serveur

**Option A : Mode silencieux (recommandé)**
```cmd
Double-clic sur : START_ADMIN_DASHBOARD.vbs
```

**Option B : Mode console (debug)**
```cmd
Double-clic sur : START_ADMIN_DASHBOARD.bat
```

**Option C : Ligne de commande**
```powershell
.\.venv\Scripts\python.exe start_admin.py
```

Le serveur démarre sur : **http://127.0.0.1:8000**

### 2️⃣ Accéder à l'interface client

Ouvrir dans le navigateur :
```
http://127.0.0.1:8000/client
```

**OU** pour le dashboard admin :
```
http://127.0.0.1:8000/
```

---

## 🎨 Interface utilisateur

### 📺 Page d'activation (`/client`)

#### **Éléments visuels :**
- **Header** : Logo AR-Project + Titre "UNIVERSAL PRO" + Badge version 8.1.0
- **Carte principale** : Formulaire d'activation
  - Champ : "Clé de licence" (input texte)
  - Bouton : "Activer ma licence" (gradient cyan/orange)
  - Zone de statut (affichée après tentative d'activation)
- **Carte d'aide** : FAQ et liens support
- **Footer** : Liens légaux et copyright

#### **Expérience utilisateur :**
1. L'utilisateur entre sa clé de licence (ex: `UNI-DEMO-2025-XXXX-XXXX`)
2. Clic sur "Activer ma licence"
3. Affichage du résultat :
   - ✅ **Succès** : Message vert + détails (client, mode, statut)
   - ❌ **Erreur** : Message rouge/orange avec raison (clé invalide, suspendue, limite atteinte)

---

## 🔌 API Backend

### **Route 1 : GET /client**
Sert la page HTML d'activation.

**Réponse :**
```html
<!DOCTYPE html>
<html>...index.html du dossier client_ui...</html>
```

---

### **Route 2 : POST /api/client/activate**

Active une licence côté client.

**Requête :**
```json
{
  "license_key": "UNI-DEMO-2025-XXXX-XXXX"
}
```

**Réponse (succès) :**
```json
{
  "ok": true,
  "status": "active",
  "message": "✓ Licence active pour Alexandre Rubicondo - Mode Prestige",
  "mode": "Prestige",
  "client_name": "Alexandre Rubicondo",
  "max_devices": 5,
  "devices_used": 1,
  "billing_plan": "Annuel 2200€"
}
```

**Réponse (erreur - clé invalide) :**
```json
{
  "ok": false,
  "status": "error",
  "message": "Clé de licence invalide ou introuvable",
  "mode": null,
  "client_name": null
}
```

**Réponse (erreur - limite atteinte) :**
```json
{
  "ok": false,
  "status": "max_devices_reached",
  "message": "Limite d'appareils atteinte (5 maximum). Gérez vos appareils depuis votre compte.",
  "mode": "Prestige",
  "client_name": "Alexandre Rubicondo"
}
```

**Réponse (erreur - licence suspendue) :**
```json
{
  "ok": false,
  "status": "error",
  "message": "Licence suspendue : Facture impayée",
  "mode": null,
  "client_name": null
}
```

---

## 🧪 Tests automatisés

### Exécuter les tests

```powershell
# Assurez-vous que le serveur est lancé (port 8000)
.\.venv\Scripts\python.exe test_client_ui.py
```

### Tests inclus

| Test | Description | Attendu |
|------|-------------|---------|
| **Test 1** | Health check serveur | Status 200, `"status": "ok"` |
| **Test 2** | Route GET /client | HTML retourné avec "Universal Pro" |
| **Test 3** | Activation clé invalide | `"ok": false`, message d'erreur |
| **Test 4** | Activation licence démo | Réponse valide (ok ou erreur structurée) |
| **Test 5** | Structure réponse API | Champs `ok`, `status`, `message` présents |
| **Test 6** | Fichiers statiques | CSS et JS accessibles via `/client_ui/` |

**Résultat attendu :** 6/6 PASS ✅

---

## 🔑 Créer une licence de démo

Pour tester l'activation, créez une licence via le dashboard admin :

### Méthode 1 : Via l'interface admin

1. Ouvrir : http://127.0.0.1:8000/
2. Section "Gestion des licences" → "Créer une licence"
3. Remplir :
   - **Client** : `Démo Client`
   - **Appareils** : `3`
   - **Plan** : `Mensuel 149€`
4. Cliquer "Créer"
5. Copier la clé générée (format : `UNI-XXXXXXXX-XXXX-XXXX-XXXX`)

### Méthode 2 : Via Python (ligne de commande)

```powershell
.\.venv\Scripts\python.exe -c "from core.license_manager import generate_license, add_license_to_store; key = generate_license('Demo Client', max_devices=3, billing_plan='Mensuel 149€'); add_license_to_store(key); print(f'Clé créée : {key.license_key}')"
```

**Exemple de clé générée :**
```
UNI-A1B2C3D4-E5F6-G7H8-I9J0
```

---

## 📝 Personnalisation

### Modifier les couleurs (client.css)

Lignes 4-23 du fichier `client_ui/client.css` :

```css
:root {
    --cyan-primary: #00CFE8;      /* Cyan principal */
    --orange-accent: #FF9C20;     /* Orange d'accent */
    --bg-dark: #0D0F17;           /* Fond sombre */
    --bg-card: #1A1D29;           /* Fond des cartes */
    --success-green: #00E676;     /* Vert succès */
    --warning-red: #FF5252;       /* Rouge erreur */
}
```

### Modifier les textes (index.html)

**Titre principal** (ligne ~16) :
```html
<h1>UNIVERSAL PRO</h1>
<p>La machine au pouvoir de l'humain</p>
```

**Badge version** (ligne ~20) :
```html
<div class="version-badge">Version 8.1.0</div>
```

**Messages d'aide** (lignes 73-90) :
```html
<strong>Où trouver ma clé de licence ?</strong>
<p>Votre clé vous a été envoyée par email...</p>
```

---

## 🔧 Logique backend (license_utils.py)

### Fonction principale : `check_license_for_client_activation()`

Cette fonction :
1. **Valide** la clé de licence (existence, format)
2. **Vérifie** le statut (active/suspended/blocked/deleted)
3. **Contrôle** l'expiration
4. **Compare** le nombre d'appareils utilisés vs limite
5. **Retourne** un dict structuré pour l'API

**Code simplifié :**
```python
def check_license_for_client_activation(license_key: str) -> Dict:
    ok, message, license_obj = validate_license_key(license_key)
    
    if not ok:
        return {"ok": False, "status": "error", "message": message}
    
    summary = get_license_summary(license_obj)
    
    if summary["devices_used"] >= summary["max_devices"]:
        return {"ok": False, "status": "max_devices_reached", ...}
    
    return {"ok": True, "status": "active", ...}
```

---

## 🛠️ Dépannage

### ❌ Erreur : "Serveur non disponible"

**Cause :** Le serveur FastAPI n'est pas démarré.

**Solution :**
```cmd
Double-clic sur START_ADMIN_DASHBOARD.vbs
```

Vérifier que le serveur écoute sur le port 8000 :
```powershell
netstat -ano | findstr :8000
```

---

### ❌ Erreur : "Interface client non trouvée"

**Cause :** Le dossier `client_ui/` ou `index.html` est manquant.

**Solution :**
Vérifier la structure :
```
PyCharmMiscProject/
└── client_ui/
    ├── index.html
    ├── client.css
    └── client.js
```

---

### ❌ Erreur : "Module license_utils non disponible"

**Cause :** Le fichier `license_utils.py` est manquant ou mal placé.

**Solution :**
Vérifier que `license_utils.py` est à la racine du projet (même niveau que `admin_server.py`).

---

### ❌ CSS/JS ne se charge pas

**Cause :** Fichiers statiques non montés ou chemin incorrect.

**Solution :**
Vérifier dans `admin_server.py` (ligne ~135) :
```python
if CLIENT_UI_DIR.exists():
    app.mount("/client_ui", StaticFiles(directory=str(CLIENT_UI_DIR)), name="client_ui")
```

Les fichiers doivent être accessibles via :
- http://127.0.0.1:8000/client_ui/client.css
- http://127.0.0.1:8000/client_ui/client.js

---

## 🔒 Sécurité (Option A)

### Données 100% locales

- **Aucune connexion internet** nécessaire
- **Aucune API cloud** (tout est sur `127.0.0.1`)
- **Aucune télémétrie** envoyée
- Données stockées dans `licenses_store.json` (chiffré AES-256 si cryptography disponible)

### Accès réseau

Le serveur écoute **uniquement sur 127.0.0.1** (localhost) :
- ✅ Accessible depuis la machine locale
- ❌ **PAS** accessible depuis le réseau local ou internet
- ❌ **PAS** de risque d'exposition externe

Pour limiter l'accès réseau, le port 8000 n'est pas exposé publiquement par défaut.

---

## 📊 Diagramme de flux

```
┌─────────────────┐
│  Client ouvre   │
│  /client        │
└────────┬────────┘
         │
         ▼
┌─────────────────┐
│  index.html     │◄─── Servi par FastAPI (GET /client)
│  Formulaire     │
└────────┬────────┘
         │
         │ Utilisateur entre clé
         │ et clique "Activer"
         ▼
┌─────────────────┐
│  client.js      │
│  fetch('POST    │
│  /api/client/   │
│  activate')     │
└────────┬────────┘
         │
         ▼
┌─────────────────┐
│  admin_server.py│
│  Route POST     │◄─── Reçoit {"license_key": "..."}
└────────┬────────┘
         │
         ▼
┌─────────────────┐
│  license_utils  │
│  .py            │◄─── Valide clé, statut, limite appareils
└────────┬────────┘
         │
         ▼
┌─────────────────┐
│  core/          │
│  license_       │◄─── Charge licenses_store.json
│  manager.py     │
└────────┬────────┘
         │
         ▼
┌─────────────────┐
│  Réponse JSON   │
│  {ok, status,   │
│  message, ...}  │
└────────┬────────┘
         │
         ▼
┌─────────────────┐
│  client.js      │
│  Affiche résultat│◄─── Vert (succès) ou Rouge (erreur)
│  dans l'UI      │
└─────────────────┘
```

---

## 🎯 Prochaines étapes (optionnelles)

### Améliorations UX
- [ ] Toasts notifications (au lieu de zones statiques)
- [ ] Validation format clé en temps réel (input)
- [ ] Indicateur de force de connexion API
- [ ] Bouton "Copier clé depuis presse-papier"

### Fonctionnalités avancées
- [ ] Historique des activations (localStorage)
- [ ] Mode sombre/clair
- [ ] Multi-langue (FR/EN)
- [ ] Export PDF du statut de licence

### Backend
- [ ] Rate limiting (éviter spam activation)
- [ ] Logs détaillés (audit trail)
- [ ] Webhook de notification (activation réussie)

---

## 📞 Support

**En cas de problème :**

1. Vérifier les logs du serveur (console PowerShell)
2. Exécuter les tests : `python test_client_ui.py`
3. Consulter la documentation API : http://127.0.0.1:8000/docs
4. Vérifier le fichier `licenses_store.json` (contient les licences)

**Contact :**
- Email : support@ar-project.com (fictif)
- Projet : Universal Pro v8.1.0
- Architecture : Option A (Local-First)

---

## ✅ Checklist de déploiement

Avant de distribuer l'interface client :

- [ ] Le serveur FastAPI démarre sans erreur
- [ ] La route `/client` retourne la page HTML
- [ ] La route `/api/client/activate` fonctionne
- [ ] Les tests passent (6/6 PASS)
- [ ] Une licence de démo est créée pour validation
- [ ] Les fichiers CSS/JS se chargent correctement
- [ ] Les messages d'erreur sont clairs et en français
- [ ] Le logo AR-Project s'affiche correctement
- [ ] La documentation `CLIENT_UI_SETUP.md` est à jour

---

**Version :** 1.0.0  
**Date :** 22 novembre 2025  
**Auteur :** AR-Project  
**Licence :** Propriétaire (Universal Pro)
