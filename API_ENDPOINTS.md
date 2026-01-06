# 🔌 API ENDPOINTS - UNIVERSAL PRO ADMIN

**Documentation rapide des endpoints disponibles**

---

## 📊 STATISTIQUES

### GET /api/stats/licenses
**Description :** Statistiques globales sur les licences

**Response :**
```json
{
  "total": 29,
  "active": 28,
  "suspended": 1,
  "blocked": 0,
  "deleted": 0,
  "expired": 0
}
```

### GET /api/stats/billing
**Description :** Statistiques sur les paiements clients

**Response :**
```json
{
  "paid": 25,
  "pending": 2,
  "late": 1,
  "trial": 1,
  "canceled": 0
}
```

### GET /api/stats/update
**Description :** Statut du système de mise à jour

**Response (à jour) :**
```json
{
  "current_version": "8.1.0",
  "current_phase": "P8.1",
  "server_version": "8.1.0",
  "status": "up_to_date"
}
```

**Response (update disponible) :**
```json
{
  "current_version": "8.1.0",
  "server_version": "8.2.0",
  "status": "update_available",
  "release_date": "2025-11-25",
  "changelog": [
    "Nouvelle fonctionnalité X",
    "Correction bug Y"
  ],
  "size_mb": 125
}
```

---

## 🔑 GESTION LICENCES

### POST /api/licenses/create
**Description :** Crée une nouvelle licence client

**Request Body :**
```json
{
  "client_name": "Agence Marketing Pro",
  "max_devices": 5,
  "billing_plan": "Annuel 2200€",
  "billing_status": "paid",
  "notes": "Client VIP - Installation prévue 01/12"
}
```

**Response :**
```json
{
  "success": true,
  "license_key": "UNIV-2025-AGEN-001",
  "client_name": "Agence Marketing Pro",
  "max_devices": 5,
  "billing_plan": "Annuel 2200€",
  "billing_status": "paid",
  "created_at": "2025-11-22T14:30:00",
  "message": "Licence créée avec succès pour Agence Marketing Pro"
}
```

### POST /api/licenses/test
**Description :** Teste/valide une clé de licence

**Request Body :**
```json
{
  "license_key": "UNIV-2025-AGEN-001"
}
```

**Response (valide) :**
```json
{
  "valid": true,
  "status": "active",
  "expired": false,
  "client_name": "Agence Marketing Pro",
  "devices_count": 3,
  "max_devices": 5,
  "billing_status": "paid",
  "created_at": "2025-11-22T14:30:00",
  "message": "Licence active - Agence Marketing Pro"
}
```

**Response (invalide) :**
```json
{
  "valid": false,
  "status": "not_found",
  "message": "Clé de licence introuvable"
}
```

### POST /api/licenses/suspend
**Description :** Suspend temporairement une licence (facture impayée)

**Request Body :**
```json
{
  "license_key": "UNIV-2025-AGEN-001",
  "reason": "Facture impayée depuis 30 jours"
}
```

**Response :**
```json
{
  "success": true,
  "license_key": "UNIV-2025-AGEN-001",
  "status": "suspended",
  "message": "Licence SUSPENDUE - Facture impayée depuis 30 jours"
}
```

### POST /api/licenses/reactivate
**Description :** Réactive une licence suspendue ou bloquée

**Request Body :**
```json
{
  "license_key": "UNIV-2025-AGEN-001",
  "reason": "Paiement reçu - Compte régularisé"
}
```

**Response :**
```json
{
  "success": true,
  "license_key": "UNIV-2025-AGEN-001",
  "status": "active",
  "message": "Licence réactivée: Agence Marketing Pro"
}
```

### POST /api/licenses/block
**Description :** Bloque définitivement une licence (fraude, abus)

**Request Body :**
```json
{
  "license_key": "UNIV-2025-FRAUD-001",
  "reason": "Détection de clés piratées sur forum"
}
```

**Response :**
```json
{
  "success": true,
  "license_key": "UNIV-2025-FRAUD-001",
  "status": "blocked",
  "message": "Licence BLOQUÉE - Détection de clés piratées sur forum"
}
```

### GET /api/licenses/list
**Description :** Liste toutes les licences avec filtres optionnels

**Query Parameters :**
- `status` (optional) : `active`, `suspended`, `blocked`, `deleted`
- `billing_status` (optional) : `paid`, `pending`, `late`, `trial`, `canceled`

**Examples :**
```
GET /api/licenses/list
GET /api/licenses/list?status=active
GET /api/licenses/list?billing_status=pending
GET /api/licenses/list?status=active&billing_status=paid
```

**Response :**
```json
{
  "count": 3,
  "licenses": [
    {
      "license_key": "UNIV-2025-AGEN-001",
      "client_name": "Agence Marketing Pro",
      "status": "active",
      "billing_status": "paid",
      "max_devices": 5,
      "devices_count": 3,
      "created_at": "2025-11-22T14:30:00"
    },
    {
      "license_key": "UNIV-2025-STAR-002",
      "client_name": "StartupXYZ",
      "status": "suspended",
      "billing_status": "late",
      "max_devices": 3,
      "devices_count": 2,
      "created_at": "2025-11-20T10:15:00"
    }
  ]
}
```

---

## 💳 BILLING

### POST /api/billing/update
**Description :** Met à jour les informations de facturation d'une licence

**Request Body :**
```json
{
  "license_key": "UNIV-2025-AGEN-001",
  "billing_status": "late",
  "billing_plan": "Annuel 2200€",
  "next_due_date": "2025-12-15",
  "billing_notes": "Relance envoyée le 20/11 - Client a promis paiement sous 5 jours"
}
```

**Billing Status valides :**
- `paid` : À jour
- `pending` : Facture envoyée, en attente
- `late` : Retard de paiement
- `trial` : Période d'essai
- `canceled` : Abonnement annulé

**Response :**
```json
{
  "success": true,
  "license_key": "UNIV-2025-AGEN-001",
  "billing_status": "late",
  "message": "Statut de facturation mis à jour: late"
}
```

---

## 🔍 HEALTH CHECK

### GET /health
**Description :** Vérification état du serveur

**Response :**
```json
{
  "status": "ok",
  "service": "Universal Pro Admin Server",
  "license_module": true,
  "update_module": true,
  "timestamp": "2025-11-22T15:45:32.123456"
}
```

---

## ❌ CODES ERREURS

### 400 Bad Request
Paramètres invalides (ex: billing_status incorrect)
```json
{
  "detail": "Statut invalide. Valeurs acceptées: paid, pending, late, trial, canceled"
}
```

### 404 Not Found
Ressource introuvable
```json
{
  "detail": "Licence introuvable"
}
```

### 500 Internal Server Error
Erreur serveur (problème module, sauvegarde, etc.)
```json
{
  "detail": "Erreur sauvegarde licence"
}
```

### 503 Service Unavailable
Module non disponible (license_manager ou auto_update non chargé)
```json
{
  "detail": "Module de licence non disponible"
}
```

---

## 🧪 TEST CURL

### Test rapide depuis terminal

```bash
# Health check
curl http://127.0.0.1:8000/health

# Stats licences
curl http://127.0.0.1:8000/api/stats/licenses

# Stats billing
curl http://127.0.0.1:8000/api/stats/billing

# Stats update
curl http://127.0.0.1:8000/api/stats/update

# Liste licences
curl http://127.0.0.1:8000/api/licenses/list

# Créer licence
curl -X POST http://127.0.0.1:8000/api/licenses/create \
  -H "Content-Type: application/json" \
  -d '{"client_name":"Test Client","max_devices":3,"billing_plan":"Mensuel 149€","billing_status":"paid"}'

# Tester licence
curl -X POST http://127.0.0.1:8000/api/licenses/test \
  -H "Content-Type: application/json" \
  -d '{"license_key":"UNIV-2025-TEST-001"}'

# Suspendre licence
curl -X POST http://127.0.0.1:8000/api/licenses/suspend \
  -H "Content-Type: application/json" \
  -d '{"license_key":"UNIV-2025-TEST-001","reason":"Test suspension"}'

# Réactiver licence
curl -X POST http://127.0.0.1:8000/api/licenses/reactivate \
  -H "Content-Type: application/json" \
  -d '{"license_key":"UNIV-2025-TEST-001","reason":"Test réactivation"}'
```

---

## 📚 DOCUMENTATION INTERACTIVE

**Swagger UI :** http://127.0.0.1:8000/docs

Interface web pour tester tous les endpoints directement.

**ReDoc :** http://127.0.0.1:8000/redoc

Documentation alternative plus détaillée.

---

## 🔗 INTÉGRATION JAVASCRIPT

```javascript
// Exemple d'appel depuis le dashboard

// GET request
async function getStats() {
  const response = await fetch('http://127.0.0.1:8000/api/stats/licenses');
  const data = await response.json();
  console.log(data);
}

// POST request
async function createLicense(clientData) {
  const response = await fetch('http://127.0.0.1:8000/api/licenses/create', {
    method: 'POST',
    headers: {
      'Content-Type': 'application/json'
    },
    body: JSON.stringify(clientData)
  });
  const result = await response.json();
  console.log(result);
}

// Usage
createLicense({
  client_name: "Nouveau Client",
  max_devices: 5,
  billing_plan: "Annuel 2200€",
  billing_status: "paid"
});
```

---

**Universal Pro Admin API v1.0**
AR-Project - L'intelligence créative 🚀
