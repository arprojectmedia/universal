# GUIDE UTILISATEUR - CINEMA RIG
## Mode PRESTIGE+ : Vos Vidéos en Qualité Professionnelle

**Version**: 1.0.0  
**Date**: 2025-11-19  
**Public**: Utilisateurs Mode PRESTIGE  

---

## 🎬 QU'EST-CE QUE LE CINEMA RIG ?

Le **Cinema Rig** est un système de presets de qualité qui vous permet de choisir le niveau de rendu de vos vidéos selon vos besoins et votre matériel.

**En bref**:
- 🟢 **ECO**: Preview rapide (tests)
- 🔵 **STANDARD**: Production standard (le mode actuel)
- 🟡 **CINEMA**: Qualité professionnelle (publicité, YouTube premium)
- 🔴 **ULTRA**: Qualité maximale (festival, cinéma)

---

## 📋 LES 4 PRESETS EXPLIQUÉS

### 🟢 Preset ECO

**Pour qui ?**
- Tests rapides
- Validation composition avant rendu final
- Machines limitées (4 GB RAM)

**Caractéristiques**:
- Résolution: **Full HD** (1920×1080)
- FPS: **30** (fluide)
- Temps de rendu: **×1** (le plus rapide)
- Effets: Stabilisation gyro uniquement
- Taille fichier: ~25 MB/min

**Utilisation typique**:
> "Je veux vérifier rapidement si ma composition fonctionne avant de lancer un rendu long."

---

### 🔵 Preset STANDARD ⭐

**Pour qui ?**
- Production standard
- **C'est le mode PRESTIGE actuel**
- Compatible toutes machines (8 GB RAM)

**Caractéristiques**:
- Résolution: **4K UHD** (3840×2160)
- FPS: **24** (cinéma)
- Temps de rendu: **×2** (référence)
- Effets: Stabilisation gyro + correction couleur basique
- Taille fichier: ~55 MB/min

**Utilisation typique**:
> "Je veux produire une vidéo 4K de qualité standard pour mes réseaux sociaux ou mon portfolio."

⚠️ **IMPORTANT**: Ce preset produit **exactement** le même rendu que le Mode PRESTIGE avant la Phase P6. C'est votre baseline garantie sans régression.

---

### 🟡 Preset CINEMA

**Pour qui ?**
- Vidéastes professionnels
- Publicité, YouTube premium
- Machines puissantes (16 GB RAM recommandés)

**Caractéristiques**:
- Résolution: **4K UHD** (3840×2160)
- FPS: **24** (cinéma)
- Temps de rendu: **×4** (plus lent que STANDARD)
- Effets: **TOUS** activés sauf motion blur/DOF
  - ✅ Stabilisation gyro ultra-lisse
  - ✅ Cinema Rig (micro-shakes organiques)
  - ✅ Golden Hour (tons chauds)
  - ✅ LUT cinématographique
  - ✅ HDR Weather
  - ✅ Film Grain (Kodak Vision3)
- Taille fichier: ~80 MB/min

**Utilisation typique**:
> "Je tourne une publicité ou une vidéo YouTube premium. Je veux un rendu cinéma avec des effets professionnels."

**Attention**: Le rendu prend environ 4 fois plus de temps que STANDARD. Prévoyez du café ☕

---

### 🔴 Preset ULTRA

**Pour qui ?**
- Festivals de cinéma
- Archivage professionnel
- Calibrage ultra-fin
- **GPU obligatoire** + 32 GB RAM

**Caractéristiques**:
- Résolution: **8K UHD** (7680×4320) 🤯
- FPS: **24** (cinéma)
- Temps de rendu: **×10** (très long !)
- Effets: **ABSOLUMENT TOUS**
  - ✅ Tous les effets CINEMA
  - ✅ Motion Blur cinéma
  - ✅ Depth of Field (bokeh)
  - ✅ Export 8K activé
- Taille fichier: ~250 MB/min

**Utilisation typique**:
> "Je prépare un film pour un festival ou j'ai besoin de la meilleure qualité possible pour du post-traitement professionnel."

**⚠️ AVERTISSEMENT**:
- GPU **obligatoire** (NVIDIA/AMD)
- 32 GB RAM **minimum**
- Temps de rendu **×10** (une vidéo de 2 minutes peut prendre 20 minutes)
- Espace disque important (fichiers très lourds)

---

## 🎯 QUEL PRESET CHOISIR ?

### Cas d'usage par type de projet

| Type de Projet | Preset Recommandé | Pourquoi ? |
|----------------|-------------------|-----------|
| Test composition | 🟢 **ECO** | Rapide, valide l'idée |
| Story Instagram/TikTok | 🔵 **STANDARD** | Qualité/vitesse optimale |
| Reel Facebook/YouTube | 🔵 **STANDARD** | 4K suffit largement |
| Vidéo corporate | 🔵 **STANDARD** ou 🟡 **CINEMA** | Selon budget temps |
| Publicité TV | 🟡 **CINEMA** | Effets pro requis |
| YouTube Premium | 🟡 **CINEMA** | Se démarquer visuellement |
| Film court-métrage | 🟡 **CINEMA** ou 🔴 **ULTRA** | Selon ambition |
| Festival de cinéma | 🔴 **ULTRA** | Qualité maximale |
| Archivage professionnel | 🔴 **ULTRA** | Future-proof 8K |

### Cas d'usage par machine

| Configuration Machine | Presets Utilisables |
|-----------------------|--------------------|
| 4 GB RAM, pas de GPU | 🟢 **ECO** uniquement |
| 8 GB RAM, pas de GPU | 🟢 **ECO**, 🔵 **STANDARD** |
| 16 GB RAM, GPU optionnel | 🟢 **ECO**, 🔵 **STANDARD**, 🟡 **CINEMA** |
| 32 GB RAM, GPU puissant | 🟢 **ECO**, 🔵 **STANDARD**, 🟡 **CINEMA**, 🔴 **ULTRA** |

---

## 📝 COMMENT UTILISER LES PRESETS

### Méthode 1: Menu Interactif (Recommandé)

Lorsque vous activez le Mode PRESTIGE, un menu s'affiche automatiquement:

```
========================================
CINEMA RIG - SÉLECTION PRESET
========================================

1. ECO       - Preview rapide (FHD, 30 FPS)
2. STANDARD  - Production standard (4K, 24 FPS) [ACTUEL]
3. CINEMA    - Tournage pro (4K, effets complets)
4. ULTRA     - Qualité maximale (8K, tous effets)

Choisir un preset (1-4) [défaut: 2=STANDARD]: _
```

**Étapes**:
1. Tapez le numéro du preset (1, 2, 3 ou 4)
2. Le système affiche les détails (résolution, RAM, temps estimé)
3. Confirmez avec `o` (oui) ou `n` (non)
4. Le preset est activé ✅

**Exemple**:
```
> 3  [ENTRER]

===== PRESET CINEMA =====
Résolution: 3840 × 2160 (4K)
FPS: 24
RAM requise: 16 GB
Temps estimé: ×4
Effets: Gyro, Cinema Rig, Golden Hour, LUT, HDR, Grain

Activer le preset CINEMA ? (o/n): o

✓ Preset CINEMA activé avec succès
```

### Méthode 2: Par Défaut

Si vous ne faites rien, le système utilise automatiquement **STANDARD** (comportement actuel).

**Aucune action requise** = Pas de changement par rapport à avant.

---

## ⏱️ TEMPS DE RENDU ESTIMÉS

Basé sur une vidéo de **2 minutes** (120 frames à 24 FPS):

| Preset | Machine Moyenne | Machine Puissante |
|--------|-----------------|-------------------|
| 🟢 **ECO** | ~1 min | ~30 sec |
| 🔵 **STANDARD** | ~2 min | ~1 min |
| 🟡 **CINEMA** | ~8 min | ~4 min |
| 🔴 **ULTRA** | ~20-30 min | ~10-15 min |

**Facteurs d'influence**:
- CPU (nombre de cœurs)
- RAM disponible
- GPU (pour ULTRA)
- Disque SSD vs HDD
- Complexité de la scène (mouvement, effets météo)

---

## 💾 TAILLE DES FICHIERS

Pour une vidéo de **2 minutes**:

| Preset | Taille Approx. | Détail |
|--------|---------------|--------|
| 🟢 **ECO** | ~50 MB | 1920×1080, 25 Mbps |
| 🔵 **STANDARD** | ~110 MB | 3840×2160, 55 Mbps |
| 🟡 **CINEMA** | ~160 MB | 3840×2160, 80 Mbps |
| 🔴 **ULTRA** | ~500 MB | 7680×4320, 250 Mbps |

**Conseil**: Prévoyez de l'espace disque, surtout pour ULTRA !

---

## 🎨 EFFETS VISUELS PAR PRESET

### Tableau Récapitulatif

| Effet | ECO | STANDARD | CINEMA | ULTRA |
|-------|-----|----------|--------|-------|
| **Stabilisation Gyro** | ✅ Basique | ✅ Standard | ✅ Ultra-lisse | ✅ Perfect |
| **Correction Couleur** | ❌ | ✅ Basique | ✅ Avancée | ✅ Maximale |
| **Cinema Rig** (shakes organiques) | ❌ | ❌ | ✅ | ✅ |
| **Golden Hour** (tons chauds) | ❌ | ❌ | ✅ | ✅ |
| **LUT Cinéma** | ❌ | ❌ | ✅ | ✅ |
| **Motion Blur** | ❌ | ❌ | ❌ | ✅ |
| **Depth of Field** (bokeh) | ❌ | ❌ | ❌ | ✅ |
| **HDR Weather** | ❌ | ❌ | ✅ | ✅ |
| **Film Grain** (Kodak Vision3) | ❌ | ❌ | ✅ | ✅ |
| **Export 8K** | ❌ | ❌ | ❌ | ✅ |

### Explication des Effets

#### 🎯 Stabilisation Gyro
Compense les tremblements de caméra. Plus le preset est élevé, plus la stabilisation est agressive.

#### 🎬 Cinema Rig
Ajoute de subtils micro-mouvements organiques pour un rendu moins "numérique", plus "film".

#### 🌅 Golden Hour
Simule l'éclairage doré du lever/coucher de soleil. Tons chauds, ambiance cinéma.

#### 🎨 LUT Cinéma
Applique une table de correspondance des couleurs (Look-Up Table) pour un look cinématographique.

#### 💨 Motion Blur
Flou de mouvement réaliste (comme une vraie caméra). Très gourmand en calcul.

#### 📷 Depth of Field (DOF)
Flou d'arrière-plan (effet bokeh) pour mettre en valeur le sujet.

#### 🌦️ HDR Weather
Ajuste dynamiquement l'exposition selon la météo détectée (nuages, soleil).

#### 🎞️ Film Grain
Grain organique type pellicule Kodak. Donne un aspect "film argentique".

---

## 🔧 QUESTIONS FRÉQUENTES (FAQ)

### Q1: Puis-je changer de preset entre deux vidéos ?
**R**: Oui ! À chaque activation du Mode PRESTIGE, vous choisissez le preset.

### Q2: Le preset STANDARD est-il vraiment identique à avant ?
**R**: Oui, garanti à 100%. Il a été testé pixel-par-pixel (voir Phase P6.5).

### Q3: Puis-je utiliser CINEMA sans Golden Hour ?
**R**: Oui, mais c'est technique. Par défaut, utilisez les presets tels quels. Si besoin, contactez le support.

### Q4: ULTRA plante mon PC, que faire ?
**R**: ULTRA nécessite GPU + 32 GB RAM. Si vous n'avez pas ça, utilisez CINEMA ou STANDARD.

### Q5: Est-ce que ECO fait gagner beaucoup de temps ?
**R**: Oui ! ECO est environ 2× plus rapide que STANDARD (×1 vs ×2). Parfait pour valider une idée rapidement.

### Q6: Puis-je faire de l'export 8K avec CINEMA ?
**R**: Non, l'export 8K est réservé à ULTRA (besoin GPU). CINEMA exporte en 4K.

### Q7: Les presets fonctionnent-ils avec Mode Supérieur ?
**R**: Non, les presets Cinema Rig sont **exclusifs au Mode PRESTIGE** (drone, vidéos 4K/8K).

### Q8: Comment savoir quel preset a été utilisé pour une vidéo ?
**R**: Le nom du fichier reste le même. Mais dans les logs de rendu, vous verrez "Preset: CINEMA" par exemple.

---

## ⚠️ AVERTISSEMENTS IMPORTANTS

### Preset CINEMA (🟡)
- ⏱️ Rendu ~4× plus lent que STANDARD
- 💾 Fichiers plus lourds (~80 MB/min vs ~55 MB/min)
- 🖥️ Recommandé: 16 GB RAM minimum

### Preset ULTRA (🔴)
- 🚨 GPU **OBLIGATOIRE** (NVIDIA RTX ou AMD Radeon)
- 🚨 32 GB RAM **MINIMUM**
- ⏱️ Rendu ~10× plus lent (patience !)
- 💾 Fichiers **très lourds** (~250 MB/min)
- 🔥 Ventilation PC importante (calculs intensifs)

**Si vous n'êtes pas sûr, commencez par STANDARD ou CINEMA.**

---

## 📊 COMPARAISON VISUELLE (Exemples)

### Scénario 1: Drone Plage Coucher de Soleil

| Preset | Résultat Visuel |
|--------|-----------------|
| 🟢 **ECO** | Image nette, FHD, mouvement fluide mais basique |
| 🔵 **STANDARD** | 4K, stabilisation propre, couleurs naturelles |
| 🟡 **CINEMA** | 4K, tons chauds Golden Hour, grain film, micro-shakes organiques |
| 🔴 **ULTRA** | 8K, tout CINEMA + bokeh background + motion blur vagues |

### Scénario 2: Drone Ville de Nuit

| Preset | Résultat Visuel |
|--------|-----------------|
| 🟢 **ECO** | FHD, lumières nettes, pas d'effets |
| 🔵 **STANDARD** | 4K, stabilisation, couleurs fidèles |
| 🟡 **CINEMA** | 4K, LUT cinéma (teintes bleutées), grain subtil, lumières valorisées |
| 🔴 **ULTRA** | 8K, tout CINEMA + bokeh lampadaires + motion blur voitures |

---

## 🎓 CONSEILS D'EXPERT

### Pour Débutants
1. Commencez par **STANDARD** (ce que vous connaissez déjà)
2. Faites des tests avec **ECO** pour valider vos compositions rapidement
3. Passez à **CINEMA** quand vous êtes à l'aise

### Pour Intermédiaires
1. Utilisez **ECO** pour tests, **CINEMA** pour rendus finaux
2. Comparez STANDARD vs CINEMA sur une même scène pour voir la différence
3. N'utilisez ULTRA que si vraiment nécessaire (festivals, archivage)

### Pour Experts
1. Créez des presets personnalisés (contactez support technique)
2. Combinez presets avec post-traitement DaVinci Resolve / Premiere Pro
3. Exportez en ULTRA pour archivage, puis transcoder en versions allégées

---

## 📞 SUPPORT

**Besoin d'aide ?**
- 📧 Email: support@dronextreme.ai
- 💬 Discord: https://discord.gg/dronextreme
- 📚 Documentation: Voir `PHASE_P6_FINAL_TECH_DOC.md`

**Signaler un bug**:
- GitHub Issues: https://github.com/dronextreme/universal/issues
- Incluez: preset utilisé, logs, configuration machine

---

## 🎉 RÉSUMÉ RAPIDE

| Si vous voulez... | Utilisez... |
|-------------------|-------------|
| Tester rapidement | 🟢 **ECO** |
| Continuer comme avant | 🔵 **STANDARD** |
| Faire une vidéo pro YouTube | 🟡 **CINEMA** |
| Participer à un festival | 🔴 **ULTRA** |

**Par défaut, ne faites rien = STANDARD (mode actuel).**

---

**Bon rendu ! 🎬**

**Auteur**: DroneXtreme AI Engine  
**Version**: 1.0.0  
**Date**: 2025-11-19
