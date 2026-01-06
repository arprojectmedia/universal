# GUIDE RAPIDE - GÉRER MES APPAREILS

## 🎯 Qu'est-ce que la gestion des appareils ?

La gestion des appareils vous permet de :
- **Voir** tous les ordinateurs où Universal est activé
- **Révoquer** un ancien PC (perdu, volé, cassé)
- **Migrer** votre licence vers un nouvel ordinateur

---

## 🚀 Comment accéder ?

### Étape 1 : Lancer Universal

```bash
python script.py
```

### Étape 2 : Choisir l'option [D]

Au démarrage, Universal vous propose :

```
═══════════════════════════════════════════════════════════════════════
OPTIONS DISPONIBLES
═══════════════════════════════════════════════════════════════════════
  [D] Gérer mes appareils (liste, révocation, migration)
  [C] Continuer vers Universal
═══════════════════════════════════════════════════════════════════════

Votre choix (D/C) [C]: D
```

**Tapez `D` puis Entrée**

---

## 📱 Interface de gestion

### Vue principale

```
══════════════════════════════════════════════════════════════════════
UNIVERSAL - GÉRER MES APPAREILS
══════════════════════════════════════════════════════════════════════

[INFO] Client: Ma Société
[INFO] Licence: UNIV-1234-5678-9ABC-DEF0

[INFO] Appareils autorisés: 5
[INFO] Appareils actifs: 3/5

──────────────────────────────────────────────────────────────────────
APPAREILS ENREGISTRÉS:
──────────────────────────────────────────────────────────────────────

[1] ✓ PC-Bureau-Windows (CET APPAREIL)
    Plateforme: Windows 11
    Statut: ACTIVE
    Activé le: 15/11/2025 09:30
    Dernière utilisation: 20/11/2025 18:45

[2] ✓ MacBook-Pro-Studio
    Plateforme: macOS 14.0
    Statut: ACTIVE
    Activé le: 10/11/2025 14:20
    Dernière utilisation: 19/11/2025 16:30

[3] ✗ Ancien-PC-Portable
    Plateforme: Windows 10
    Statut: REVOKED
    Activé le: 01/11/2025 10:00
    Dernière utilisation: 05/11/2025 12:15

──────────────────────────────────────────────────────────────────────
ACTIONS DISPONIBLES:
  [R] Révoquer un appareil
  [M] Migrer vers un nouvel ordinateur
  [C] Afficher code de migration actif
  [0] Retour
──────────────────────────────────────────────────────────────────────

Votre choix :
```

### Légende des symboles

- `✓` = Appareil **ACTIF** (fonctionnel)
- `⟳` = Appareil **EN MIGRATION** (en cours de transfert)
- `✗` = Appareil **RÉVOQUÉ** (désactivé)

---

## 🔧 Cas d'usage

### Cas 1 : Révoquer un appareil

**Quand l'utiliser ?**
- PC cassé/volé/perdu
- PC vendu/donné
- Libérer un slot pour nouveau PC

**Procédure** :

1. Taper `R` (Révoquer)
2. Choisir le numéro de l'appareil à révoquer
3. Confirmer avec `o` (oui)

**Exemple** :
```
Votre choix : R

[ATTENTION] Cette action libérera un slot d'activation
[INFO] Vous pourrez ensuite activer Universal sur un nouvel appareil

  [1] PC-Bureau-Windows - Windows 11
  [2] MacBook-Pro-Studio - macOS 14.0

Numéro de l'appareil à révoquer (0 pour annuler) : 2

[CONFIRMER] Révoquer 'MacBook-Pro-Studio' ? (o/N) : o

[SUCCESS] Appareil 'MacBook-Pro-Studio' révoqué
[INFO] Un nouveau slot d'activation est maintenant disponible
```

**⚠️ Note** : Vous ne pouvez pas révoquer l'appareil sur lequel vous êtes actuellement connecté.

---

### Cas 2 : Migrer vers un nouvel ordinateur

**Quand l'utiliser ?**
- Nouveau PC acheté
- Changement de machine principale
- Upgrade hardware

**Procédure complète** :

#### Sur l'ANCIEN PC :

1. Lancer Universal : `python script.py`
2. Choisir `[D] Gérer mes appareils`
3. Taper `M` (Migrer)
4. Confirmer avec `o`
5. **Noter le code MIG-XXXX-XXXX**

**Exemple** :
```
Votre choix : M

══════════════════════════════════════════════════════════════════════
MIGRER VERS UN NOUVEL ORDINATEUR
══════════════════════════════════════════════════════════════════════

[INFO] Cette fonction génère un code de migration pour transférer
       votre licence vers un nouvel ordinateur.

[ÉTAPES]
  1. Un code MIG-XXXX-XXXX sera généré
  2. Notez ce code précieusement
  3. Sur le nouvel ordinateur, lancez Universal
  4. Choisissez 'J'ai un code de migration'
  5. Entrez le code MIG
  6. Cet appareil sera automatiquement désactivé

[CONFIRMER] Générer un code de migration ? (o/N) : o

══════════════════════════════════════════════════════════════════════
CODE DE MIGRATION GÉNÉRÉ
══════════════════════════════════════════════════════════════════════

Votre code: MIG-7F2A-9C41

Validité: 24 heures
Usage: Une seule fois

⚠️  IMPORTANT:
  • Notez ce code dans un endroit sûr
  • Ce code permet de transférer votre licence
  • Ne le partagez avec personne
  • Une fois utilisé, cet appareil sera désactivé
══════════════════════════════════════════════════════════════════════
```

#### Sur le NOUVEAU PC :

1. Installer Universal sur le nouveau PC
2. Lancer : `python script.py`
3. Au menu d'activation, indiquer que vous avez un code migration
4. Entrer le code `MIG-XXXX-XXXX`
5. ✅ Migration terminée !

**Exemple** :
```
=== ACTIVATION LICENCE REQUISE ===

[INFO] Cette machine n'a pas de licence Universal active

Avez-vous un code de migration ? (o/N): o

Code de migration: MIG-7F2A-9C41

[SUCCESS] MIGRATION RÉUSSIE
[OK] Licence transférée vers ce nouvel appareil
[OK] Ancien appareil révoqué automatiquement
```

**⚠️ Important** :
- Le code expire après **24 heures**
- Le code est **à usage unique** (invalidé après utilisation)
- L'ancien PC sera **automatiquement révoqué**

---

### Cas 3 : Afficher un code migration actif

**Quand l'utiliser ?**
- Vous avez généré un code mais l'avez perdu
- Vous voulez vérifier si un code existe

**Procédure** :

1. Taper `C` (Code actif)
2. Le code s'affiche s'il existe

**Exemple** :
```
Votre choix : C

══════════════════════════════════════════════════════════════════════
CODE DE MIGRATION ACTIF
══════════════════════════════════════════════════════════════════════

Code actif: MIG-7F2A-9C41
Validité: 24 heures

[INFO] Utilisez ce code sur votre nouvel ordinateur
```

Si aucun code actif :
```
[INFO] Aucun code de migration actif
[INFO] Utilisez [M] pour générer un nouveau code
```

---

## ❓ Questions fréquentes (FAQ)

### Q1 : Combien d'appareils puis-je avoir ?

**R** : Selon votre licence :
- **Freelance** : 1 appareil
- **Studio** : 5 appareils
- **Agency** : 10 appareils
- **Enterprise** : 40+ appareils

Vous voyez votre quota dans l'interface : `Appareils actifs: 3/5`

---

### Q2 : Que se passe-t-il si je révoque un appareil ?

**R** : 
- L'appareil est marqué comme **RÉVOQUÉ**
- Universal ne fonctionnera plus sur cet appareil
- Le slot est **libéré immédiatement**
- Vous pouvez activer un nouvel appareil

---

### Q3 : Puis-je annuler une révocation ?

**R** : Non, une révocation est **définitive**. Si vous voulez réutiliser cet appareil, vous devrez :
1. Utiliser un slot disponible
2. OU révoquer un autre appareil
3. Puis réactiver normalement

---

### Q4 : Le code migration a expiré, que faire ?

**R** : Générez un nouveau code :
1. Retourner sur l'ancien PC
2. `[D] Gérer mes appareils`
3. `[M] Migrer vers un nouvel ordinateur`
4. Un nouveau code sera généré (l'ancien est supprimé)

---

### Q5 : J'ai perdu mon code migration

**R** : 
1. Retourner sur l'ancien PC
2. `[D] Gérer mes appareils`
3. `[C] Afficher code de migration actif`
4. Le code s'affiche s'il est encore valide (< 24h)

---

### Q6 : Ma licence est suspendue

**R** : Vous verrez le message :
```
[INFO] Votre licence est actuellement: SUSPENDED
[INFO] La gestion des appareils n'est disponible que pour les licences ACTIVES
[CONTACT] contact@ar-project.com pour toute question
```

**Action** : Contactez AR-Project pour régulariser votre situation.

---

### Q7 : Puis-je transférer ma licence sans code migration ?

**R** : Non, le code migration est **obligatoire** pour garantir :
- La sécurité (un seul transfert à la fois)
- La traçabilité (qui transfère quoi)
- L'expiration (pas de code permanent)

---

### Q8 : Que faire en cas d'erreur ?

**R** : Si vous voyez une erreur :
1. Noter le message d'erreur complet
2. Vérifier que votre licence est ACTIVE
3. Vérifier que vous avez des slots disponibles
4. Contacter AR-Project : **contact@ar-project.com**

---

## 🛡️ Sécurité

### Bonnes pratiques

✅ **À FAIRE** :
- Noter votre code migration dans un endroit sûr
- Révoquer immédiatement un appareil perdu/volé
- Vérifier régulièrement vos appareils actifs
- Contacter AR-Project en cas de doute

❌ **À NE PAS FAIRE** :
- Partager votre code migration avec quelqu'un
- Laisser un code migration actif inutilement
- Activer Universal sur un PC public/partagé

### Protection anti-fraude

- 1 seul code actif par licence
- Codes valides 24h uniquement
- Usage unique (auto-destruction)
- Révocation automatique ancien PC
- Logs d'activité conservés

---

## 📞 Support

**Besoin d'aide ?**

- **Email** : contact@ar-project.com
- **Documentation** : `GUIDE_LICENCE_UTILISATEUR.md`
- **Tests** : `python verify_p7_8_devices_flow.py`

**Informations à fournir** :
- Votre clé de licence (UNIV-XXXX-XXXX-XXXX-XXXX)
- Nom du client
- Description du problème
- Captures d'écran si possible

---

## ✅ Checklist avant migration

Avant de migrer vers un nouveau PC, vérifiez :

- [ ] J'ai bien noté mon code MIG-XXXX-XXXX
- [ ] Le code est valide (< 24h)
- [ ] Le nouveau PC est prêt (Python installé)
- [ ] J'ai sauvegardé mes données importantes
- [ ] Je sais que l'ancien PC sera révoqué automatiquement

---

**Version** : P7.8  
**Date** : 20 novembre 2025  
**Support** : contact@ar-project.com
