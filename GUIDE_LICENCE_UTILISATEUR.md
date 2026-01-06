# 🔐 GUIDE UTILISATEUR - LICENCE UNIVERSAL

## 🎯 QU'EST-CE QUE LA LICENCE UNIVERSAL ?

La **Licence Universal** est un système de protection logicielle qui vous permet d'utiliser Universal de manière sécurisée et légale.

### Ce que vous devez savoir :

✅ **Chaque licence est unique** et liée à votre matériel  
✅ **Impossible à partager** avec d'autres personnes  
✅ **Différentes formules** selon vos besoins (solo ou agence)  
✅ **Activation simple** en une commande  
✅ **Support multilingue** (Français, Anglais, Chinois, Russe)

---

## 👤 LES TYPES DE LICENCE

### 🧑 CLIENT INDÉPENDANT

**Pour qui ?**  
Freelance, professionnel solo, créateur de contenu indépendant

**Limite :**  
✅ **1 machine maximum**

**Avantages :**
- Prix réduit
- Parfait pour usage personnel
- Licence liée à votre ordinateur

**Exemple d'utilisation :**
```
Un vidéaste indépendant utilise Universal sur son PC fixe
pour créer des vidéos drone pour ses clients.
```

---

### 🏢 AGENCE (SMA)

**Pour qui ?**  
Agences de communication, studios de production, équipes

**Limite :**  
✅ **5 machines maximum**

**Avantages :**
- Plusieurs postes de travail
- Équipe complète
- Gestion centralisée

**Exemple d'utilisation :**
```
Une agence dispose de 3 monteurs vidéo et 2 graphistes,
chacun peut utiliser Universal sur son propre poste.
```

---

## 🚀 ACTIVATION DE VOTRE LICENCE

### Étape 1 : Obtenir votre clé

Après votre achat, vous recevrez par email une **clé de licence** unique :

```
UNIVERSAL-CLIENT-2024-ABCD1234567890
```

⚠️ **Cette clé est personnelle et confidentielle**

### Étape 2 : Lancer Universal

```bash
python script.py
```

### Étape 3 : Activer votre licence

Au premier lancement, Universal vous demandera votre clé :

```
[ATTENTION] Aucune clé de licence trouvée
[LICENCE] Activation requise : veuillez entrer une clé de licence
```

**Deux méthodes d'activation :**

#### Méthode A : Via le menu Universal (recommandé)

1. Lancez Universal
2. Sélectionnez "Activer une licence" dans le menu
3. Entrez votre clé
4. Choisissez votre type (Indépendant / Agence)
5. Confirmez

#### Méthode B : Via Python (avancé)

```python
from license_manager import get_license_manager, CLIENT_TYPE_INDEPENDENT

manager = get_license_manager()

# Remplacez par votre vraie clé
success, message = manager.activate_license(
    "UNIVERSAL-CLIENT-2024-VOTRE-CLE",
    CLIENT_TYPE_INDEPENDENT  # ou CLIENT_TYPE_AGENCY
)

print(message)
```

### Étape 4 : Vérification

Si l'activation réussit, vous verrez :

```
✓ Activation réussie sur cette machine
[OK] ✓ Licence valide
  → Type de client : independent
  → Licence liée au hardware : a1b2c3d4...
  → Machines enregistrées : 1/1
```

🎉 **Vous pouvez maintenant utiliser Universal !**

---

## ❓ QUESTIONS FRÉQUENTES (FAQ)

### Q1 : Puis-je utiliser ma licence sur plusieurs ordinateurs ?

**Client indépendant** : Non, 1 seule machine  
**Agence** : Oui, jusqu'à 5 machines

### Q2 : Que se passe-t-il si je change d'ordinateur ?

Votre licence est liée au matériel de votre machine. Si vous changez d'ordinateur :

1. **Client indépendant** : Contactez le support pour transférer votre licence
2. **Agence** : Vous pouvez désactiver une ancienne machine et en ajouter une nouvelle (dans la limite de 5)

### Q3 : Puis-je prêter ma licence à un ami ?

❌ **Non, c'est interdit et techniquement impossible.**

Le système détecte automatiquement :
- Utilisation sur une autre machine
- Tentatives de duplication
- Partage illégal

**Conséquence** : Révocation immédiate de la licence.

### Q4 : Ma licence peut-elle être révoquée ?

Oui, dans les cas suivants :
- ❌ Partage illégal détecté
- ❌ Utilisation frauduleuse
- ❌ Non-paiement (abonnement)
- ❌ Violation des conditions d'utilisation

La révocation est **immédiate** et **à distance**.

### Q5 : Comment vérifier le statut de ma licence ?

```python
from license_manager import get_license_manager

manager = get_license_manager()
manager.print_license_status()
```

Ou simplement relancer Universal.

### Q6 : Que faire si j'ai un message "Licence invalide" ?

1. **Vérifiez votre connexion internet** (pour la vérification)
2. **Relancez Universal**
3. **Contactez le support** si le problème persiste

### Q7 : Mon travail est-il affecté si ma licence expire ?

**Non, Universal ne supprime rien.**

Mais vous ne pourrez plus :
- Lancer de nouveaux projets
- Exporter de nouvelles vidéos
- Utiliser les fonctionnalités premium

Vos fichiers existants restent intacts.

### Q8 : Puis-je upgrader de "Indépendant" à "Agence" ?

Oui, contactez le support commercial pour un upgrade.

### Q9 : Y a-t-il un mode d'essai gratuit ?

Contactez le support commercial pour demander une **licence d'évaluation** limitée dans le temps.

---

## 🆘 PROBLÈMES COURANTS

### ❌ "Aucune clé de licence trouvée"

**Cause** : Première utilisation ou licence non activée

**Solution** :
1. Suivez le guide d'activation ci-dessus
2. Vérifiez que vous avez bien votre clé de licence
3. Entrez-la via le menu ou en Python

---

### ❌ "Duplication détectée : clé déjà utilisée sur une autre machine"

**Cause** : Vous essayez d'utiliser votre licence sur une 2e machine (client indépendant)

**Solution** :
- **Si c'est votre machine** : Contactez le support (changement hardware ?)
- **Si vous avez changé de PC** : Demandez un transfert de licence
- **Si vous avez partagé** : ⚠️ Risque de révocation

---

### ❌ "Limite de machines dépassée : 6/5 machines"

**Cause** : Vous avez activé trop de machines (agence)

**Solution** :
1. Désactivez les anciennes machines inutilisées
2. Contactez le support pour gérer votre parc
3. Envisagez un upgrade si besoin

---

### ❌ "Licence révoquée"

**Cause** : Votre licence a été révoquée par l'éditeur

**Raisons possibles** :
- Partage illégal détecté
- Utilisation frauduleuse
- Violation des conditions

**Solution** :
1. **Contactez immédiatement le support**
2. Expliquez votre situation
3. Si erreur : réactivation possible
4. Si violation confirmée : achat nouvelle licence

---

### ❌ "Échec de vérification des révocations"

**Cause** : Problème de connexion au serveur de vérification

**Solution** :
- Vérifiez votre connexion internet
- Le système utilise automatiquement le cache local
- Relancez Universal quand la connexion est rétablie

---

## 📞 SUPPORT

### Avant de contacter le support

Préparez ces informations :

1. **Votre clé de licence** (les 4 premiers caractères suffisent)
2. **Nom de votre machine** : Visible dans le statut de licence
3. **Type de licence** : Indépendant ou Agence
4. **Message d'erreur exact**
5. **Captures d'écran** si possible

### Canaux de support

📧 **Email** : support@ar-project.com  
💬 **Discord** : [Lien du serveur]  
📱 **Téléphone** : [Numéro de support]

### Délai de réponse

- **Urgent** (licence bloquée) : < 24h
- **Standard** (questions) : 24-48h
- **Demandes commerciales** : 48-72h

---

## 📜 CONDITIONS D'UTILISATION

### Autorisations

✅ Utiliser Universal pour créer du contenu commercial  
✅ Utiliser Universal pour vos clients professionnels  
✅ Conserver vos créations après expiration de la licence  
✅ Mettre à jour Universal gratuitement (mêmes versions)

### Interdictions

❌ Partager votre licence avec d'autres utilisateurs  
❌ Revendre ou sous-louer votre licence  
❌ Contourner le système de protection  
❌ Utiliser sur plus de machines que prévu  
❌ Modifier le code du système de licence

### Responsabilités

**Vous êtes responsable de :**
- La confidentialité de votre clé de licence
- L'utilisation conforme aux conditions
- La mise à jour régulière d'Universal

**L'éditeur n'est pas responsable de :**
- Perte de données suite à mauvaise utilisation
- Problèmes liés à des modifications non autorisées
- Interruptions de service dues à révocations légitimes

---

## 🔐 CONFIDENTIALITÉ ET SÉCURITÉ

### Données collectées

Le système de licence collecte **uniquement** :

- ✅ **Empreinte hardware** (anonymisée, SHA256)
- ✅ **Nom de machine** (hostname)
- ✅ **Système d'exploitation** (Windows/Linux/Mac + version)
- ✅ **Date d'activation**
- ✅ **Dernière connexion**

### Données NON collectées

❌ Aucune donnée personnelle (nom, email, adresse)  
❌ Aucun fichier créé (vos vidéos/images)  
❌ Aucune donnée de navigation  
❌ Aucun tracking publicitaire

### Sécurité

🔒 **Chiffrement AES-256** pour toutes les données  
🔒 **Connexion HTTPS** pour les vérifications  
🔒 **Pas de serveur central** stockant vos créations  
🔒 **Conformité RGPD**

---

## 🎓 BONNES PRATIQUES

### ✅ À FAIRE

1. **Sauvegardez votre clé de licence** dans un endroit sûr
2. **Notez le nom de votre machine** pour référence
3. **Vérifiez régulièrement** le statut de votre licence
4. **Mettez à jour Universal** pour bénéficier des corrections
5. **Contactez le support** en cas de doute

### ❌ À ÉVITER

1. **Ne partagez JAMAIS votre clé** de licence
2. **N'installez pas sur plus de machines** que prévu
3. **Ne modifiez pas les fichiers** du système de licence
4. **N'essayez pas de contourner** les protections
5. **N'ignorez pas les messages** d'avertissement

---

## 📊 RÉCAPITULATIF RAPIDE

| Critère | Client Indépendant | Agence |
|---------|-------------------|--------|
| **Machines** | 1 | 5 |
| **Prix** | Standard | Premium |
| **Usage** | Personnel / Freelance | Équipe / Studio |
| **Partage** | ❌ Non | ❌ Non |
| **Transfert** | Support requis | Gestion flexible |

---

## 🌟 CONCLUSION

Le système de licence Universal est conçu pour être :

- 🔒 **Sécurisé** : Protection contre le partage illégal
- 💼 **Flexible** : Deux formules adaptées à vos besoins
- 🚀 **Simple** : Activation en quelques clics
- 🌍 **Universel** : Support multilingue
- ✅ **Équitable** : Protège les créateurs et les clients

**Merci d'utiliser Universal légalement !**

---

**Besoin d'aide ?** → support@ar-project.com  
**Documentation technique** → Voir GUIDE_LICENCE_SYSTEM.md  
**Achat de licence** → www.ar-project.com/universal

---

**Auteur** : AR-Project / Universal  
**Version** : 1.0.0  
**Date** : Novembre 2024
