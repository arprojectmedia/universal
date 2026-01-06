# 🎯 UNIVERSAL PRO - Dashboard Admin (Option A)

**Tableau de bord admin fonctionnel pour gestion licences Universal**

---

## 🚀 Démarrage Rapide

### 1️⃣ Installation
```bash
pip install -r requirements.txt
```

### 2️⃣ Lancement
```bash
python start_admin.py
```

**Ou directement :**
```bash
python admin_server.py
```

Le navigateur s'ouvre automatiquement sur http://127.0.0.1:8000

---

## 📊 Fonctionnalités

✅ **Statistiques temps réel**
- Nombre total de licences
- Licences actives/suspendues/bloquées
- Statuts de paiement (paid/pending/late)
- Vérification mises à jour système

✅ **Gestion licences**
- Création nouvelle licence client
- Test/validation clé de licence
- Suspension temporaire (facture impayée)
- Réactivation après régularisation
- Blocage définitif (fraude)

✅ **Intégrations**
- Core License Manager (P7.6-P7.8)
- Billing System (P8.2)
- Auto-Update System (P8.1)

---

## 🏗️ Architecture (Option A - Local-First)

```
Navigateur Web (localhost:8000)
    ↓
admin_server.py (FastAPI)
    ↓
core/license_manager.py
core/update/auto_update.py
    ↓
licenses_store.json (chiffré AES-256)
```

**🔒 Zéro cloud, zéro coût, 100% local**

---

## 🧪 Tests

```bash
# Terminal 1 : Lancer serveur
python start_admin.py

# Terminal 2 : Lancer tests
python test_ui_option_a.py
```

**Résultat attendu : 9/9 tests PASS**

---

## 📚 Documentation

- **Guide complet** : `PHASE_UI_OPTION_A_COMPLETE.md`
- **API interactive** : http://127.0.0.1:8000/docs (Swagger)
- **Tests** : `test_ui_option_a.py`

---

## 🔑 Endpoints API

| Endpoint | Description |
|----------|-------------|
| `GET /api/stats/licenses` | Statistiques licences |
| `GET /api/stats/billing` | Statistiques paiements |
| `GET /api/stats/update` | Statut auto-update |
| `POST /api/licenses/create` | Créer licence |
| `POST /api/licenses/test` | Tester clé |
| `POST /api/licenses/suspend` | Suspendre |
| `POST /api/licenses/reactivate` | Réactiver |

Documentation complète : http://127.0.0.1:8000/docs

---

## ⚙️ Configuration

**Serveur :**
- Host : `127.0.0.1` (localhost uniquement)
- Port : `8000`
- Auto-refresh : 30 secondes

**Modification :**
Éditez `admin_server.py` lignes 65-67 pour changer host/port.

---

## 🛠️ Dépannage

### Serveur ne démarre pas
```bash
# Vérifier dépendances
pip install fastapi uvicorn pydantic requests

# Vérifier port disponible
netstat -an | findstr :8000
```

### Module non trouvé
```bash
# Vérifier structure projet
python -c "import sys; print(sys.path)"

# Réinstaller dépendances
pip install --force-reinstall -r requirements.txt
```

### Tests échouent
- Assurez-vous que `admin_server.py` est lancé
- Vérifiez que le port 8000 est accessible
- Vérifiez que `licenses_store.json` existe

---

## 📅 Version

- **Phase** : UI Option A
- **Date** : 22 novembre 2025
- **Auteur** : Alexandre Rubicondo - AR-Project
- **Universal** : v8.1.0+

---

**L'intelligence créative - La machine au pouvoir de l'humain** 🚀
