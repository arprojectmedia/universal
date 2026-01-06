# GUIDE MODULE MUSIQUE INTELLIGENTE - VERSION UNIVERSELLE
==========================================================

## Vue d'ensemble

Le module **MUSIQUE INTELLIGENTE** ajoute automatiquement une ambiance musicale adaptée à **TOUS les types de business** pour les stories vidéo (MODE SUPÉRIEUR) et vidéos drone 4K/8K (MODE PRESTIGE).

### Nouvelles Caractéristiques v2.0

✅ **Support UNIVERSEL** de tous types de business (palace, fast-food, gym, tattoo, etc.)  
✅ **Listes "avoid" spécifiques** par business (palace évite rap, gym évite zen, etc.)  
✅ **Rap/Rock autorisés** pour certains profils (streetwear, tattoo, gym)  
✅ **MODE PRESTIGE** pour vidéos drone 4K/8K  
✅ **Détection automatique** du style d'établissement  
✅ **Volume optimisé** selon le contexte (65% stories, 55% prestige)  
✅ **Fade in/out** professionnel (2s stories, 3s prestige)  

---

## Types de Business Supportés

### 🏛️ LUXE & HOSPITALITÉ

| Type | Tags musicaux | Évite | Tone |
|------|---------------|-------|------|
| **palace** | luxury, piano, strings, classical | rap, hip_hop, trap, hard_rock | calme |
| **hotel** | lounge, soft_piano, jazz_soft | rap, hip_hop, trap, metal | calme |
| **spa** | zen, water, relax, meditation | rap, hard_rock, energetic | calme |
| **luxe** | cinematic_soft, deep_ambient | rap, hip_hop, trap, metal | hyper_luxe |

### 🍽️ RESTAURATION

| Type | Tags musicaux | Évite | Tone |
|------|---------------|-------|------|
| **resto_gastro** | soft_jazz, acoustic, bossa_nova | rap, hip_hop, trap, hard_rock | calme |
| **fast_food** | pop_upbeat, commercial_friendly | explicit, aggressive, dark | dynamique_soft |

### 💇 BEAUTÉ & BIEN-ÊTRE

| Type | Tags musicaux | Évite | Tone |
|------|---------------|-------|------|
| **salon_coiffure** | modern_soft, chill_pop, indie_pop | hard_rock, metal, aggressive | dynamique_soft |

### 💪 SPORT & FITNESS

| Type | Tags musicaux | Évite | Tone |
|------|---------------|-------|------|
| **salle_sport** | energetic, workout, edm_soft, rock_motivational | calm, zen, meditation | energique |

### 🎨 LIFESTYLE

| Type | Tags musicaux | Évite | Tone |
|------|---------------|-------|------|
| **tattoo** | rock_alternative, indie, punk_soft, metal_soft | classical, zen, meditation | dynamique |
| **streetwear** | hip_hop_instrumental, trap_soft, urban | classical, jazz_traditional | urban |
| **garage_auto** | rock_soft, indie, blues_modern | classical, zen, meditation | dynamique_soft |

### 🛍️ COMMERCE

| Type | Tags musicaux | Évite | Tone |
|------|---------------|-------|------|
| **boutique** | soft_pop_instrumental, acoustic_light | hard_rock, metal, aggressive | dynamique_soft |

---

## Différences Clés

### ⚠️ Plus de Blacklist Globale

**AVANT v2.0** : Rap/trap/rock bannis pour TOUS les business  
**MAINTENANT v2.0** : Chaque business a sa liste "avoid" spécifique

**Exemples** :
- ✅ **Palace** : Évite rap/trap/rock → Piano/luxury OK
- ✅ **Streetwear** : Accepte hip_hop_instrumental/trap_soft → Classical évité
- ✅ **Gym** : Accepte rock_motivational/edm → Zen/meditation évité
- ✅ **Tattoo** : Accepte rock_alternative/indie → Classical évité

---

## Installation

Le module `music_ai.py` v2.0 est déjà installé avec les nouveaux profils.

---

## Utilisation

### Mode automatique MODE SUPÉRIEUR (stories)

```python
from music_ai import auto_apply_music_to_story

# Palace (musique raffinée)
success, output = auto_apply_music_to_story(
    video_path="exports/instagram/story/story_01.mp4",
    client_name="Le Grand Hotel Paris",
    volume=0.65
)

# Fast-food (musique commerciale)
success, output = auto_apply_music_to_story(
    video_path="exports/instagram/story/story_02.mp4",
    client_name="McDonald's Toulouse",
    volume=0.65
)

# Gym (musique énergique)
success, output = auto_apply_music_to_story(
    video_path="exports/instagram/story/story_03.mp4",
    client_name="Fitness Park Premium",
    volume=0.65
)
```

### Mode automatique MODE PRESTIGE (drone 4K/8K)

```python
from music_ai import apply_music_to_prestige_video

# Vidéo drone avec musique (nouveau)
success, output = apply_music_to_prestige_video(
    video_path="exports/drone/prestige_4k.mp4",
    client_name="Tattoo Studio Ink",
    enable_prestige_music=True,  # Active la musique
    mood="cinematic",
    volume=0.55  # Volume réduit pour vidéos longues
)

# Désactiver la musique pour une vidéo
success, output = apply_music_to_prestige_video(
    video_path="exports/drone/prestige_4k.mp4",
    client_name="Spa Nuxe",
    enable_prestige_music=False  # Pas de musique
)
```

---

## Workflow complet

### MODE SUPÉRIEUR (Stories Instagram 15s)

```
1. 📸 Capture images
   └─> Frames exportées

2. 🎨 Traitement visuel
   ├─> Stabilisation gyro
   ├─> LUT Cinéma
   └─> Depth of Field

3. 🎬 Création story video
   └─> Export story.mp4

4. 🎵 MUSIQUE INTELLIGENTE (AUTOMATIQUE)
   ├─> Détection business_type
   │   ├─> Palace → piano/luxury
   │   ├─> Fast food → pop/commercial
   │   ├─> Gym → energetic/workout
   │   ├─> Spa → zen/meditation
   │   └─> Tattoo → rock/alternative
   │
   ├─> Sélection tags appropriés
   ├─> Filtrage selon liste 'avoid'
   ├─> Choix musique depuis bibliothèque
   └─> Mix audio (volume 65%, fade 2s)

5. ✅ Export story_with_music.mp4
```

### MODE PRESTIGE (Vidéos drone 4K/8K)

```
1. 🚁 Vidéo drone 4K/8K
   └─> Video haute résolution

2. 🎥 Post-production
   ├─> Stabilisation avancée
   ├─> Color grading
   └─> Export drone_prestige.mp4

3. 🎵 MUSIQUE INTELLIGENTE (SI enable_prestige_music=True)
   ├─> Détection business_type
   ├─> Sélection style cinématique
   ├─> Volume réduit (55% pour vidéos longues)
   ├─> Fade plus long (3s)
   └─> Mix audio professionnel

4. ✅ Export drone_prestige_with_music.mp4
```

---

## Cas d'Usage Réels

### 🏰 Palace Le Meurice Paris
- **Type**: palace
- **Video**: Story Instagram (15s)
- **Musique**: Piano élégant, strings classiques
- **Évite**: Rap, trap, hard rock
- **Résultat**: Ambiance raffinée premium

### 🍔 McDonald's Champs-Élysées
- **Type**: fast_food
- **Video**: Story Instagram (15s)
- **Musique**: Pop upbeat, commercial friendly
- **Évite**: Explicit, dark, aggressive
- **Résultat**: Énergie commerciale positive

### 💪 Fitness Park Montparnasse
- **Type**: salle_sport
- **Video**: Vidéo drone 4K (60s)
- **Musique**: EDM énergique, rock motivational
- **Évite**: Zen, meditation, calme
- **Résultat**: Motivation et dynamisme

### 🧘 Spa Nuxe Fontainebleau
- **Type**: spa
- **Video**: Story Instagram (15s)
- **Musique**: Zen water, meditation, ambient
- **Évite**: Énergique, rock, rap
- **Résultat**: Relaxation et bien-être

### 🎨 Tattoo Ink Studio
- **Type**: tattoo
- **Video**: Vidéo drone 4K (60s)
- **Musique**: Rock alternative, indie, punk soft
- **Évite**: Classical, zen, meditation
- **Résultat**: Attitude urbaine edgy

### 👟 Streetwear Hypebeast
- **Type**: streetwear
- **Video**: Story Instagram (15s)
- **Musique**: Hip hop instrumental, trap soft
- **Évite**: Classical, jazz traditionnel
- **Résultat**: Vibe urbaine moderne

---

## Ajout de vos propres musiques

### 1. Formats acceptés

- `.mp3` (recommandé)
- `.wav`
- `.m4a`
- `.ogg`

### 2. Convention de nommage

Nommez vos fichiers selon le pattern : `tags_mood_description.mp3`

**Exemples** :
```
piano_luxury_elegant_v2.mp3
hip_hop_instrumental_urban.mp3
rock_alternative_indie.mp3
edm_workout_energetic.mp3
zen_water_relax_nature.mp3
```

### 3. Ajout dans la bibliothèque

Copiez vos musiques dans :
```
assets/music_ai/library/
```

Le module les détectera automatiquement lors du prochain lancement.

---

## Dépannage

### Problème : Aucune musique appliquée

**Solutions** :
1. Vérifier que le MODE SUPÉRIEUR est activé
2. Vérifier présence musiques dans `assets/music_ai/library/`
3. Vérifier que FFmpeg est installé
4. Consulter les logs pour erreurs

### Problème : Mauvaise musique sélectionnée

**Solutions** :
1. Vérifier le nom du client (détection automatique)
2. Forcer la catégorie manuellement
3. Renommer les fichiers musique avec tags appropriés
4. Ajuster `music_tags.json`

### Problème : Volume trop fort/faible

**Solutions** :
1. Modifier `volume=0.65` dans l'appel
2. Ajuster `DEFAULT_VOLUME` dans `music_ai.py`
3. Normaliser vos fichiers audio source

---

## Tests

### Test module universel

```bash
py test_music_ai_universal.py
```

Résultat attendu : **8/8 tests passés (100%)**

Tests effectués :
- Détection style universelle (16 cas)
- Tags par business (12 types)
- Avoid lists spécifiques
- Palace vs Fast Food
- Gym vs Spa
- Tattoo/Garage rock accepté
- Configuration complète
- Plus de blacklist globale

### Test démonstration

```bash
py demo_music_ai_universal.py
```

Affiche :
- Détection universelle de style
- Profils musicaux opposés
- Listes 'avoid' adaptées
- Catalogue complet des business
- Intégration workflow
- Cas d'usage réels

---

## Configuration avancée

### Paramètres dans music_ai.py

```python
# Volume par défaut
DEFAULT_VOLUME = 0.65  # Stories (0.0-1.0)

# Durées fade
FADE_IN = 2.0   # Stories
FADE_OUT = 2.0  # Stories

# MODE PRESTIGE
PRESTIGE_VOLUME = 0.55  # Vidéos longues
PRESTIGE_FADE = 3.0     # Fade plus long
```

### Personnalisation des tags

Éditez `assets/music_ai/music_tags.json` pour ajouter/modifier business :

```json
{
  "mon_business": {
    "tags": ["custom_tag1", "custom_tag2"],
    "mood": "custom_mood",
    "tone": "calme",
    "description": "Description de mon business",
    "avoid": ["tag_a_eviter1", "tag_a_eviter2"]
  }
}
```

**Important** : Chaque business doit avoir sa liste `avoid` spécifique.

---

## Sources musicales recommandées

### Musiques libres

- **FreeMusicArchive** : freemusicarchive.org
- **Incompetech** : incompetech.com
- **YouTube Audio Library** : youtube.com/audiolibrary

### Musiques générées IA

- **Suno AI** : suno.ai
- **AIVA** : aiva.ai
- **Soundraw** : soundraw.io
- **Mubert** : mubert.com

### Bibliothèques royalty-free

- **Epidemic Sound** : epidemicsound.com
- **Artlist** : artlist.io
- **AudioJungle** : audiojungle.net

⚠️ **Important** : Vérifiez toujours les licences avant utilisation commerciale.

---

## Support

Pour toute question ou problème :

1. Consulter les logs dans la console
2. Vérifier le fichier `music_tags.json`
3. Tester avec `test_music_ai.py`
4. Consulter la documentation FFmpeg

---

## Changelog

### Version 2.0 (2025-11-17) - VERSION UNIVERSELLE 🎉
- ✅ **Support TOUS les types de business** (12+ profils)
- ✅ Palace, spa, resto_gastro, fast_food
- ✅ Salon_coiffure, salle_sport, garage_auto
- ✅ Tattoo, streetwear, boutique, luxe, hotel
- ✅ **Listes 'avoid' spécifiques** par business (plus de blacklist globale)
- ✅ **Rap/rock autorisés** pour profils adaptés (streetwear, tattoo, gym)
- ✅ **MODE PRESTIGE** pour vidéos drone 4K/8K
- ✅ Fonction `apply_music_to_prestige_video()` avec `enable_prestige_music`
- ✅ Volume adapté (65% stories, 55% prestige)
- ✅ Fade adapté (2s stories, 3s prestige)
- ✅ Tests complets (8/8 phases = 100%)
- ✅ Démonstration universelle

### Version 1.0 (2025-11-16) - VERSION INITIALE
- ✅ Détection automatique style établissement
- ✅ 7 styles prédéfinis (palace, spa, restaurant, etc.)
- ✅ Blacklist musiques inadaptées
- ✅ Sélection intelligente depuis bibliothèque
- ✅ Mix audio professionnel (fade in/out)
- ✅ Intégration MODE SUPÉRIEUR
- ✅ 8 musiques placeholder incluses
- ✅ Tests complets (100%)

---

**© 2025 - Module MUSIQUE INTELLIGENTE - Version Universelle 2.0**
