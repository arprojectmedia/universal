# PHASE 7 - MINI-INTERFACE PRÉVISUALISATION EN DIRECT

**Date**: 2025-11-15  
**Statut**: ✅ **OPÉRATIONNEL**  
**Module**: `drone_live_preview.py`  
**Intégration**: `drone_interactive_pilot.py` (PHASE 5/6/7)

---

## 🎯 RÉSUMÉ

**PHASE 7** ajoute une **fenêtre de prévisualisation en direct** pendant le pilotage interactif:

- ✅ Fenêtre matplotlib mise à jour en **temps réel**
- ✅ Pas besoin d'ouvrir les PNG manuellement
- ✅ Activation via flag **ENABLE_DRONE_LIVE_PREVIEW**
- ✅ Gestion erreurs backend (headless, etc.)
- ✅ Ne casse **jamais** le pilotage

---

## ⚙️ ACTIVATION

### Flag global
```python
# drone_interactive_pilot.py
ENABLE_DRONE_LIVE_PREVIEW = True  # Activer preview live
```

**Options**:
- `True` → Fenêtre matplotlib active + PNG export
- `False` → PNG seulement (comportement PHASE 5/6)

---

## 🏗️ ARCHITECTURE

### Module drone_live_preview.py

**Fonctions principales**:
```python
def init_live_preview_window(title, width, height) -> bool:
    """Initialise fenêtre matplotlib (mode interactif)."""
    plt.ion()  # Mode interactif
    figure = plt.figure(figsize=(width, height))
    # ...

def update_live_preview(image_source, frame_number) -> bool:
    """Met à jour fenêtre avec nouvelle frame."""
    image_plot.set_data(image_array)
    plt.draw()
    plt.pause(0.001)  # Micro-pause pour refresh
    # ...

def close_live_preview() -> None:
    """Ferme proprement la fenêtre."""
    plt.close(figure)
    plt.ioff()
    # ...

def safe_update_live_preview(image_source, frame_number):
    """Wrapper sécurisé - absorbe toutes erreurs."""
    try:
        update_live_preview(image_source, frame_number)
    except:
        pass  # Ne jamais interrompre pilotage
```

**État global**:
```python
class LivePreviewState:
    active: bool              # Preview actuellement active
    figure: Figure            # Figure matplotlib
    axis: Axes                # Axes matplotlib
    image_plot: AxesImage     # Image plot (imshow)
    backend_available: bool   # Backend matplotlib OK
    failed_once: bool         # Si échec, désactiver session
```

---

## 🔌 INTÉGRATION

### Dans run_prestige_drone_interactif()

#### 1. Initialisation (début)
```python
# PHASE 7: Init live preview
live_preview_active = False
if ENABLE_DRONE_LIVE_PREVIEW and LIVE_PREVIEW_AVAILABLE:
    try:
        mode_name = "FPS Drone" if camera_mode == CameraMode.FPS else "Vue Libre"
        title = f"DroneLike Live Preview - {mode_name}"
        live_preview_active = init_live_preview_window(title)
    except Exception as e:
        print(f"[UI][WARN] Erreur init preview: {e}")
        live_preview_active = False
```

#### 2. Mise à jour (après chaque frame)
```python
# Génération frame
generate_interactive_frame(...)

# PHASE 7: Update preview
if live_preview_active:
    try:
        safe_update_live_preview(frame_path, frame_counter)
    except:
        pass  # Absorber erreurs
```

#### 3. Fermeture (fin session)
```python
# PHASE 7: Fermeture propre
if live_preview_active:
    try:
        close_live_preview()
    except Exception as e:
        print(f"[UI][WARN] Erreur fermeture: {e}")
```

---

## 📊 COMPORTEMENT

### Workflow normal (ENABLE = True)
```
1. Init mode interactif
2. Init fenêtre matplotlib → "DroneLike Live Preview"
3. Frame initiale générée → fenêtre affiche
4. Boucle commandes:
   a) User: z (avancer)
   b) Drone bouge
   c) Frame PNG générée
   d) Fenêtre mise à jour automatiquement ← TEMPS RÉEL
5. User: x (quitter)
6. Fenêtre ferme proprement
```

### Workflow désactivé (ENABLE = False)
```
1. Init mode interactif
2. Pas de fenêtre
3. Frames PNG exportées normalement
4. Comportement PHASE 5/6 original
```

### Workflow backend indisponible
```
1. Init mode interactif
2. Tentative init fenêtre
3. [UI][WARN] Backend graphique indisponible
4. Continue sans preview (PNG seulement)
5. Pilotage fonctionne normalement
```

---

## 🔧 GESTION ERREURS

### Protection 1: Backend indisponible
```python
try:
    import matplotlib.pyplot as plt
    MATPLOTLIB_AVAILABLE = True
except:
    print("[UI][WARN] Matplotlib non disponible")
    MATPLOTLIB_AVAILABLE = False
```

### Protection 2: Init fenêtre échoue
```python
try:
    live_preview_active = init_live_preview_window(title)
except Exception as e:
    print(f"[UI][WARN] Erreur init: {e}")
    live_preview_active = False
    # Continue sans preview
```

### Protection 3: Update échoue
```python
def safe_update_live_preview(image_source, frame_number):
    try:
        update_live_preview(image_source, frame_number)
    except:
        pass  # Ne JAMAIS interrompre pilotage
```

### Protection 4: Désactivation après premier échec
```python
if _preview_state.failed_once:
    return False  # Désactivé pour cette session
```

**Principe**: Aucune erreur preview ne doit interrompre le pilotage.

---

## 📝 LOGS

### Logs système [UI]
```
[UI] Live preview activé (matplotlib) - Fenêtre: DroneLike Live Preview
[UI] Frame live mise à jour: 0
[UI] Frame live mise à jour: 1
[UI] Frame live mise à jour: 2
...
[UI] Live preview fermé proprement
```

### Logs warnings
```
[UI][WARN] Live preview non disponible, backend graphique indisponible
[UI][WARN] Live preview désactivé suite à erreur précédente
[UI][WARN] Frame non trouvée: frame_interactive_005.png
[UI][WARN] Type image non supporté: <class 'str'>
```

### Logs erreurs
```
[UI][ERR] Erreur initialisation live preview: ...
[UI][ERR] Erreur mise à jour live preview: ...
```

---

## 🎨 FENÊTRE PREVIEW

### Apparence
- **Titre**: `DroneLike Live Preview - FPS Drone` (ou Vue Libre)
- **Taille**: 8x6 inches (défaut)
- **Contenu**: Frame 3D terrain + drone + trail
- **Update**: Temps réel après chaque commande
- **Backend**: TkAgg (Windows/Linux/Mac)

### Titre dynamique
```
Frame 0 - Position drone virtuel
Frame 1 - Position drone virtuel
Frame 2 - Position drone virtuel
...
```

### Image affichée
- Résolution: 1920x1080 (même que PNG export)
- Source: PNG généré par PyVista
- Axes: Masqués (axis('off'))
- Mode: Interactive (plt.ion)

---

## 🧪 TESTS

### Test module seul
```bash
cd C:\Users\alexa\PyCharmMiscProject
python drone_live_preview.py

# Output:
=== Test DroneLike Live Preview - PHASE 7 ===
Backend matplotlib: ✓ Disponible
Backend PIL: ✓ Disponible
Test 1: Initialisation fenêtre... ✓ OK
Test 2: Mise à jour avec image placeholder...
→ Vérifiez qu'une fenêtre s'est ouverte
[Appuyez sur Entrée]
Test 3: Fermeture fenêtre... ✓ OK
```

### Test intégration
```python
from drone_interactive_pilot import ENABLE_DRONE_LIVE_PREVIEW, LIVE_PREVIEW_AVAILABLE

print("Flag:", ENABLE_DRONE_LIVE_PREVIEW)        # True
print("Module:", LIVE_PREVIEW_AVAILABLE)         # True
```

### Test end-to-end
```
1. MODE PRESTIGE → Interactif (option 2)
2. Choix caméra → FPS ou Libre
3. [UI] Live preview activé (matplotlib)
4. Fenêtre apparaît avec frame initiale
5. Commande: z
6. [UI] Frame live mise à jour: 1
7. Fenêtre se refresh automatiquement
8. Commande: s
9. [UI] Frame live mise à jour: 2
10. Fenêtre update
11. Commande: x
12. [UI] Live preview fermé proprement
13. Fenêtre disparaît
```

---

## 🔄 COMPARAISON AVANT/APRÈS

### Avant PHASE 7
```
Commande z → Frame PNG générée
→ Ouvrir manuellement frame_interactive_001.png
→ Visualiser
→ Retour terminal

Commande s → Frame PNG générée
→ Ouvrir manuellement frame_interactive_002.png
→ Visualiser
→ Retour terminal
```

### Après PHASE 7
```
Commande z → Frame PNG générée + Fenêtre update automatique
→ Voir résultat instantanément dans fenêtre

Commande s → Frame PNG générée + Fenêtre update automatique
→ Voir résultat instantanément dans fenêtre

Workflow fluide, pas de manipulation manuelle
```

---

## ⚠️ LIMITATIONS

### Backend TkAgg requis
```python
matplotlib.use('TkAgg')
```
Si indisponible → Fallback automatique (PNG seulement)

### Environnement headless
```
# SSH sans X11, Docker sans GUI, etc.
[UI][WARN] Backend graphique indisponible
→ Continue sans preview
```

### Performance
```
plt.pause(0.001)  # Micro-pause 1ms
→ Négligeable, pas d'impact pilotage
```

---

## 🎓 UTILISATION

### Activation permanente (recommandé)
```python
# drone_interactive_pilot.py
ENABLE_DRONE_LIVE_PREVIEW = True
```

### Désactivation temporaire
```python
# drone_interactive_pilot.py
ENABLE_DRONE_LIVE_PREVIEW = False
```

### Vérification disponibilité
```python
from drone_interactive_pilot import LIVE_PREVIEW_AVAILABLE

if LIVE_PREVIEW_AVAILABLE:
    print("Preview disponible")
else:
    print("Preview indisponible (backend manquant)")
```

---

## 🚀 ÉVOLUTIONS FUTURES

### PHASE 7B (optionnel)
- HUD overlay (altitude/vitesse/heading)
- Graphiques temps réel (courbes altitude/vitesse)
- Mode plein écran (F11)
- Enregistrement vidéo live (screen capture)
- Multi-vues (FPS + Vue Libre simultanées)

---

## 📚 FICHIERS

### Nouveaux fichiers PHASE 7
```
drone_live_preview.py              # Module preview (400 lignes)
GUIDE_PHASE7_RAPIDE.md             # Ce fichier
```

### Fichiers modifiés
```
drone_interactive_pilot.py         # +flag +intégration (1020 lignes)
```

---

## ✅ VALIDATION

### Compilation
```bash
✓ python -m py_compile drone_live_preview.py
✓ python -m py_compile drone_interactive_pilot.py
```

### Import
```python
✓ from drone_live_preview import init_live_preview_window
✓ from drone_live_preview import update_live_preview
✓ from drone_live_preview import close_live_preview
✓ from drone_interactive_pilot import ENABLE_DRONE_LIVE_PREVIEW
```

### Tests fonctionnels
```
✓ Init fenêtre → OK
✓ Update frame → OK
✓ Close fenêtre → OK
✓ Gestion erreurs → OK (pas d'interruption pilotage)
✓ Backend indisponible → Fallback gracieux
```

---

## 🔧 TROUBLESHOOTING

### Fenêtre ne s'ouvre pas
```
Cause: Backend matplotlib indisponible
Vérifier: pip install matplotlib
```

### Fenêtre freeze
```
Cause: Backend bloquant
Solution: Utiliser plt.ion() + plt.pause(0.001)
```

### Erreur TkAgg
```
# Linux
sudo apt-get install python3-tk

# macOS
brew install python-tk

# Windows
Inclus par défaut avec Python
```

### Preview désactivée automatiquement
```
Cause: failed_once = True (erreur précédente)
Solution: Redémarrer session (fermer/rouvrir MODE PRESTIGE)
```

---

## 💡 ASTUCES

### Désactiver temporairement
Commentez le flag:
```python
# ENABLE_DRONE_LIVE_PREVIEW = True
ENABLE_DRONE_LIVE_PREVIEW = False
```

### Changer taille fenêtre
```python
# drone_live_preview.py
def init_live_preview_window(title="...", width=10, height=8):
    #                                        ^^^     ^^^
    # Augmentez pour fenêtre plus grande
```

### Changer backend
```python
# drone_live_preview.py
matplotlib.use('Qt5Agg')  # Autre backend
# Alternatives: 'TkAgg', 'Qt5Agg', 'GTK3Agg'
```

---

## ✅ CONCLUSION

**PHASE 7** transforme le pilotage interactif en **expérience visuelle temps réel**:

### Avant
- Génération PNG
- Ouverture manuelle fichiers
- Workflow interrompu

### Après
- Génération PNG + Preview live
- Mise à jour automatique fenêtre
- Workflow fluide continu

**Résultat**:  
✅ Prévisualisation instantanée  
✅ Pas de manipulation fichiers  
✅ Expérience utilisateur optimale  
✅ Fallback gracieux si backend indisponible

---

**Statut**: 🚀 **PRODUCTION READY**

**Flag activation**: `ENABLE_DRONE_LIVE_PREVIEW = True`  
**Backend requis**: matplotlib (TkAgg)  
**Compatibilité**: Windows / Linux / macOS
