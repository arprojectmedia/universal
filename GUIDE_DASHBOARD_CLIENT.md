# 📊 GUIDE DASHBOARD CLIENT - UNIVERSAL PRO

## 🎯 Vue d'ensemble

Le **Dashboard Client Universal Pro** est votre espace central pour gérer votre licence, configurer vos projets et suivre votre activité. Interface moderne et intuitive, conçue pour les professionnels de l'audiovisuel.

---

## 🚀 Accès au Dashboard

### **URL d'accès:**
```
http://127.0.0.1:8000/client
```

### **Première connexion:**
1. Lancez le serveur Universal Pro
2. Ouvrez votre navigateur
3. Accédez à l'URL ci-dessus
4. Le dashboard se charge automatiquement

---

## 🏠 INTERFACE PRINCIPALE

### **Header (En-tête)**

#### **Logo & Branding**
- Logo AR-Project (coin supérieur gauche)
- Titre "UNIVERSAL PRO"
- Baseline: "La machine au pouvoir de l'humain"

#### **Informations système**
- **Badge Version:** Affiche la version installée (ex: "Version 8.1.0")
- **Statut Licence:** Indique l'état de votre licence
  - ✅ **ACTIVE** (vert) → Licence valide
  - ❌ **EXPIRED** (rouge) → Licence expirée
  - ⚠️ **SUSPENDED** (orange) → Licence suspendue
- **Date d'expiration:** "Valable jusqu'au [date]"

---

### **Sidebar (Menu latéral)**

#### **Navigation principale:**

1. **🏠 Accueil**
   - Retour au dashboard principal
   - Page actuelle (surlignée en bleu)

2. **➕ Nouveau projet**
   - Créer un nouveau projet vidéo
   - ⚠️ *Fonctionnalité à venir*

3. **📁 Mes projets**
   - Voir la liste de vos projets
   - ⚠️ *Fonctionnalité à venir*

4. **📜 Historique**
   - Timeline de vos activités
   - ⚠️ *Fonctionnalité à venir*

5. **🎓 Formation & Tutoriels**
   - Guides vidéo et documentation
   - ⚠️ *Fonctionnalité à venir*

6. **❓ Aide & Support**
   - Centre d'aide et tickets
   - ⚠️ *Fonctionnalité à venir*

7. **⚙️ Intégrations & API**
   - Configurer vos clés API (OpenAI, etc.)
   - Gérer les modules premium
   - ✅ **Opérationnel** → [Voir guide dédié](CLIENT_INTEGRATIONS_README.md)

8. **🔑 Activer une licence**
   - Saisir une nouvelle clé de licence
   - Renouveler votre licence
   - ✅ **Opérationnel**

---

## 📊 CARTES DU DASHBOARD

### **1. Statut de votre licence** 🔑

#### **Informations affichées:**

##### **Badge d'état**
- **ACTIVE** (vert) → Licence fonctionnelle
- **EXPIRED** (rouge) → Nécessite renouvellement
- **SUSPENDED** (orange) → Contactez le support

##### **Appareils utilisés**
- Exemple: "1 / 3"
- Indique le nombre d'appareils activés sur le nombre maximum autorisé
- **Conseil:** Gérez vos appareils pour libérer des slots

##### **Date de renouvellement**
- Format: JJ/MM/AAAA
- Exemple: "31/12/2026"
- **Alerte:** Vous recevrez une notification 30 jours avant expiration

##### **Type de client**
- Affiche votre catégorie (ex: "Client Professionnel")
- Détermine les fonctionnalités disponibles

#### **Action disponible:**
- **Bouton "Gérer mes appareils"**
  - ⚠️ *Fonctionnalité à venir*
  - Permettra de lister et désactiver des appareils

---

### **2. Mode Universal** ⚡

Le **Mode Universal** détermine la qualité et la vitesse de traitement de vos projets.

#### **Modes disponibles:**

##### **🔷 SUPÉRIEUR**
- **Qualité:** Élevée
- **Vitesse:** Optimisée
- **Usage recommandé:**
  - Projets clients standards
  - Exports rapides en haute qualité
  - Balance parfaite qualité/temps

##### **💎 PRESTIGE** (Mode par défaut)
- **Qualité:** Maximale
- **Vitesse:** Adaptée
- **Traitements:** Avancés (AI, HDR, 8K)
- **Usage recommandé:**
  - Projets premium
  - Cinématique professionnelle
  - Exports de qualité studio

##### **⚡ LITE**
- **Qualité:** Standard
- **Vitesse:** Rapide
- **Usage recommandé:**
  - Tests et previews
  - Projets légers
  - Prototypages rapides

#### **Changement de mode:**
1. Cliquez sur le mode souhaité
2. Le mode se sélectionne immédiatement (bordure bleue)
3. Une notification confirme "Mode changé vers [X] avec succès"
4. **Le changement est sauvegardé automatiquement**
5. Rechargez la page → Le mode reste sélectionné

#### **Informations complémentaires:**
- 💡 **Astuce:** Vous pouvez changer de mode à tout moment
- ⚠️ **Restriction:** Certains modes peuvent être réservés selon votre type de licence
- 🔄 **Effet immédiat:** Les nouveaux projets utilisent le mode sélectionné

---

### **3. Activité & Mises à jour** 📊

Suivi de votre activité et gestion des versions du système.

#### **Colonne gauche: Activité récente**

##### **Projets traités**
- Nombre de projets complétés cette semaine
- Exemple: "7 projets"
- Réinitialise chaque lundi

##### **Total exportations**
- Cumul de tous les fichiers exportés depuis l'installation
- Exemple: "142 fichiers"
- Compteur permanent

##### **Temps moyen / projet**
- Durée moyenne de traitement par projet
- Exemple: "33 secondes"
- Calculé sur les 100 derniers projets

##### **Dernier export**
- Date et heure du dernier fichier exporté
- Exemple: "Aujourd'hui, 14:32"
- Format: "Il y a X jours" ou "Aujourd'hui, HH:MM"

#### **Colonne droite: Mises à jour**

##### **Version installée**
- Version actuelle de Universal Pro
- Exemple: "8.1.0"
- Format: MAJOR.MINOR.PATCH

##### **Statut des mises à jour**
- ✅ **"Système à jour"** (vert) → Dernière version installée
- 🔄 **"Mise à jour disponible"** (orange) → Nouvelle version détectée

##### **Vérifier les mises à jour**
1. Cliquez sur le bouton "Vérifier les mises à jour"
2. Le système interroge le serveur AR-Project
3. **Si mise à jour disponible:**
   - Message: "⚠️ Nouvelle version disponible : [version]"
   - Instruction: "Contactez AR-Project pour mettre à jour votre système"
   - Contact: support@ar-project.fr
4. **Si système à jour:**
   - Message: "✓ Votre système est à jour ([version])"
   - Confirmation pendant 5 secondes

---

## 🔔 SYSTÈME DE NOTIFICATIONS

Le dashboard utilise un système de notifications élégant pour vous informer des actions.

### **Types de notifications:**

#### **✅ Notification SUCCESS (verte)**
- Apparaît en haut à droite
- Exemples:
  - "Mode changé vers 'Prestige' avec succès"
  - "Clés API sauvegardées avec succès"
  - "Licence activée avec succès"

#### **❌ Notification ERROR (rouge)**
- Apparaît en haut à droite
- Exemples:
  - "Impossible de changer le mode. Veuillez réessayer."
  - "Erreur de connexion au serveur"
  - "Clé de licence invalide"

### **Comportement:**
- **Durée:** 4 secondes d'affichage
- **Animation:** Slide-in depuis la droite
- **Disparition:** Slide-out automatique
- **Empilage:** Plusieurs notifications peuvent s'afficher simultanément

---

## 🔄 AUTO-REFRESH

Le dashboard se met à jour automatiquement pour afficher les données les plus récentes.

### **Fréquence:**
- **Refresh automatique:** Toutes les 5 minutes
- **Au chargement:** Données récupérées immédiatement
- **Manuel:** Rechargez la page (F5) pour forcer l'actualisation

### **Données actualisées:**
- Statut de la licence
- Appareils utilisés
- Statistiques d'activité
- Version système
- Mode Universal sélectionné

---

## 🆘 BANDEAU D'AIDE (Footer)

### **Accès rapide:**

1. **📖 Guide de démarrage rapide**
   - ⚠️ *Fonctionnalité à venir*
   - Documentation complète pour nouveaux utilisateurs

2. **💬 FAQ Universal**
   - ⚠️ *Fonctionnalité à venir*
   - Questions fréquemment posées

3. **📧 Contacter le support**
   - Email: support@ar-project.fr
   - ✅ **Opérationnel**
   - Réponse sous 24h (jours ouvrés)

---

## 📱 RESPONSIVE DESIGN

Le dashboard s'adapte à toutes les tailles d'écran.

### **Desktop (> 1024px)**
- Sidebar 260px + Main content
- Affichage complet de toutes les fonctionnalités
- Grid 3 colonnes pour les cartes

### **Tablet (768px - 1024px)**
- Sidebar 200px + Main content
- Cartes en 2 colonnes
- Textes adaptés

### **Mobile (< 768px)**
- Sidebar cachée (menu hamburger à venir)
- Main content pleine largeur
- Cartes empilées verticalement
- Footer en colonne

---

## 🔗 NAVIGATION AVANCÉE

### **Raccourcis clavier** (à venir)
- `Alt + H` → Retour à l'accueil
- `Alt + I` → Intégrations & API
- `Alt + L` → Activer une licence
- `F5` → Recharger le dashboard

### **URLs directes:**
```
http://127.0.0.1:8000/client               → Dashboard principal
http://127.0.0.1:8000/client/activation    → Activation licence
http://127.0.0.1:8000/client/integrations  → Intégrations & API
```

---

## ⚠️ RÉSOLUTION DE PROBLÈMES

### **Le dashboard ne charge pas**
1. Vérifiez que le serveur est démarré: `python admin_server.py`
2. Vérifiez l'URL: http://127.0.0.1:8000/client
3. Videz le cache du navigateur (Ctrl+Shift+Del)
4. Essayez en navigation privée

### **Les données ne s'affichent pas**
1. Ouvrez la console du navigateur (F12)
2. Vérifiez les erreurs dans l'onglet "Console"
3. Vérifiez l'onglet "Network" → Requête `/api/client/dashboard` doit être 200 OK
4. Si erreur 500 → Vérifiez les logs du serveur

### **Le changement de mode ne fonctionne pas**
1. Vérifiez la connexion au serveur
2. Consultez la console (F12) pour erreurs JavaScript
3. Vérifiez que l'endpoint PATCH `/api/client/mode` répond (200 OK)
4. Rechargez la page et réessayez

### **Notifications n'apparaissent pas**
1. Vérifiez que JavaScript est activé
2. Désactivez les bloqueurs de publicités (ils peuvent bloquer les popups)
3. Vérifiez la console (F12) pour erreurs

### **Le serveur ne démarre pas (port 8000 occupé)**
```powershell
# Windows: Trouver le processus utilisant le port 8000
Get-NetTCPConnection -LocalPort 8000

# Arrêter le processus
Stop-Process -Id [PID] -Force
```

---

## 🔒 SÉCURITÉ & CONFIDENTIALITÉ

### **Données locales uniquement (Option A)**
- ✅ Toutes les données restent sur votre machine
- ✅ Aucune connexion cloud obligatoire
- ✅ Clés API chiffrées AES-256 (AI-Fortress)
- ✅ Licence stockée localement

### **Recommandations:**
- 🔒 Ne partagez jamais votre clé de licence
- 🔒 Sauvegardez régulièrement votre dossier `data/`
- 🔒 Utilisez un pare-feu pour bloquer l'accès externe au port 8000
- 🔒 Changez régulièrement vos clés API tierces

---

## 📊 STATISTIQUES & PERFORMANCES

### **Temps de chargement typiques:**
- **Dashboard initial:** ~200ms
- **Appel API dashboard:** <100ms
- **Changement de mode:** <50ms
- **Vérification updates:** <200ms

### **Consommation mémoire:**
- **Dashboard HTML/CSS/JS:** ~2 MB
- **Connexions WebSocket:** 0 (polling uniquement)
- **Requêtes par session:** ~10-15

---

## 🎓 BONNES PRATIQUES

### **Gestion de licence**
1. ✅ Vérifiez régulièrement la date d'expiration
2. ✅ Ne dépassez pas le nombre d'appareils autorisés
3. ✅ Renouvelez 30 jours avant expiration
4. ✅ Conservez une copie de votre clé de licence

### **Optimisation workflow**
1. ✅ Utilisez le mode **LITE** pour les tests rapides
2. ✅ Utilisez le mode **SUPÉRIEUR** pour les projets clients
3. ✅ Réservez le mode **PRESTIGE** pour les projets premium
4. ✅ Configurez vos clés API dès la première utilisation

### **Maintenance**
1. ✅ Vérifiez les mises à jour chaque semaine
2. ✅ Sauvegardez vos projets régulièrement
3. ✅ Consultez l'historique pour analyser vos performances
4. ✅ Contactez le support en cas de problème persistant

---

## 📧 SUPPORT & CONTACT

### **Besoin d'aide ?**

#### **Support technique:**
- 📧 Email: support@ar-project.fr
- ⏱️ Délai de réponse: 24h (jours ouvrés)
- 🌐 Dashboard admin: http://127.0.0.1:8000/

#### **Documentation:**
- 📖 Guide complet: [RECAP_CLIENT_DASHBOARD_TRANSFORMATION.md](RECAP_CLIENT_DASHBOARD_TRANSFORMATION.md)
- 📖 Guide Intégrations: [CLIENT_INTEGRATIONS_README.md](CLIENT_INTEGRATIONS_README.md)
- 📖 API Docs: http://127.0.0.1:8000/docs

#### **Réseaux sociaux:**
- 🐦 Twitter: @ARProjectFr (à venir)
- 💼 LinkedIn: AR-Project (à venir)
- 🎥 YouTube: Tutoriels Universal Pro (à venir)

---

## 🎉 CONCLUSION

Le **Dashboard Client Universal Pro** est conçu pour vous offrir une expérience fluide et professionnelle. Toutes les informations essentielles sont accessibles en un coup d'œil, et les actions courantes sont à portée de clic.

### **Prochaines évolutions:**
- 🔜 Gestion avancée des appareils
- 🔜 Création de projets via l'interface
- 🔜 Bibliothèque de projets avec miniatures
- 🔜 Timeline d'activité détaillée
- 🔜 Système de tickets support intégré
- 🔜 Formation vidéo interactive

---

**Dashboard Client Universal Pro - Guide Utilisateur v1.0**  
**Date:** Janvier 2025  
**Auteur:** AR-Project  
**Contact:** support@ar-project.fr
