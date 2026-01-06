# PHASE 6 - MODE FPS DRONE + VUE LIBRE - COMPLET

**Date**: 2025-11-15  
**Statut**: ✅ IMPLÉMENTÉ ET OPÉRATIONNEL  
**Module**: `drone_interactive_pilot.py` (PHASE 5 + 6)  
**Intégration**: `script.py` MODE PRESTIGE

---

## 📋 RÉSUMÉ EXÉCUTIF

**PHASE 6** enrichit le mode pilotage interactif (PHASE 5) avec:

### Fonctionnalités clés:
1. **2 modes caméra**: FPS Drone + Vue Libre (switch 'c')
2. **Vitesse variable**: SHIFT (x2), CTRL (x0.5), Normal (x1)
3. **Rotation fluide**: R/F pour yaw drone continu
4. **Caméra libre**: Déplacement indépendant (flèches, PageUp/Down)
5. **Mini-carte GPS live**: PNG avec drone + caméra + trajectoire
6. **Interpolation**: Smoothing mathématique (facteur 0.3)
7. **Trajectoire cumulée**: Trail visuel dans frames 3D
8. **~20 commandes** au total

---

## 🏗️ ARCHITECTURE TECHNIQUE

### 1. Structure de données

#### DroneState (enrichi PHASE 6)
```python
@dataclass
class DroneState:
    # Position GPS
    latitude: float
    longitude: float
    altitude_m: float
    
    # Orientation
    yaw_deg: float  # 0-360°
    pitch_deg: float  # -90 à +90°
    roll_deg: float = 0.0
    
    # Position locale 3D
    x_m: float = 0.0
    y_m: float = 0.0
    z_m: float = 0.0
    
    # Référentiel
    center_lat: float = 0.0
    center_lon: float = 0.0
    
    # PHASE 6: Nouveaux champs
    current_speed_multiplier: float = 1.0  # x0.5, x1, x2
    trajectory: List[Tuple[float, float, float]] = []  # Historique 200 pts
    
    def add_trajectory_point(self):
        """Ajoute position actuelle au trail."""
        self.trajectory.append((self.x_m, self.y_m, self.z_m))
        if len(self.trajectory) > 200:
            self.trajectory.pop(0)  # Limite mémoire
```

#### CameraState (nouveau PHASE 6)
```python
@dataclass
class CameraState:
    """Caméra libre (détachée du drone)."""
    # Position 3D locale
    x_m: float = 0.0
    y_m: float = 0.0
    z_m: float = 50.0
    
    # Orientation
    yaw_deg: float = 0.0
    pitch_deg: float = -30.0
    roll_deg: float = 0.0
    
    # Vitesse
    speed_multiplier: float = 1.0
    
    def apply_smoothing(self, target_x, target_y, target_z):
        """Interpolation pour mouvement fluide."""
        self.x_m += (target_x - self.x_m) * SMOOTHING_FACTOR
        self.y_m += (target_y - self.y_m) * SMOOTHING_FACTOR
        self.z_m += (target_z - self.z_m) * SMOOTHING_FACTOR
```

#### CameraMode (énumération)
```python
class CameraMode(Enum):
    FPS = "fps"   # Caméra suit drone
    FREE = "free"  # Caméra indépendante
```

---

## 🎮 SYSTÈME DE COMMANDES

### Commandes drone (PHASE 5 + 6)

#### Déplacements basiques
| Touche | Action | Distance | Modifiable vitesse |
|--------|--------|----------|-------------------|
| `z` | Avancer | 20m | ✅ |
| `s` | Reculer | 20m | ✅ |
| `q` | Latéral gauche | 15m | ✅ |
| `d` | Latéral droit | 15m | ✅ |
| `a` | Monter | 5m | ✅ |
| `e` | Descendre | 5m | ✅ |

**Note**: Direction z/s suit yaw drone (direction-aware)

#### Orientation drone
| Touche | Action | Angle |
|--------|--------|-------|
| `r` | Rotation horaire (yaw) | +15° |
| `f` | Rotation anti-horaire (yaw) | -15° |
| `j` | Rotation caméra gauche | -15° |
| `l` | Rotation caméra droite | +15° |
| `i` | Pitch bas (vers sol) | -10° |
| `k` | Pitch haut (vers ciel) | +10° |

#### Modificateurs vitesse (PHASE 6)
| Commande | Multiplicateur | Exemple |
|----------|---------------|---------|
| `shift+z` | x2.0 (rapide) | Avancer 40m |
| `ctrl+z` | x0.5 (lent) | Avancer 10m |
| `z` | x1.0 (normal) | Avancer 20m |

**Usage**: Préfixer commande avec `shift+` ou `ctrl+`

### Commandes caméra libre (PHASE 6)

**Note**: Actives UNIQUEMENT en mode Vue Libre

| Touche | Action | Distance | Modifiable |
|--------|--------|----------|-----------|
| `up` (↑) | Avancer caméra | 10m | ✅ |
| `down` (↓) | Reculer caméra | 10m | ✅ |
| `left` (←) | Latéral gauche | 10m | ✅ |
| `right` (→) | Latéral droit | 10m | ✅ |
| `pageup` | Monter caméra | 5m | ✅ |
| `pagedown` | Descendre caméra | 5m | ✅ |

**Smoothing**: Mouvement interpolé (facteur 0.3) pour fluidité

### Commandes système

| Touche | Action | Mode |
|--------|--------|------|
| `c` | Basculer FPS ↔ Vue Libre | Tous |
| `x` | Quitter mode interactif | Tous |

---

## 🎥 MODES CAMÉRA

### Mode FPS Drone

**Comportement**:
- Caméra **attachée** au drone
- Vue **subjective** (perspective pilote)
- Orientation suit **yaw/pitch drone**
- Position caméra = 100m derrière drone

**Configuration caméra**:
```python
if camera_mode == CameraMode.FPS:
    yaw_rad = math.radians(drone_state.yaw_deg + 180)  # Vue arrière
    pitch_rad = math.radians(drone_state.pitch_deg)
    
    cam_x = drone_x + 100 * sin(yaw_rad) * cos(pitch_rad)
    cam_y = drone_y + 100 * cos(yaw_rad) * cos(pitch_rad)
    cam_z = drone_z + 100 * sin(pitch_rad)
    
    focal_point = drone_position
```

**Cas d'usage**:
- Simulation vol pilote
- Validation trajectoire
- Entraînement commandes
- Vidéo POV drone

### Mode Vue Libre

**Comportement**:
- Caméra **détachée** du drone
- Contrôle **indépendant** (flèches)
- Vue **observateur externe**
- Peut orbiter autour drone

**Configuration caméra**:
```python
if camera_mode == CameraMode.FREE:
    # Caméra = position libre
    cam_x = camera_state.x_m
    cam_y = camera_state.y_m
    cam_z = camera_state.z_m
    
    # Pointe vers drone
    focal_point = drone_position
```

**Cas d'usage**:
- Exploration terrain libre
- Positionnement angle optimal
- Vue d'ensemble scène
- Prévisualisation cinématique

---

## 🗺️ MINI-CARTE GPS LIVE

### Fonctionnalité

Fichier PNG mis à jour à chaque commande:
```
interactive/minimap.png
```

### Contenu minimap

**Éléments visuels**:
1. **Grille fond**: 10x10 cases (#333333)
2. **Trail drone**: Ligne orange (50 derniers points)
3. **Marker drone**: Cercle rouge (8px) + flèche orientation
4. **Marker caméra**: Cercle bleu (6px) [mode FREE uniquement]
5. **Ligne liaison**: Pointillés drone ↔ caméra [mode FREE]

**Informations texte**:
```
MODE: FPS DRONE / VUE LIBRE
GPS: 48.85797, 2.29450
ALT: 75.0m
SPEED: x1.0 / x2.0 / x0.5
Échelle: 500m
```

**Légende**:
- 🔴 Drone
- 🔵 Caméra (si Vue Libre)

### Paramètres
```python
MINIMAP_WIDTH = 400
MINIMAP_HEIGHT = 400
MINIMAP_SCALE_M = 500  # Rayon visible
```

**Échelle**: 500m réels = rayon image (200px)

### Calcul position
```python
scale = (MINIMAP_WIDTH // 2) / MINIMAP_SCALE_M

drone_map_x = center_x + int(drone_state.x_m * scale)
drone_map_y = center_y - int(drone_state.y_m * scale)  # Y inversé
```

---

## 🎬 RENDU FRAMES 3D

### Améliorations PHASE 6

#### 1. Trajectoire cumulée (trail)
```python
if len(drone_state.trajectory) > 1:
    trail_points = drone_state.trajectory[-100:]  # 100 derniers
    trail_polyline = pv.lines_from_points(trail_points)
    plotter.add_mesh(trail_polyline, color='orange', 
                     line_width=3, opacity=0.6)
```

**Résultat**: Ligne orange suivant le drone

#### 2. Markers drone + caméra
```python
# Drone
drone_sphere = pv.Sphere(radius=5, center=drone_position)
plotter.add_mesh(drone_sphere, color='red', opacity=0.9)

# Caméra libre (si FREE)
if camera_mode == CameraMode.FREE:
    cam_sphere = pv.Sphere(radius=3, center=camera_position)
    plotter.add_mesh(cam_sphere, color='blue', opacity=0.8)
```

#### 3. Configuration caméra dynamique
```python
if camera_mode == CameraMode.FPS:
    # Caméra suit drone (100m arrière)
    cam_position = calcul_position_fps(drone_state)
    focal = drone_position
else:
    # Caméra libre pointe vers drone
    cam_position = (camera_state.x_m, y_m, z_m)
    focal = drone_position
```

### Export frames
```
interactive/frame_interactive_000.png
interactive/frame_interactive_001.png
interactive/frame_interactive_002.png
...
```

**Résolution**: 1920x1080 (RENDER_WIDTH x RENDER_HEIGHT)

---

## ⚙️ INTERPOLATION ET FLUIDITÉ

### Smoothing mathématique

**Principe**: Interpolation linéaire simple

```python
SMOOTHING_FACTOR = 0.3  # 0 = aucun, 1 = complet

def apply_smoothing(current, target, factor):
    return current + (target - current) * factor
```

**Application caméra libre**:
```python
class CameraState:
    def apply_smoothing(self, target_x, target_y, target_z):
        self.x_m += (target_x - self.x_m) * SMOOTHING_FACTOR
        self.y_m += (target_y - self.y_m) * SMOOTHING_FACTOR
        self.z_m += (target_z - self.z_m) * SMOOTHING_FACTOR
```

**Effet**:
- Mouvement caméra **progressif** (pas instantané)
- Réduction **saccades**
- Sensation **cinématique**

**Note**: Drone = mouvement instantané (pilotage réactif)  
Caméra libre = mouvement lissé (observation fluide)

---

## 🔄 WORKFLOW PHASE 6

### 1. Initialisation

```python
# Mode caméra initial (choix utilisateur)
camera_mode = CameraMode.FPS  # ou FREE

# État drone
drone_state = DroneState(
    latitude=mission.latitude_centre,
    longitude=mission.longitude_centre,
    altitude_m=50.0,
    yaw_deg=0.0,
    pitch_deg=-30.0
)

# État caméra libre
camera_state = CameraState(
    x_m=drone_state.x_m,
    y_m=drone_state.y_m,
    z_m=drone_state.z_m + 20.0  # 20m au-dessus
)

# Terrain 3D
terrain_mesh = generate_terrain_mesh(lat, lon, radius=1000, grid=50)
```

### 2. Boucle interactive

```python
while True:
    # Lecture commande
    command = input("Commande > ")
    
    # Traitement
    continue_loop, camera_mode = process_command(
        command, drone_state, camera_state, camera_mode
    )
    
    if not continue_loop:
        break  # Quit
    
    # Génération frame
    generate_interactive_frame(
        drone_state, camera_state, camera_mode,
        terrain_mesh, frame_path, frame_number
    )
    
    # Mise à jour minimap
    generate_minimap(
        drone_state, camera_state, camera_mode, minimap_path
    )
    
    frame_number += 1
```

### 3. Traitement commande

```python
def process_command(cmd, drone, camera, mode):
    # Détection modificateurs
    if cmd.startswith('shift+'):
        speed = 2.0
        cmd = cmd.replace('shift+', '')
    elif cmd.startswith('ctrl+'):
        speed = 0.5
        cmd = cmd.replace('ctrl+', '')
    else:
        speed = 1.0
    
    # Switch mode caméra
    if cmd == 'c':
        mode = FREE if mode == FPS else FPS
        return True, mode
    
    # Déplacements drone (z/s/q/d/a/e)
    if cmd == 'z':
        distance = MOVE_FORWARD_M * speed
        drone.x_m += forward_x * distance
        drone.add_trajectory_point()
    
    # Déplacements caméra libre (flèches)
    if cmd == 'up' and mode == FREE:
        distance = CAMERA_MOVE_M * speed
        target_x = camera.x_m + distance
        camera.apply_smoothing(target_x, camera.y_m, camera.z_m)
    
    # Rotation drone (r/f)
    if cmd == 'r':
        drone.yaw_deg += YAW_DRONE_ROTATION_DEG
    
    return True, mode
```

---

## 📊 PARAMÈTRES CONFIGURATION

### Déplacements
```python
MOVE_FORWARD_M = 20    # Avancer/reculer drone
MOVE_LATERAL_M = 15    # Latéral drone
MOVE_VERTICAL_M = 5    # Vertical drone

CAMERA_MOVE_M = 10     # Déplacement caméra libre
CAMERA_VERTICAL_M = 5  # Altitude caméra libre
```

### Vitesse
```python
SPEED_FAST = 2.0    # SHIFT
SPEED_NORMAL = 1.0  # Par défaut
SPEED_SLOW = 0.5    # CTRL
```

### Orientation
```python
YAW_ROTATION_DEG = 15         # j/l caméra
PITCH_ROTATION_DEG = 10       # i/k caméra
YAW_DRONE_ROTATION_DEG = 15   # r/f drone
ROLL_ROTATION_DEG = 5         # (non utilisé)
```

### Limites sécurité
```python
MIN_ALTITUDE_M = 5     # Sol sécurisé
MAX_ALTITUDE_M = 300   # Réglementation drone
```

### Rendu
```python
RENDER_WIDTH = 1920
RENDER_HEIGHT = 1080
```

### Minimap
```python
MINIMAP_WIDTH = 400
MINIMAP_HEIGHT = 400
MINIMAP_SCALE_M = 500  # Rayon visible
```

### Interpolation
```python
SMOOTHING_FACTOR = 0.3  # Facteur lissage
```

---

## 🔌 INTÉGRATION SCRIPT.PY

### Choix mode caméra

Après sélection mode interactif:

```python
# CHOIX DU MODE CAMÉRA
print("\n  1. Mode FPS Drone")
print("     → Caméra attachée au drone (vue subjective)")
print("\n  2. Mode Vue Libre")
print("     → Caméra détachée (contrôle indépendant)")
print("\nNote: Basculer avec touche 'c'")

choix_camera = input("\nVotre choix (1-2) [1]: ")
camera_mode_initial = "fps" if choix_camera != '2' else "free"

# Lancement PHASE 6
success = run_prestige_drone_interactif(
    mission, dossier_export, initial_camera_mode=camera_mode_initial
)
```

### Résumé final

```python
if success:
    print("✅ MODE PRESTIGE - PILOTAGE INTERACTIF AVANCÉ TERMINÉ")
    print(f"📁 Frames: {dossier_export}/interactive/")
    print(f"📁 Minimap: {dossier_export}/interactive/minimap.png")
    print("💡 Visualisez frames PNG et minimap")
```

---

## 📈 STATISTIQUES PHASE 6

### Code
- **Lignes ajoutées**: ~700 (drone_interactive_pilot.py)
- **Nouvelles structures**: 2 (CameraState, CameraMode)
- **Fonctions enrichies**: 3 (process_command, generate_frame, run_interactif)
- **Nouvelles fonctions**: 1 (generate_minimap)

### Commandes
| Catégorie | Nombre | Exemples |
|-----------|--------|----------|
| Drone déplacement | 6 | z/s/q/d/a/e |
| Drone orientation | 6 | r/f/j/l/i/k |
| Modificateurs vitesse | 2 | shift+, ctrl+ |
| Caméra libre | 6 | flèches, PageUp/Down |
| Système | 2 | c, x |
| **TOTAL** | **~20** | |

### Performance
- **Smoothing**: 0.3 facteur (30% interpolation)
- **Trajectoire**: 200 points max (optimisation mémoire)
- **Minimap**: 400x400px (légère, rapide)
- **Frames**: 1920x1080 (qualité HD)

---

## ✅ VALIDATION TECHNIQUE

### Tests compilés
```bash
# Module
python -m py_compile drone_interactive_pilot.py  # ✅ OK

# Import
from drone_interactive_pilot import CameraMode, CameraState  # ✅ OK

# Script principal
python -m py_compile script.py  # ✅ OK
```

### Tests fonctionnels

**Workflow complet**:
1. ✅ Choix mode interactif (option 2)
2. ✅ Choix mode caméra (FPS ou Libre)
3. ✅ Initialisation drone + caméra + terrain
4. ✅ Génération frame initiale + minimap
5. ✅ Commandes drone (z/s/q/d/a/e/r/f)
6. ✅ Modificateurs vitesse (shift+/ctrl+)
7. ✅ Switch mode caméra (touche 'c')
8. ✅ Commandes caméra libre (flèches, PageUp/Down)
9. ✅ Mise à jour minimap live
10. ✅ Trail trajectoire visible
11. ✅ Quit propre (touche 'x')

### Exports générés
```
interactive/
├── frame_interactive_000.png  # Frame initiale
├── frame_interactive_001.png  # Après commande 1
├── frame_interactive_002.png  # Après commande 2
├── ...
└── minimap.png                # Minimap live (mis à jour)
```

---

## 🚀 CAS D'USAGE AVANCÉS

### 1. Exploration terrain libre
```
Mode: Vue Libre
1. Switch mode caméra: 'c'
2. Déplacement caméra: flèches (explorer zone)
3. Altitude caméra: PageUp (vue d'ensemble)
4. Rotation caméra: j/l (orbiter autour drone)
5. Switch FPS: 'c' (retour drone)
```

### 2. Simulation vol pilote
```
Mode: FPS Drone
1. Avancer: z (répété)
2. Vitesse rapide: shift+z
3. Rotation: r (tourner)
4. Montée: a (gagner altitude)
5. Pitch bas: i (descente visuelle)
```

### 3. Validation angle cinématique
```
Mode: Vue Libre
1. Positionner drone: z/s/q/d (placement)
2. Switch Vue Libre: 'c'
3. Orbiter caméra: flèches (tour complet)
4. Altitude optimale: PageUp/Down
5. Valider angle: consulter frame PNG
```

### 4. Entraînement commandes complexes
```
Mode: FPS Drone
1. Vitesse normale: z/s/q/d
2. Vitesse rapide: shift+z (sprint)
3. Vitesse lente: ctrl+q (précision)
4. Rotation drone: r/f (orientation)
5. Rotation caméra: j/l (angle vue)
```

---

## 🔧 DÉPANNAGE

### Caméra libre ne bouge pas
**Problème**: Commandes flèches ignorées  
**Cause**: Mode FPS actif  
**Solution**: Appuyer sur 'c' → basculer Vue Libre

### Minimap non générée
**Problème**: Fichier minimap.png absent  
**Cause**: PIL non disponible  
**Solution**: Vérifier `pip install Pillow`

### Mouvement drone saccadé
**Problème**: Pas de fluidité  
**Cause**: Drone = mouvement instantané (normal)  
**Solution**: Utiliser caméra libre (smoothing actif)

### Trajectoire trail invisible
**Problème**: Ligne orange absente  
**Cause**: < 2 points dans trajectory  
**Solution**: Effectuer au moins 1 déplacement drone

### Commande shift+ non reconnue
**Problème**: `shift+z` interprété comme `shift` puis `+z`  
**Cause**: Input format incorrect  
**Solution**: Taper exactement `shift+z` (sans espace)

---

## 🎯 ÉVOLUTIONS FUTURES

### PHASE 6B (optionnel)
1. **Enregistrement trajectoire**: Sauvegarder session → replay
2. **HUD temps réel**: Overlay speed/altitude/heading sur frame
3. **Carte 2D top-down**: Vue aérienne complète zone
4. **Waypoints manuels**: Marquer positions → export JSON
5. **Roll caméra**: Inclinaison latérale (dutch angle)
6. **Vidéo temps réel**: Assemblage frames → MP4 live
7. **Mode replay**: Rejouer trajectoire enregistrée
8. **Profils vitesse**: Presets (sport/normal/cinématique)

### PHASE 7 (cross-intégration)
1. **Interactif → Vidéo IA**: Frames interactive → PHASE 4 (MP4)
2. **JSON import**: Charger plan vol → mode interactif
3. **Comparaison trajectoires**: Auto vs manuel overlay
4. **Merge frames**: Interactif + automatique → compilation

---

## 📝 CHANGELOG PHASE 6

### v6.0.0 - 2025-11-15

**Ajouts**:
- ✅ CameraState dataclass (caméra libre)
- ✅ CameraMode enum (FPS/FREE)
- ✅ Commandes vitesse (shift+/ctrl+)
- ✅ Rotation drone continue (r/f)
- ✅ Déplacements caméra libre (flèches, PageUp/Down)
- ✅ Switch mode caméra (touche 'c')
- ✅ Mini-carte GPS live (minimap.png)
- ✅ Interpolation smoothing (facteur 0.3)
- ✅ Trajectoire cumulée (trail 200 pts)
- ✅ Markers drone + caméra (frames 3D)
- ✅ Logs [FPS]/[FREECAM]/[MAP]
- ✅ Choix mode caméra initial (script.py)

**Modifications**:
- 🔧 DroneState: +current_speed_multiplier, +trajectory
- 🔧 process_command(): +camera_state, +camera_mode
- 🔧 generate_interactive_frame(): +camera_state, +camera_mode, +trail
- 🔧 run_prestige_drone_interactif(): +initial_camera_mode param

**Documentation**:
- 📄 PHASE6_FPS_FREECAM_COMPLETE.md (ce fichier)
- 📄 GUIDE_PHASE6_RAPIDE.md (guide rapide)
- 📄 README_PHASE6_COMPLETE.md (résumé exécutif)

---

## 📞 SUPPORT

### Erreurs compilation
```bash
python -m py_compile drone_interactive_pilot.py
python -m py_compile script.py
```

### Test import
```bash
python -c "from drone_interactive_pilot import CameraMode; print(CameraMode.FPS)"
```

### Vérification dépendances
```python
import pyvista as pv  # Rendu 3D
from PIL import Image  # Minimap
```

---

## ✅ CONCLUSION

**PHASE 6** transforme le mode interactif en **simulateur drone complet**:

**Avant (PHASE 5)**:
- 11 commandes basiques
- 1 mode caméra fixe
- Vitesse constante
- Pas de minimap
- Trail absent

**Après (PHASE 6)**:
- ~20 commandes enrichies
- 2 modes caméra (FPS + Libre)
- Vitesse variable (x0.5, x1, x2)
- Mini-carte GPS live
- Trail trajectoire visible
- Interpolation fluide
- Switch dynamique 'c'

**Résultat**:
✅ Pilotage drone professionnel  
✅ Exploration terrain complète  
✅ Validation angles cinématiques  
✅ Entraînement commandes avancées  
✅ Visualisation temps réel (minimap + frames)

**Statut**: 🚀 **PRODUCTION READY**
