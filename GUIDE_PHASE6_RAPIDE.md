# GUIDE RAPIDE PHASE 6 - MODE FPS + VUE LIBRE

**Date**: 2025-11-15  
**Pour**: Utilisateurs MODE PRESTIGE  
**Objectif**: Piloter drone virtuel avec modes caméra avancés

---

## 🚀 DÉMARRAGE RAPIDE

### 1. Lancer MODE PRESTIGE
```
MODE: Prestige (option 2)
→ Choix mode interactif (option 2)
→ Choix mode caméra: FPS (1) ou Vue Libre (2)
```

### 2. Commandes essentielles

#### Déplacements drone
```
z - Avancer (20m)
s - Reculer (20m)
q - Gauche (15m)
d - Droite (15m)
a - Monter (5m)
e - Descendre (5m)
```

#### Modes caméra
```
c - Basculer FPS ↔ Vue Libre
```

#### Vitesse
```
shift+z - Avancer RAPIDE (40m)
ctrl+z  - Avancer LENT (10m)
z       - Avancer NORMAL (20m)
```

#### Quitter
```
x - Sortir mode interactif
```

---

## 🎥 MODE FPS DRONE

**Caméra suit le drone** (vue subjective pilote)

### Commandes utiles
```
z/s     - Avancer/reculer
r/f     - Rotation drone (±15°)
j/l     - Rotation caméra (±15°)
i/k     - Pitch caméra (±10°)
a/e     - Altitude (±5m)
```

### Exemple vol
```
z       → Avancer
r       → Tourner droite
shift+z → Sprint
a       → Monter
i       → Regarder bas
x       → Quitter
```

---

## 🎬 MODE VUE LIBRE

**Caméra détachée** (vue observateur)

### Activation
```
c - Switch depuis FPS
```

### Commandes caméra libre
```
↑       - Avancer caméra (10m)
↓       - Reculer caméra (10m)
←       - Gauche caméra (10m)
→       - Droite caméra (10m)
PageUp  - Monter caméra (5m)
PageDn  - Descendre caméra (5m)
```

### Drone continue d'exister
```
z/s/q/d - Déplacer drone (caméra reste fixe)
r/f     - Rotation drone
a/e     - Altitude drone
```

### Exemple exploration
```
c       → Activer Vue Libre
↑       → Avancer caméra
PageUp  → Monter caméra (vue d'ensemble)
←       → Orbiter gauche
z       → Avancer drone (caméra observe)
c       → Retour FPS
```

---

## 🗺️ MINIMAP GPS

### Fichier généré
```
interactive/minimap.png
```

### Contenu
- 🔴 Position drone + flèche orientation
- 🔵 Position caméra libre (mode Vue Libre)
- 🟠 Trail trajectoire drone
- 📊 Infos: GPS, altitude, vitesse, mode

### Mise à jour
**Automatique** après chaque commande

---

## 📸 FRAMES 3D

### Fichiers générés
```
interactive/frame_interactive_000.png
interactive/frame_interactive_001.png
interactive/frame_interactive_002.png
...
```

### Contenu
- Terrain 3D réel
- Marker drone (sphère rouge)
- Marker caméra (sphère bleue, si Vue Libre)
- Trail trajectoire (ligne orange)

### Vue caméra
- **Mode FPS**: Vue depuis 100m derrière drone
- **Mode Vue Libre**: Vue depuis position caméra libre

---

## ⚙️ PARAMÈTRES VITESSE

| Modificateur | Multiplicateur | Exemple z |
|--------------|---------------|-----------|
| `shift+` | x2.0 | 40m |
| Normal | x1.0 | 20m |
| `ctrl+` | x0.5 | 10m |

**Usage**: Préfixer commande
```
shift+z  # Avancer rapide
ctrl+q   # Latéral lent gauche
shift+a  # Monter rapide
```

---

## 🎯 SCÉNARIOS TYPES

### Scénario 1: Vol simple FPS
```
1. Mode FPS (défaut)
2. z z z      → Avancer 60m
3. r          → Tourner droite
4. shift+z    → Sprint
5. a a        → Monter 10m
6. x          → Quitter
```

### Scénario 2: Exploration libre
```
1. c          → Vue Libre
2. ↑ ↑        → Caméra avance
3. PageUp     → Vue aérienne
4. z z        → Drone avance (observé)
5. ← ← ←      → Orbiter autour drone
6. c          → Retour FPS
7. x          → Quitter
```

### Scénario 3: Validation angle
```
1. z s q d    → Positionner drone
2. c          → Vue Libre
3. ↑ ↓ ← →    → Chercher angle optimal
4. PageUp     → Ajuster hauteur
5. [Consulter frame PNG]
6. c          → Retour FPS
```

---

## 🔧 LIMITES SÉCURITÉ

### Altitude
```
MIN: 5m   (sol sécurisé)
MAX: 300m (réglementation)
```

### Orientation
```
Pitch: -90° à +90° (vertical)
Yaw:   0° à 360° (horizontal)
Roll:  0° (fixe)
```

---

## 📋 COMMANDES COMPLÈTES

### Drone (20 commandes)

#### Déplacements (6)
```
z - Avancer
s - Reculer
q - Gauche
d - Droite
a - Monter
e - Descendre
```

#### Orientation (6)
```
r - Yaw drone +
f - Yaw drone -
j - Yaw caméra -
l - Yaw caméra +
i - Pitch -
k - Pitch +
```

#### Vitesse (2)
```
shift+ - Rapide (x2)
ctrl+  - Lent (x0.5)
```

### Caméra libre (6)
```
↑      - Avancer
↓      - Reculer
←      - Gauche
→      - Droite
PageUp - Monter
PageDn - Descendre
```

### Système (2)
```
c - Switch mode
x - Quitter
```

---

## ❓ DÉPANNAGE RAPIDE

### Caméra libre ne réagit pas
```
Problème: Flèches ignorées
Solution: Appuyer sur 'c' (mode Vue Libre)
```

### Minimap absente
```
Problème: minimap.png manquant
Solution: Vérifier PIL installé
```

### Commande shift+ non reconnue
```
Problème: shift+z → erreur
Solution: Taper exactement "shift+z" (sans espace)
```

### Trail invisible
```
Problème: Pas de ligne orange
Solution: Effectuer au moins 1 déplacement drone
```

---

## 💡 ASTUCES

### 1. Exploration rapide
```
shift+z shift+z shift+z  # Sprint 3x
```

### 2. Précision fine
```
ctrl+q ctrl+d  # Micro-ajustements latéraux
```

### 3. Orbite caméra
```
c              # Vue Libre
← ← ← ← ←      # Tour complet
PageUp         # Vue d'ensemble
```

### 4. Retour origine
```
[Mémoriser coords GPS initiales]
s s s s        # Reculer approximatif
[Ou quit + relancer]
```

---

## 📊 RÉSUMÉ MODES

| Caractéristique | FPS Drone | Vue Libre |
|-----------------|-----------|-----------|
| Caméra | Suit drone | Indépendante |
| Contrôle | Drone uniquement | Drone + Caméra |
| Commandes | z/s/q/d/a/e/r/f/j/l/i/k | + flèches + PageUp/Down |
| Vue | Subjective | Observateur |
| Smoothing | Non | Oui (facteur 0.3) |
| Usage | Pilotage | Exploration |

---

## 🎓 FORMATION PROGRESSIVE

### Niveau 1: Basique (PHASE 5)
```
z/s/q/d - Déplacements 4 directions
a/e     - Altitude
x       - Quitter
```

### Niveau 2: Orientation (PHASE 5)
```
r/f     - Rotation drone
j/l     - Rotation caméra
i/k     - Pitch caméra
```

### Niveau 3: Vitesse (PHASE 6)
```
shift+z - Rapide
ctrl+z  - Lent
```

### Niveau 4: Vue Libre (PHASE 6)
```
c       - Switch mode
↑↓←→    - Caméra libre
PageUp/Dn - Altitude caméra
```

### Niveau 5: Expert (PHASE 6)
```
Combinaison:
- shift+z (sprint drone)
- c (vue libre)
- ↑ PageUp (caméra haute)
- ← ← (orbite)
- z z (drone avance pendant orbite)
```

---

## ✅ CHECKLIST SESSION

Avant de quitter:
- ✅ Frames PNG générées?
- ✅ Minimap.png présente?
- ✅ Trajectoire trail visible?
- ✅ Position finale notée?
- ✅ Mode caméra confirmé?

---

## 📞 SUPPORT

### Import Python
```python
from drone_interactive_pilot import (
    run_prestige_drone_interactif,
    CameraMode,
    DroneState,
    CameraState
)
```

### Test module
```bash
python -m py_compile drone_interactive_pilot.py
```

---

## 🚀 PROCHAINES ÉTAPES

Après maîtrise PHASE 6:
1. Enregistrer trajectoires
2. Exporter vidéo interactive → MP4
3. Importer JSON waypoints → mode interactif
4. HUD temps réel sur frames

---

**PHASE 6 prête à l'emploi!** 🎉
