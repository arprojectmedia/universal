# 🔑 Interface Client "Intégrations & API" - Universal Pro

## 📋 Vue d'ensemble

Interface permettant aux clients de gérer leurs clés API et modules complémentaires. Toutes les clés sont chiffrées avec **AI Fortress (AES-256)** et stockées localement.

---

## 🎯 Fonctionnalités

### ✅ Clés API

1. **Clé OpenAI / ChatGPT** (obligatoire)
   - Requise pour génération IA (hooks, slogans, texte éditorial)
   - Validation : doit commencer par `sk-`
   - Chiffrement automatique AES-256

2. **Clé API secondaire** (optionnelle)
   - Libre choix du fournisseur (Anthropic, Google AI, etc.)
   - Nom personnalisable
   - Chiffrement automatique AES-256

### 🔒 Modules complémentaires

Liste des modules premium d'intégration API tiers :
- **Anthropic Claude API** 🤖
- **Google AI (Gemini)** 🌐
- **Azure OpenAI** ☁️
- **ElevenLabs Voice AI** 🎙️
- **HuggingFace Inference API** 🤗
- **Stability AI (Stable Diffusion)** 🎨
- **AWS Bedrock** 🔶
- **IBM Watson X** 💼

**Important :** Ces modules sont **verrouillés par défaut**. Le client ne peut pas les débloquer seul. Le bouton "Débloquer" affiche un modal avec les coordonnées AR-Project.

---

## 📁 Structure des fichiers

```
client_integrations/
├── integrations.html      # Page principale (formulaire + liste modules)
├── integrations.css       # Styles (thème Universal Pro)
└── integrations.js        # Logique frontend (Vanilla JS)

admin_server.py            # Backend FastAPI (3 nouveaux endpoints)
data/
└── client_api_keys.json   # Stockage chiffré des clés (créé automatiquement)
```

---

## 🚀 Accès

### URL directe
```
http://127.0.0.1:8000/client/integrations
```

### Depuis la page client
Lien dans la navigation rapide :
```
Accueil → Intégrations & API
```

---

## 🔌 Endpoints FastAPI créés

### 1. **GET /api/client/api-keys**
Récupère l'état des clés API (jamais en clair).

**Réponse :**
```json
{
  "has_openai_key": true,
  "has_secondary_key": false,
  "secondary_key_name": null
}
```

### 2. **POST /api/client/api-keys**
Sauvegarde les clés API (chiffrement automatique).

**Body :**
```json
{
  "openai_key": "sk-proj-...",
  "secondary_key": "...",
  "secondary_key_name": "Anthropic"
}
```

**Réponse :**
```json
{
  "ok": true,
  "message": "Clés API enregistrées et chiffrées avec succès"
}
```

### 3. **GET /api/client/modules**
Récupère la liste des modules complémentaires.

**Réponse :**
```json
{
  "modules": [
    {
      "id": "anthropic_api",
      "name": "Anthropic Claude API",
      "description": "IA conversationnelle avancée Claude 3",
      "status": "locked",
      "requires_contact": true,
      "icon": "🤖"
    },
    ...
  ]
}
```

---

## 🔐 Sécurité

### Chiffrement AI Fortress
- **Algorithme :** AES-256 via PBKDF2 (480 000 itérations)
- **Stockage :** Double sécurité
  1. Fichier JSON local (`data/client_api_keys.json`)
  2. Vault AI Fortress (`.fortress_secure/ai_fortress_vault.enc`)

### Politique de confidentialité
- ✅ Les clés ne sont **jamais** renvoyées en clair par l'API
- ✅ Les clés ne sont **jamais** affichées en clair dans l'UI (sauf si toggle visibilité)
- ✅ Les clés sont automatiquement effacées du formulaire après sauvegarde
- ✅ Stockage 100% local (aucun serveur externe)

---

## 🧪 Test de l'interface

### 1. Démarrer le serveur admin
```bash
python admin_server.py
```

### 2. Accéder à la page
Ouvrir dans le navigateur :
```
http://127.0.0.1:8000/client/integrations
```

### 3. Tester les clés API

**Test clé OpenAI :**
1. Entrer une clé OpenAI valide (commence par `sk-`)
2. Cliquer sur "Enregistrer mes clés API"
3. Vérifier le message de succès ✅
4. Recharger la page → Le statut doit afficher ✅ à côté du champ

**Test clé secondaire :**
1. Entrer une clé API secondaire
2. Entrer un nom de fournisseur (ex: "Anthropic")
3. Enregistrer
4. Vérifier que le placeholder affiche le nom du fournisseur après rechargement

### 4. Tester les modules

**Test module verrouillé :**
1. Cliquer sur une carte module (ex: "Anthropic Claude API")
2. Vérifier que le modal s'affiche avec le message :
   - "Veuillez contacter AR-Project pour activer ce module"
   - Email : contact@ar-project.fr
   - Site : ar-project.fr
3. Fermer le modal (bouton, Échap, ou clic sur l'overlay)

---

## 📊 Vérifications backend

### 1. Vérifier le fichier de stockage
```powershell
cat data/client_api_keys.json
```

**Contenu attendu :**
```json
{
  "openai_key_encrypted": "gAAAAABl...",
  "openai_key_updated_at": "2025-11-23T...",
  "secondary_key_encrypted": "gAAAAABl...",
  "secondary_key_name": "Anthropic",
  "secondary_key_updated_at": "2025-11-23T..."
}
```

### 2. Vérifier le vault AI Fortress
```powershell
ls .fortress_secure/
```

**Fichiers attendus :**
- `ai_fortress_vault.enc` (coffre-fort chiffré)
- `.client_token.secure` (token client unique)
- `.salt.secure` (salt pour PBKDF2)

---

## ❓ FAQ

### Mes clés sont-elles sécurisées ?
**Oui.** Chiffrement AES-256 via AI Fortress. Stockage 100% local. Aucune transmission vers un serveur externe.

### Puis-je modifier mes clés plus tard ?
**Oui.** Retournez sur la page Intégrations & API et soumettez le formulaire avec les nouvelles clés.

### Comment supprimer mes clés ?
**Actuellement :** Suppression manuelle du fichier `data/client_api_keys.json`.
**Futur :** Bouton "Supprimer mes clés" dans l'interface.

### Comment débloquer un module premium ?
Contactez AR-Project à **contact@ar-project.fr**. L'activation se fait via le **dashboard admin uniquement**.

### Les modules peuvent-ils être débloqués par le client ?
**Non.** Les modules sont verrouillés côté backend. Le client voit uniquement la liste et peut contacter AR-Project pour activation.

---

## 🔄 Évolutions futures

- [ ] Bouton "Supprimer mes clés" dans l'interface
- [ ] Historique des modifications de clés (logs chiffrés)
- [ ] Notifications email lors de modification de clés
- [ ] Test de connexion API (validation clé OpenAI en temps réel)
- [ ] Rotation automatique des tokens clients (tous les 90 jours)
- [ ] Interface admin pour activer/désactiver modules premium par client

---

## 🛠️ Dépendances

**Backend :**
- `fastapi >= 0.104.0`
- `uvicorn >= 0.24.0`
- `cryptography >= 41.0.0` (AI Fortress)
- `pydantic >= 2.0.0`

**Frontend :**
- Vanilla JavaScript (aucune dépendance)

**Installation :**
```bash
pip install fastapi uvicorn cryptography pydantic
```

---

## 📝 Logs et debugging

### Activer les logs détaillés
```python
# Dans admin_server.py
uvicorn.run(app, host=HOST, port=PORT, log_level="debug")
```

### Vérifier les endpoints
```bash
# Swagger UI automatique
http://127.0.0.1:8000/docs
```

### Tester les endpoints en ligne de commande
```powershell
# GET - Statut des clés
curl http://127.0.0.1:8000/api/client/api-keys

# POST - Sauvegarder clé
curl -X POST http://127.0.0.1:8000/api/client/api-keys `
  -H "Content-Type: application/json" `
  -d '{"openai_key": "sk-test-..."}'

# GET - Liste modules
curl http://127.0.0.1:8000/api/client/modules
```

---

## ✅ Checklist de déploiement

- [x] Endpoints FastAPI créés (`/api/client/api-keys`, `/api/client/modules`)
- [x] Interface HTML créée (`integrations.html`)
- [x] Styles CSS créés (`integrations.css`)
- [x] Logique JavaScript créée (`integrations.js`)
- [x] Navigation ajoutée dans page client (`index.html`)
- [x] Chiffrement AI Fortress intégré
- [x] Validation côté frontend (clé OpenAI doit commencer par `sk-`)
- [x] Modal pour modules verrouillés
- [x] Gestion des erreurs (try/catch, messages utilisateur)
- [x] Responsive design (mobile-first)
- [x] Documentation complète

---

## 📞 Support

**Problème technique ?**
- Vérifier que le serveur FastAPI est démarré : `python admin_server.py`
- Vérifier les logs dans la console PowerShell
- Vérifier que `secure_ai_fortress.py` est présent et fonctionnel

**Demande de fonctionnalité ?**
- Contacter l'équipe de développement AR-Project

---

**Auteur :** AR-Project  
**Version :** 1.0.0  
**Date :** 23 novembre 2025  
**Licence :** Propriétaire Universal Pro
