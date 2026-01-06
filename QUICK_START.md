# ⚡ DÉMARRAGE RAPIDE - 60 SECONDES

## 🚀 LANCEMENT IMMÉDIAT

### 🔇 Mode Silencieux (RECOMMANDÉ)
```
📁 Ouvrir dossier PyCharmMiscProject
📄 Double-clic sur : START_ADMIN_DASHBOARD.vbs
💬 Message de confirmation apparaît
🌐 Le navigateur s'ouvre automatiquement après 2 secondes
```

**✨ Aucune fenêtre noire visible !**

### 🖥️ Mode avec Console (Debug)
```
📁 Ouvrir dossier PyCharmMiscProject
📄 Double-clic sur : START_ADMIN_DASHBOARD.bat
🌐 Le navigateur s'ouvre automatiquement
```

### 💻 Ligne de commande
```bash
# 1️⃣ Installation (une seule fois)
pip install -r requirements.txt

# 2️⃣ Lancement
python start_admin.py
```

**Dashboard accessible sur http://127.0.0.1:8000**

---

## 🛑 ARRÊT DU SERVEUR

### Méthode 1 : Double-clic (RECOMMANDÉ)
```
📄 Double-clic sur : STOP_ADMIN_DASHBOARD.vbs
✓ Message de confirmation d'arrêt
```

### Méthode 2 : Gestionnaire des tâches
```
1. Ctrl+Alt+Suppr → Gestionnaire des tâches
2. Détails → Chercher "python.exe"
3. Clic droit → Terminer le processus
```

---

## 🎯 ACTIONS RAPIDES

### Créer une licence
1. Clic sur **"➕ Créer une licence"**
2. Remplir : Nom client, Nb postes, Plan
3. **→ Clé générée :** `UNIV-2025-XXXX-XXXX`

### Tester une licence
1. Clic sur **"🔍 Tester une licence"**
2. Coller la clé
3. **→ Résultat :** Valide/Invalide + détails

### Vérifier mises à jour
1. Clic sur **"Vérifier les mises à jour"**
2. **→ Statut :** À jour / Update disponible

---

## 📊 CE QUE VOUS VOYEZ

```
┌────────────────────────────────────────┐
│  Nombre total licences : 29            │ ← Données RÉELLES
│  Actives : 28 | Suspendues : 1         │
│  Système à jour : ✓ Version 8.1.0      │
└────────────────────────────────────────┘
```

**Auto-refresh toutes les 30 secondes**

---

## 🆘 PROBLÈME ?

### Serveur ne démarre pas
```bash
pip install fastapi uvicorn pydantic
```

### Port 8000 occupé
Modifier ligne 67 de `admin_server.py` :
```python
PORT = 8001  # Changer de port
```

### Tests
```bash
# Terminal 1 : Serveur
python start_admin.py

# Terminal 2 : Tests
python test_ui_option_a.py
```

---

## 📚 DOCUMENTATION

- **Guide complet** : `PHASE_UI_OPTION_A_COMPLETE.md`
- **API** : http://127.0.0.1:8000/docs
- **Endpoints** : `API_ENDPOINTS.md`

---

## 🔒 SÉCURITÉ

✅ **100% local** (127.0.0.1)  
✅ **Zéro cloud**  
✅ **Données chiffrées** (AES-256)  
✅ **Aucune transmission externe**

---

**Prêt en 60 secondes !** 🚀

**AR-Project - L'intelligence créative**
