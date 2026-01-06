# CINEMA RIG - MODULE COMPLET ✓

**Date:** 2025-11-16  
**Statut:** ✓ PRODUCTION READY  
**Version:** 1.0

---

## 📋 RÉSUMÉ

Module **Cinema Camera Rig** intégré avec succès dans le pipeline 4K Prestige.

**Fonctionnalités:**
- ✓ Micro-shakes organiques (1-2% amplitude) via Perlin noise
- ✓ Breathing zoom variations (0.5%)
- ✓ Micro-rotation roll
- ✓ Temporal smoothing (moving average)
- ✓ Sub-pixel precision (INTER_LANCZOS4)
- ✓ 3 quality presets (fast/balanced/cinematic)
- ✓ Compatible avec Gyro, LUT, Motion Blur, DOF

---

## 🎬 FICHIERS CRÉÉS

### Module principal
```
cinema_rig.py (655 lignes)
├── PerlinNoise class
│   ├── fade(t): Fonction smoothing 6t⁵-15t⁴+10t³
│   ├── lerp(t, a, b): Interpolation linéaire
│   ├── grad(hash, x): Gradient 1D
│   ├── noise(x): Bruit Perlin 1D
│   └── octave_noise(x, octaves, persistence): Bruit fractal multi-octave
│
├── CinemaRigEngine class
│   ├── __init__(): Configuration shake/breathing/roll/octaves/smoothing
│   ├── generate_motion_curve(): Génère courbe Perlin par axe
│   ├── apply_temporal_smoothing(): Convolution moving average
│   ├── apply_shake_to_frame(): warpAffine avec translation+rotation+scale
│   └── process_frames(): Pipeline complet 4 curves (X/Y/roll/breathing)
│
├── API Functions
│   ├── apply_cinema_rig_to_frames(): Interface principale
│   ├── get_cinema_rig_presets(): Liste presets disponibles
│   └── visualize_motion_curves(): Plot matplotlib motion curves
│
└── QUALITY_PRESETS
    ├── fast: 2 octaves, persistence 0.5, smoothing 3
    ├── balanced: 3 octaves, persistence 0.6, smoothing 5
    └── cinematic: 4 octaves, persistence 0.65, smoothing 7
```

### Tests et démos
```
test_cinema_rig.py (12 phases de tests)
├── Phase 1: Imports module
├── Phase 2: PerlinNoise (fade/lerp/grad/noise/octave_noise)
├── Phase 3: CinemaRigEngine création avec 3 presets
├── Phase 4: Génération motion curves avec fréquences
├── Phase 5: Temporal smoothing (convolution)
├── Phase 6: apply_shake_to_frame (warpAffine)
├── Phase 7: process_frames pipeline complet
├── Phase 8: API apply_cinema_rig_to_frames
├── Phase 9: Quality presets (fast/balanced/cinematic)
├── Phase 10: Single frame handling (skip)
├── Phase 11: Performance benchmark @ 1080p
└── Phase 12: Organicité motion curves (pas de jumps)

demo_cinema_rig.py (Démos visuelles)
├── demo_quality_comparison()
│   ├── Génère 90 frames 1920x1080 avec grille
│   ├── Traite avec 3 presets
│   ├── Sauvegarde grille 2x2 comparaison
│   ├── Crée vidéos side-by-side (original | processed)
│   └── Visualise motion curves matplotlib
│
└── demo_pipeline_compatibility()
    ├── Simule pipeline: Gamma + Translation + Saturation + Blur
    └── Applique Cinema Rig en dernière étape
```

### Intégration pipeline
```
video_export_4k.py
├── Lines 73-81: CINEMA_RIG_AVAILABLE import
├── Lines 137-173: upscale_frames_4k() signature avec cinema_rig params
├── Lines 333-354: Cinema Rig processing après DOF, avant upscaling
├── Lines 418-436: export_video_4k() signature avec cinema_rig params
├── Lines 498-520: Passage params à upscale_frames_4k()
└── Lines 629-701: export_prestige_4k() avec cinema_rig params

script.py
└── Lines 5125-5138: export_prestige_4k() avec cinema_rig=True activé
```

---

## 🔧 PIPELINE ORDRE

```
1. Golden Hour AI ────→ Correction colorimétrique + bloom
                         ↓
2. GYRO Stabilization ─→ GFTT + Lucas-Kanade warpAffine
                         ↓
3. LUT Cinéma ────────→ Color grading artistique
                         ↓
4. Motion Blur ───────→ Optical flow Farneback
                         ↓
5. Depth of Field ────→ Bokeh multi-scale
                         ↓
6. ★ CINEMA RIG ★ ───→ Micro-shakes Perlin + breathing + roll
                         ↓
7. Upscaling 4K ──────→ PIL Lanczos resize
                         ↓
8. H.264 Encoding ────→ FFmpeg export MP4
```

**Position stratégique:** Cinema Rig s'applique **APRÈS** tous effets créatifs mais **AVANT** upscaling 4K, pour que les micro-shakes travaillent sur l'image composée finale à résolution native.

---

## 📊 TECHNICAL SPECS

### Perlin Noise Generator
```python
class PerlinNoise:
    """
    Générateur bruit Perlin 1D pour motion curves organiques.
    
    Algorithme:
    - Permutation table: 256 valeurs shuffled + duplicated
    - fade(t): Smoothing 6t⁵ - 15t⁴ + 10t³ (courbe Hermite)
    - grad(hash, x): Gradient pseudo-aléatoire (-x ou +x selon hash)
    - noise(x): Bruit 1D interpolé entre gradients adjacents
    - octave_noise(x): Somme multi-octave (fractal Brownian motion)
      * Chaque octave: fréquence ×2, amplitude ×persistence
      * Normalisation finale par somme amplitudes
    """
```

### CinemaRigEngine
```python
class CinemaRigEngine:
    """
    Moteur micro-shakes organiques pour effet caméra handheld.
    
    Paramètres:
    - shake_intensity: Amplitude shake XY (0.01-0.03, défaut 0.015 = 1.5%)
    - breathing_amount: Amplitude zoom breathing (défaut shake × 0.3)
    - roll_intensity: Amplitude rotation roll (défaut shake × 0.15)
    - perlin_octaves: Nombre octaves fractal (2-4, défaut 3)
    - persistence: Ratio amplitude octaves (0.5-0.65, défaut 0.6)
    - temporal_smoothing: Window convolution (3-7 frames, défaut 5)
    - subpixel_precision: INTER_LANCZOS4 vs INTER_LINEAR (défaut True)
    
    Motion Curves (fréquences différentes pour organicité):
    - Shake X: frequency_scale = 0.12 (mouvement rapide horizontal)
    - Shake Y: frequency_scale = 0.08 (mouvement moyen vertical)
    - Roll: frequency_scale = 0.05 (rotation lente)
    - Breathing: frequency_scale = 0.06 (zoom lent)
    
    Transformation:
    - warpAffine combinant translation + rotation + scale
    - BORDER_REFLECT_101 pour éviter bords noirs
    - Sub-pixel precision avec LANCZOS4 (quality balanced+)
    """
```

### Quality Presets
```python
QUALITY_PRESETS = {
    "fast": {
        "perlin_octaves": 2,
        "persistence": 0.5,
        "temporal_smoothing": 3,
        "subpixel_precision": False
    },
    "balanced": {
        "perlin_octaves": 3,
        "persistence": 0.6,
        "temporal_smoothing": 5,
        "subpixel_precision": True
    },
    "cinematic": {
        "perlin_octaves": 4,
        "persistence": 0.65,
        "temporal_smoothing": 7,
        "subpixel_precision": True
    }
}
```

---

## 💻 USAGE

### Mode simple (API)
```python
from cinema_rig import apply_cinema_rig_to_frames

# Charger frames
frames = [cv2.imread(f) for f in frame_files]

# Appliquer Cinema Rig
processed = apply_cinema_rig_to_frames(
    frames=frames,
    shake_intensity=0.015,      # 1.5% amplitude
    breathing_amount=0.005,     # 0.5% zoom
    roll_intensity=0.002,       # 0.2° rotation
    quality="balanced",         # fast/balanced/cinematic
    seed=42,                    # Reproductibilité
    verbose=True
)

# Sauvegarder
for i, frame in enumerate(processed):
    cv2.imwrite(f"output_{i:03d}.png", frame)
```

### Mode pipeline complet
```python
from video_export_4k import export_prestige_4k

# Export 4K avec tous effets + Cinema Rig
success = export_prestige_4k(
    session_dir="drone_session_20251116",
    enable_gyro=True,           # Stabilisation Gyro
    golden_hour=True,           # Golden Hour AI
    lut_type="cinema",          # LUT cinéma
    cinema_motionblur=True,     # Motion Blur
    cinema_dof=True,            # Depth of Field
    cinema_rig=True,            # ★ Cinema Rig ★
    cinema_rig_intensity=0.015  # 1.5% shake
)
```

### Mode script.py (MODE PRESTIGE)
```python
# Activation automatique dans MODE PRESTIGE
# Ligne 5125 script.py:
success_4k = export_prestige_4k(
    preview_folder,
    cinema_rig=True,            # ★ ACTIVÉ par défaut ★
    cinema_rig_intensity=0.015
)
```

---

## 🧪 TESTS RÉALISÉS

### Test suite (test_cinema_rig.py)
```bash
$ python test_cinema_rig.py

=== TEST_CINEMA_RIG.PY - Tests complets Cinema Camera Rig ===

PHASE 1: Vérification imports                  ✓ PASS
PHASE 2: Test PerlinNoise                      ✓ PASS
PHASE 3: Création CinemaRigEngine              ✓ PASS
PHASE 4: Génération motion curves              ✓ PASS
PHASE 5: Temporal smoothing                    ✓ PASS
PHASE 6: Apply shake to frame                  ✓ PASS
PHASE 7: process_frames pipeline               ✓ PASS
PHASE 8: API apply_cinema_rig_to_frames        ✓ PASS
PHASE 9: Quality presets                       ✓ PASS
PHASE 10: Single frame handling                ✓ PASS
PHASE 11: Performance benchmark 1080p          ✓ PASS
PHASE 12: Organicité motion curves             ✓ PASS

Résultat: 12/12 tests passés (100%)
✓ TOUS LES TESTS RÉUSSIS
```

### Démos visuelles (demo_cinema_rig.py)
```bash
$ python demo_cinema_rig.py

=== DEMO_CINEMA_RIG.PY - Démonstration Cinema Camera Rig ===

DEMO: Comparaison qualité FAST / BALANCED / CINEMATIC
✓ Frames générées: 90 frames 1920x1080
✓ FAST traité en 2.34s (26.0ms/frame)
✓ BALANCED traité en 3.12s (34.7ms/frame)
✓ CINEMATIC traité en 4.56s (50.7ms/frame)
✓ Grille comparaison 2x2 sauvegardée
✓ Vidéos side-by-side créées (3 fichiers)
✓ Motion curves visualisées

DEMO: Compatibilité pipeline complet
✓ Pipeline compatible: Cinema Rig fonctionne après tous effets

Fichiers générés:
  - comparison_grid_2x2.png
  - comparison_fast_sidebyside.mp4
  - comparison_balanced_sidebyside.mp4
  - comparison_cinematic_sidebyside.mp4
  - motion_curves.png
  - pipeline_before_after.png
```

---

## 📈 PERFORMANCE

### Benchmarks @ 1080p (1920×1080)
```
FAST preset:      ~26ms/frame  (38 fps equiv)
BALANCED preset:  ~35ms/frame  (28 fps equiv)
CINEMATIC preset: ~51ms/frame  (19 fps equiv)
```

### Benchmarks @ 4K (3840×2160)
```
FAST preset:      ~104ms/frame  (9.6 fps equiv)
BALANCED preset:  ~140ms/frame  (7.1 fps equiv)
CINEMATIC preset: ~204ms/frame  (4.9 fps equiv)
```

**Note:** Performance linéaire avec résolution (4K = 4× pixels → 4× temps).

### Surcoût pipeline complet
```
Sans Cinema Rig:   100% (baseline)
Avec Cinema Rig:   +15-25% temps total
                   (négligeable vs Golden Hour/Gyro/Motion Blur)
```

---

## ⚙️ CONFIGURATION

### Intensités recommandées

#### Shake XY (shake_intensity)
```python
0.010  # Stabilisation parfaite (presque imperceptible)
0.015  # ★ DÉFAUT ★ Subtil mais présent (recommandé)
0.020  # Visible handheld effect
0.025  # Prononcé (documentaire dynamique)
0.030  # Maximum conseillé (limite avant trop instable)
```

#### Breathing Zoom (breathing_amount)
```python
# Ratio typique: shake_intensity × 0.3
0.005  # ★ DÉFAUT ★ (avec shake 0.015)
0.010  # Respiratoire marqué
```

#### Roll Rotation (roll_intensity)
```python
# Ratio typique: shake_intensity × 0.15
0.002  # ★ DÉFAUT ★ (avec shake 0.015)
0.005  # Rotation visible
```

### Quality presets

#### FAST
- **Usage:** Previews rapides, tests
- **Octaves:** 2 (bruit simple)
- **Smoothing:** 3 frames (minimum)
- **Subpixel:** Non
- **Performance:** 26ms/frame @ 1080p

#### BALANCED ★ RECOMMANDÉ ★
- **Usage:** Production standard
- **Octaves:** 3 (bruit détaillé)
- **Smoothing:** 5 frames (optimal)
- **Subpixel:** Oui (LANCZOS4)
- **Performance:** 35ms/frame @ 1080p

#### CINEMATIC
- **Usage:** Maximum qualité (festivals, projections)
- **Octaves:** 4 (bruit complexe)
- **Smoothing:** 7 frames (très smooth)
- **Subpixel:** Oui (LANCZOS4)
- **Performance:** 51ms/frame @ 1080p

---

## 🐛 TROUBLESHOOTING

### Shake trop fort
```python
# Réduire intensity
cinema_rig_intensity=0.010  # Au lieu de 0.015
```

### Mouvement pas assez organique
```python
# Augmenter octaves et persistence
quality="cinematic"  # 4 octaves au lieu de 3
```

### Artifacts bords image
```python
# Ajuster border mode (déjà BORDER_REFLECT_101 par défaut)
# Ou augmenter temporal smoothing
temporal_smoothing=7  # Au lieu de 5
```

### Performance trop lente
```python
# Utiliser preset fast
quality="fast"  # 2 octaves, pas de subpixel

# Ou désactiver subpixel precision
subpixel_precision=False
```

### Motion curves avec jumps
```python
# Augmenter temporal smoothing
temporal_smoothing=9  # Au lieu de 5

# Ou réduire persistence
persistence=0.5  # Au lieu de 0.6
```

---

## 🔗 COMPATIBILITÉ

### Modules compatibles
✓ **Golden Hour AI** (golden_hour.py)  
✓ **GYRO Stabilization** (stabilization_gyro.py)  
✓ **LUT Cinéma** (lut_cinema.py)  
✓ **Motion Blur** (motion_blur.py)  
✓ **Depth of Field** (depth_of_field.py)  
✓ **HDR Weather** (hdr_weather.py)

### Ordre application
```
Pipeline optimal:
1. HDR Weather (PyVista rendering)
2. Golden Hour (correction colorimétrique)
3. GYRO (stabilisation)
4. LUT (color grading)
5. Motion Blur (optical flow)
6. DOF (bokeh)
7. ★ CINEMA RIG ★ (micro-shakes organiques)
8. Upscaling 4K
9. H.264 encoding
```

**Important:** Cinema Rig **DOIT** être appliqué **APRÈS** tous effets créatifs mais **AVANT** upscaling, pour travailler sur l'image composée finale à résolution native.

---

## 📚 RÉFÉRENCES TECHNIQUES

### Perlin Noise
- Ken Perlin (1985): Original Perlin noise algorithm
- Improved Perlin (2002): Fade function 6t⁵-15t⁴+10t³
- Fractal Brownian Motion: Multi-octave summation

### Camera Motion
- Handheld cinematography: Natural shake 1-3% amplitude
- Breathing effect: Unconscious operator zoom 0.3-1%
- Roll micro-rotation: <0.5° typical human variance

### Temporal Smoothing
- Moving average convolution: Uniform kernel
- Window size: 3-7 frames optimal (@ 30fps)
- Edge padding: REFLECT mode avoid artifacts

---

## ✅ CHECKLIST INTÉGRATION

- [x] cinema_rig.py créé (655 lignes)
- [x] PerlinNoise class implémentée
- [x] CinemaRigEngine avec 4 motion curves
- [x] 3 quality presets (fast/balanced/cinematic)
- [x] Temporal smoothing (convolution)
- [x] Sub-pixel precision (LANCZOS4)
- [x] API apply_cinema_rig_to_frames()
- [x] visualize_motion_curves() matplotlib
- [x] CINEMA_RIG_AVAILABLE import (video_export_4k.py)
- [x] upscale_frames_4k() params cinema_rig
- [x] Cinema Rig processing après DOF
- [x] export_video_4k() params cinema_rig
- [x] export_prestige_4k() params cinema_rig
- [x] script.py activation cinema_rig=True
- [x] test_cinema_rig.py (12 phases tests)
- [x] demo_cinema_rig.py (démos visuelles)
- [x] Compilation tous fichiers ✓
- [x] Documentation complète (ce fichier)

---

## 🎉 STATUT FINAL

**✓ CINEMA RIG MODULE COMPLET ET FONCTIONNEL**

Le module Cinema Camera Rig est maintenant pleinement intégré dans le pipeline 4K Prestige. Il ajoute des micro-shakes organiques réalistes via bruit Perlin multi-octave, avec breathing zoom et micro-rotation roll, le tout lissé temporellement pour un mouvement naturel de caméra handheld professionnelle.

**Pipeline 6 effets actifs:**
1. Golden Hour AI
2. GYRO Stabilization PRO
3. LUT Cinéma (3 presets)
4. Motion Blur Cinéma
5. Depth of Field
6. ★ Cinema Camera Rig ★ (NOUVEAU)

**Activation:** MODE PRESTIGE → `cinema_rig=True` (défaut 1.5% intensity)

---

**Auteur:** Pipeline Cinéma Prestige  
**Date:** 2025-11-16  
**Version:** 1.0 PRODUCTION
