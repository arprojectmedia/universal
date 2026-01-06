# 🤖 GUIDE UTILISATEUR - Automations & Notifications
## Universal Pro Admin - Interface de Surveillance

**Version** : 1.0  
**Date** : 26 novembre 2025  
**Module** : Interface Admin `/admin/automations`

---

## 📋 TABLE DES MATIÈRES

1. [Introduction](#introduction)
2. [Accès à l'interface](#accès-à-linterface)
3. [Tableau de bord](#tableau-de-bord)
4. [Automations disponibles](#automations-disponibles)
5. [Comprendre les résultats](#comprendre-les-résultats)
6. [Actions disponibles](#actions-disponibles)
7. [Notifications générées](#notifications-générées)
8. [FAQ](#faq)

---

## 🎯 INTRODUCTION

### Qu'est-ce que le système d'automations ?

Le **système d'automations** de Universal Pro Admin est un outil de surveillance intelligent qui vérifie automatiquement l'état de votre système pour détecter :

- 📅 **Licences expirantes** (< 7 jours)
- 💤 **Licences inactives** (> 30 jours sans utilisation)
- 🔑 **Clés API manquantes** (providers non configurés)
- ⚙️ **Modules critiques désactivés** (mode Prestige)

### Principe de fonctionnement

```
┌─────────────────────────────────────────────────────────────────┐
│                  CYCLE D'EXÉCUTION                              │
├─────────────────────────────────────────────────────────────────┤
│                                                                 │
│  1️⃣ DÉTECTION AUTOMATIQUE                                       │
│     • Exécution toutes les 2 minutes (auto-refresh)            │
│     • Lecture de licenses.json et integrations.json            │
│     • Calcul des métriques en temps réel                       │
│                                                                 │
│  2️⃣ ANALYSE & GÉNÉRATION                                        │
│     • Comparaison avec les seuils configurés                   │
│     • Génération notifications si anomalie détectée            │
│     • Stockage résultats en cache                              │
│                                                                 │
│  3️⃣ AFFICHAGE                                                   │
│     • Mise à jour interface admin                              │
│     • Badges colorés (vert, rouge, jaune)                      │
│     • Tableau détaillé des résultats                           │
│                                                                 │
└─────────────────────────────────────────────────────────────────┘
```

**🔒 Important** : Le système ne modifie **AUCUNE** donnée. Il ne fait que lire et analyser pour vous alerter.

---

## 🌐 ACCÈS À L'INTERFACE

### Méthode 1 : Via le Menu Admin

1. Connectez-vous à l'admin : `http://127.0.0.1:8002/admin`
2. Dans le menu latéral gauche, cliquez sur **"🤖 Automations"**

![Menu Navigation](https://via.placeholder.com/300x120/4CAF50/FFFFFF?text=Menu+Admin)

```
📊 Dashboard
🔐 API Keys Admin
🔔 Notifications
🤖 Automations     ← Cliquez ici
⬆️ Mises à jour
```

### Méthode 2 : URL Directe

```
http://127.0.0.1:8002/admin/automations
```

### Prérequis

- ✅ Serveur admin démarré (`python admin_server.py`)
- ✅ Port 8002 disponible
- ✅ Fichiers `licenses.json` et `integrations.json` présents

---

## 📊 TABLEAU DE BORD

### Vue d'ensemble

En haut de la page, 4 **cartes statistiques** affichent l'état global :

```
┌─────────────────────┬─────────────────────┬─────────────────────┬─────────────────────┐
│ AUTOMATIONS ACTIVES │ DERNIÈRE EXÉCUTION  │ NOTIFICATIONS       │ ÉTAT SYSTÈME        │
├─────────────────────┼─────────────────────┼─────────────────────┼─────────────────────┤
│        4            │  Il y a 2 min       │         3           │  ✅ Opérationnel    │
└─────────────────────┴─────────────────────┴─────────────────────┴─────────────────────┘
```

### Signification des Cartes

#### 1️⃣ Automations Actives

**Valeur affichée** : Nombre d'automations en cours d'exécution

```
4    →  Toutes les automations sont actives
3    →  Une automation est désactivée
0    →  Système arrêté
```

#### 2️⃣ Dernière Exécution

**Valeur affichée** : Temps écoulé depuis la dernière vérification

```
Il y a 2 min    →  Système à jour
Il y a 10 min   →  Auto-refresh ralenti
Jamais          →  Première utilisation
```

#### 3️⃣ Notifications

**Valeur affichée** : Nombre total de notifications générées

```
0     →  Aucune anomalie détectée ✅
1-3   →  Quelques alertes mineures ⚠️
>5    →  Attention requise 🔴
```

#### 4️⃣ État Système

**États possibles** :

| Badge | Signification | Action |
|-------|---------------|--------|
| ✅ **Opérationnel** | Moteur fonctionne correctement | Aucune |
| ⚠️ **Attention** | Quelques erreurs détectées | Consulter logs |
| 🔴 **Erreur** | Moteur en échec | Redémarrer serveur |

---

## 🔧 AUTOMATIONS DISPONIBLES

### 1. Détection Licences Expirantes

**🎯 Objectif** : Vous alerter avant l'expiration de votre licence

**Critères de détection** :
- ⚠️ **Warning** si < 7 jours restants
- 🔴 **Critical** si licence déjà expirée

**Exemple de notification** :
```
⚠️ Licence expire bientôt
Licence XXXX-XXXX-XXXX expire dans 5 jour(s)
[Renouveler maintenant]
```

**Action recommandée** : Contactez le support pour renouveler votre licence

---

### 2. Détection Licences Inactives

**🎯 Objectif** : Identifier les licences non utilisées depuis longtemps

**Critères de détection** :
- ⚠️ **Warning** si > 30 jours sans utilisation

**Exemple de notification** :
```
⚠️ Licence inactive
Licence XXXX-XXXX-XXXX inactive depuis 45 jour(s)
[Réactiver]
```

**Action recommandée** : Vérifiez si la licence est toujours nécessaire

---

### 3. Détection Clés API Manquantes

**🎯 Objectif** : S'assurer que tous les providers AI sont configurés

**Providers vérifiés** :
- 🤖 **OpenAI** (GPT-4, DALL-E)
- 🧠 **Anthropic** (Claude)
- 🔍 **Google** (Gemini)
- ☁️ **Azure** (OpenAI Services)
- 🎙️ **ElevenLabs** (Text-to-Speech)
- 🎨 **Stability** (Stable Diffusion)

**Exemple de notification** :
```
ℹ️ Clés API manquantes
3 provider(s) non configuré(s) : Azure, ElevenLabs, Stability
[Configurer maintenant]
```

**Action recommandée** : Accédez à **🔐 API Keys Admin** pour ajouter les clés

---

### 4. Détection Modules Critiques Désactivés

**🎯 Objectif** : Vérifier que les modules Prestige sont actifs

**Modules critiques** :
- 🧠 **Anthropic** (Claude 3.5 Sonnet)
- 🔍 **Google AI** (Gemini Ultra)
- ☁️ **Azure OpenAI** (GPT-4 Turbo)

**Exemple de notification** :
```
⚠️ Modules critiques désactivés
1 module(s) critique(s) désactivé(s) : Azure OpenAI
[Activer]
```

**Action recommandée** : Accédez à **🔐 API Keys Admin** → Modules → Activer

---

## 📋 COMPRENDRE LES RÉSULTATS

### Tableau des Automations

Le tableau principal affiche **6 colonnes** :

```
┌─────────────────────┬────────┬───────────────┬─────────────────┬───────────┬──────────────┐
│ AUTOMATION          │ ÉTAT   │ DERNIÈRE EXÉ. │ PROCHAINE EXÉ.  │ RÉSULTATS │ NOTIFICATIONS│
├─────────────────────┼────────┼───────────────┼─────────────────┼───────────┼──────────────┤
│ Licences expirantes │ ✅ Actif│ Il y a 2 min  │ Dans 2 minutes  │ 1 trouvé  │      1       │
│ Licences inactives  │ ✅ Actif│ Il y a 2 min  │ Dans 2 minutes  │ 0 trouvé  │      0       │
│ Clés API manquantes │ ✅ Actif│ Il y a 2 min  │ Dans 2 minutes  │ 3 trouvés │      1       │
│ Modules critiques   │ ✅ Actif│ Il y a 2 min  │ Dans 2 minutes  │ 1 trouvé  │      1       │
└─────────────────────┴────────┴───────────────┴─────────────────┴───────────┴──────────────┘
```

### Signification des Colonnes

#### 1️⃣ AUTOMATION

Nom lisible de l'automation exécutée.

#### 2️⃣ ÉTAT

| Badge | Signification |
|-------|---------------|
| ✅ **Actif** | Automation fonctionne correctement |
| ⏸️ **Inactif** | Automation désactivée manuellement |
| ⚠️ **Erreur** | Erreur d'exécution (voir logs) |

#### 3️⃣ DERNIÈRE EXÉCUTION

Timestamp relatif de la dernière vérification :
- `Il y a 2 min` → Récent
- `Il y a 10 min` → Moyen
- `Jamais` → Première fois

#### 4️⃣ PROCHAINE EXÉCUTION

Estimation de la prochaine vérification automatique :
- `Dans 2 minutes` → Auto-refresh actif
- `Manuel` → Nécessite clic sur "Exécuter maintenant"

#### 5️⃣ RÉSULTATS

Résumé des détections :
- `1 trouvé` → 1 licence expirante détectée
- `3 trouvés` → 3 clés API manquantes
- `0 trouvé` → Aucune anomalie

#### 6️⃣ NOTIFICATIONS

Nombre de notifications générées par cette automation lors de la dernière exécution.

---

## ⚡ ACTIONS DISPONIBLES

### 1. Exécuter Maintenant

**Bouton** : **"▶️ Exécuter maintenant"**

**Fonction** : Force une exécution immédiate de toutes les automations sans attendre le prochain auto-refresh (2 minutes).

**Quand l'utiliser** :
- ✅ Après avoir modifié une licence
- ✅ Après avoir ajouté une clé API
- ✅ Pour valider une correction immédiatement
- ✅ En cas de doute sur l'état du système

**Processus** :
```
Clic sur "Exécuter maintenant"
    ↓
Appel API : POST /api/admin/automations/run
    ↓
Exécution des 4 automations (~100ms)
    ↓
Affichage résultats actualisés
    ↓
Notifications générées si anomalies
```

**Résultat attendu** :
```
✅ Automations exécutées avec succès
4 automation(s) exécutée(s)
3 notification(s) générée(s)
```

---

### 2. Actualiser

**Bouton** : **"🔄 Actualiser"**

**Fonction** : Rafraîchit l'affichage des données sans réexécuter les automations.

**Quand l'utiliser** :
- ✅ Pour voir les résultats de la dernière exécution auto
- ✅ Pour vérifier si de nouvelles notifications sont apparues
- ✅ Après avoir laissé la page ouverte longtemps

**Différence avec "Exécuter maintenant"** :
```
Actualiser              VS      Exécuter maintenant
────────────────────────────────────────────────────
• Lit les résultats             • Réexécute les automations
• Instantané (~10ms)            • Prend ~100ms
• Pas de calcul                 • Recalcul complet
• Affichage seulement           • Génère nouvelles notifications
```

---

### 3. Auto-Refresh (Automatique)

**Fréquence** : **Toutes les 2 minutes (120 secondes)**

**Fonction** : L'interface se rafraîchit automatiquement en arrière-plan sans interaction utilisateur.

**Indicateur visuel** :
```
🔄 Actualisation automatique active
Prochaine mise à jour : dans 1 min 45 sec
```

**Pour désactiver** :
```javascript
// Dans la console navigateur (F12)
clearInterval(autoRefreshInterval);
```

---

## 🔔 NOTIFICATIONS GÉNÉRÉES

### Types de Notifications

Les notifications sont classées par **priorité** :

| Priorité | Badge | Usage | Exemples |
|----------|-------|-------|----------|
| **Critical** | 🔴 | Problème bloquant | Licence expirée |
| **Warning** | ⚠️ | Attention requise | Licence expire dans 5j |
| **Info** | ℹ️ | Information | 3 clés API manquantes |
| **Success** | ✅ | Tout va bien | Toutes automations OK |

### Affichage des Notifications

Les notifications apparaissent dans **2 endroits** :

#### 1️⃣ Page Automations

Section **"Détections en cours"** sous le tableau :

```
┌─────────────────────────────────────────────────────────┐
│ 🔔 DÉTECTIONS EN COURS (3)                              │
├─────────────────────────────────────────────────────────┤
│ ⚠️ Licence expire bientôt                               │
│    Licence XXXX-XXXX-XXXX expire dans 5 jour(s)        │
│    [Voir détails]                                       │
│                                                         │
│ ℹ️ Clés API manquantes                                  │
│    3 provider(s) non configuré(s) : Azure, ElevenLabs, │
│    Stability                                            │
│    [Configurer]                                         │
│                                                         │
│ ⚠️ Modules critiques désactivés                         │
│    1 module(s) critique(s) désactivé(s) : Azure OpenAI │
│    [Activer]                                            │
└─────────────────────────────────────────────────────────┘
```

#### 2️⃣ Page Notifications

**Lien** : Menu **"🔔 Notifications"**

Les notifications d'automations sont également visibles dans la page dédiée avec :
- Historique complet
- Filtres par priorité
- Actions rapides

---

## 💡 CAS D'USAGE

### Cas 1 : Licence expire dans 3 jours

**Situation** :
```
Vous accédez à /admin/automations
Carte "Notifications" affiche : 1
Tableau montre : "Licences expirantes → 1 trouvé"
```

**Actions** :
1. Consultez les **détections en cours**
2. Lisez la notification : "Licence expire dans 3 jour(s)"
3. Cliquez sur **[Renouveler maintenant]**
4. Contactez le support ou entrez une nouvelle clé

**Résultat** :
```
Après renouvellement :
• Cliquez "Exécuter maintenant"
• Notification disparaît
• État système : ✅ Opérationnel
```

---

### Cas 2 : Clés API manquantes

**Situation** :
```
Notification : "3 provider(s) non configuré(s) : Azure, ElevenLabs, Stability"
```

**Actions** :
1. Cliquez sur **[Configurer]** dans la notification
2. Vous êtes redirigé vers **🔐 API Keys Admin**
3. Ajoutez les clés API manquantes :
   - Azure API Key
   - ElevenLabs API Key
   - Stability API Key
4. Cliquez **"💾 Sauvegarder"**

**Résultat** :
```
Retournez à /admin/automations
• Cliquez "Exécuter maintenant"
• Notification mise à jour : "0 provider(s) non configuré(s)"
• Badge passe de ℹ️ à ✅
```

---

### Cas 3 : Modules Prestige désactivés

**Situation** :
```
Notification : "1 module(s) critique(s) désactivé(s) : Azure OpenAI"
```

**Actions** :
1. Accédez à **🔐 API Keys Admin**
2. Section **"Modules"**
3. Activez le toggle **Azure OpenAI** (vert)
4. Cliquez **"💾 Sauvegarder"**

**Résultat** :
```
Retournez à /admin/automations
• Cliquez "Exécuter maintenant"
• Notification disparaît
• Tous modules critiques actifs ✅
```

---

## ❓ FAQ

### Q1 : Pourquoi "Jamais" dans "Dernière exécution" ?

**R** : C'est la première fois que vous accédez à la page. Cliquez sur **"Exécuter maintenant"** pour lancer la première vérification.

---

### Q2 : L'auto-refresh ne fonctionne pas

**R** : Vérifiez que :
- ✅ La page est restée ouverte (pas d'onglet fermé)
- ✅ Le navigateur n'est pas en veille
- ✅ Le serveur admin est toujours en cours d'exécution

**Solution** : Cliquez sur **"🔄 Actualiser"** manuellement.

---

### Q3 : Notification "Licence inactive" mais je l'utilise

**R** : Le champ `last_used` dans `licenses.json` n'a pas été mis à jour. Vérifiez que :
- ✅ La licence est bien activée dans l'application
- ✅ Vous avez utilisé une fonctionnalité récemment
- ✅ Le fichier `licenses.json` n'est pas en lecture seule

---

### Q4 : Combien de temps les notifications restent-elles ?

**R** : Les notifications sont **stockées en mémoire** et disparaissent lors du redémarrage du serveur. Elles sont régénérées automatiquement à chaque exécution si le problème persiste.

---

### Q5 : Puis-je désactiver une automation ?

**R** : Non, pour le moment toutes les automations sont actives par défaut. Cette fonctionnalité sera ajoutée dans une future version.

---

### Q6 : Les automations modifient-elles mes données ?

**R** : **NON**. Le système est **100% lecture seule**. Il ne modifie jamais `licenses.json`, `integrations.json`, ou tout autre fichier. Il ne fait que détecter et alerter.

---

### Q7 : Puis-je changer la fréquence d'auto-refresh ?

**R** : Oui, modifiez cette ligne dans `templates/admin/automations.html` :

```javascript
// Actuellement : 120000 ms = 2 minutes
setInterval(loadAutomations, 120000);

// Pour 1 minute :
setInterval(loadAutomations, 60000);

// Pour 5 minutes :
setInterval(loadAutomations, 300000);
```

---

### Q8 : Comment voir les logs techniques ?

**R** : Dans la page `/admin/automations`, cliquez sur **"🔧 Informations techniques"** en bas de page pour voir :
- JSON brut des résultats
- Timestamps précis
- Détails des erreurs éventuelles

---

### Q9 : Notification "État système : Erreur"

**R** : Une ou plusieurs automations ont échoué. Actions :
1. Consultez les logs du serveur (`python admin_server.py`)
2. Vérifiez que `data/licenses.json` et `data/integrations.json` existent
3. Redémarrez le serveur si nécessaire

---

### Q10 : Puis-je exporter les notifications ?

**R** : Pas directement dans l'interface, mais vous pouvez :

```bash
# Via API
curl http://127.0.0.1:8002/api/admin/automations > automations_export.json
```

Ou copiez le JSON depuis **"🔧 Informations techniques"**.

---

## 📞 SUPPORT

### Besoin d'aide ?

- 📧 Email : support@universalpro.ai
- 📚 Documentation : `/docs/automation_engine.md`
- 🐛 Bugs : GitHub Issues

### Contributions

Le système d'automations est **open-source**. N'hésitez pas à :
- Proposer de nouvelles automations
- Améliorer les seuils de détection
- Ajouter des notifications personnalisées

---

**Guide créé le** : 26 novembre 2025  
**Version** : 1.0  
**Phase** : P10B - PRIORITÉ 6  
**Statut** : ✅ Production Ready
