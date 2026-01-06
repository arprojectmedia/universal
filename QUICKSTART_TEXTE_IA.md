# 🚀 TEXTE IA PREMIUM - Guide Rapide

## ⚡ Utilisation en 30 secondes

### Mode automatique (dans script.py)
```bash
python script.py
```
- **MODE SUPÉRIEUR** → Stories avec musique + caption automatique
- **MODE PRESTIGE** → Vidéo drone 4K/8K + caption automatique
- Captions sauvegardés dans fichiers `.txt` à côté des vidéos

---

## 📝 Utilisation programmatique

### Génération simple
```python
from text_ai import generate_complete_text

context = {
    "business_type": "palace",
    "content_type": "prestige",
    "mood": "elegant"
}

result = generate_complete_text(context)
print(result["caption"])
```

### Avec profil client
```python
from text_ai import generate_complete_text

profile = {
    "business_type": "palace",
    "slogan": "L'Excellence à la Française",
    "favorite_hooks": ["Vivez l'expérience palace"],
    "favorite_hashtags": ["#PalaceRitz", "#LuxeParis"],
    "hooks_mode": "mix",
    "hashtags_mode": "mix"
}

context = {"business_type": "palace", "content_type": "prestige"}
result = generate_complete_text(context, profile)
```

### Intégration dans workflow
```python
from text_ai_integrator import inject_text_to_story, inject_text_to_prestige

# MODE SUPÉRIEUR
success, caption, file = inject_text_to_story(
    story_path="output/story.mp4",
    business_type="salle_sport",
    save_caption=True
)

# MODE PRESTIGE
success, caption, file = inject_text_to_prestige(
    video_path="output/drone_4k.mp4",
    business_type="palace",
    save_caption=True
)
```

---

## 🎯 Modes de génération

### AUTO (IA uniquement)
```python
profile = {"hooks_mode": "auto"}
# → 100% IA, ignore favoris
```

### MIX ⭐ (Favoris + IA)
```python
profile = {
    "favorite_hooks": ["Hook 1", "Hook 2", "Hook 3"],
    "hooks_mode": "mix"
}
# → 3 favoris + 2 IA = 5 hooks
```

### MANUAL_ONLY (Favoris seulement)
```python
profile = {
    "favorite_hooks": ["Hook 1", "Hook 2"],
    "hooks_mode": "manual_only"
}
# → 2 favoris (fallback IA si vide)
```

---

## 🏷 Types d'entreprises

```python
TYPES = [
    "palace", "hotel", "spa", "luxe",
    "resto_gastro", "fast_food",
    "salon_coiffure", "coiffeur",
    "salle_sport", "gym",
    "tattoo", "streetwear",
    "garage_auto", "boutique", "commerce", "autre"
]
```

---

## #️⃣ Hashtags

### Banlist (automatiquement filtrés)
```python
INTERDITS = [
    "#fyp", "#foryou", "#follow", "#followme",
    "#like", "#likes", "#likeforlikes", "#f4f"
]
```

### Premium par secteur
- **Palace:** #LuxuryHotel #PalaceHotel #FiveStarHotel
- **Fitness:** #Fitness #Gym #GymLife #Workout
- **Restaurant:** #Gastronomie #Finedining #MichelinStar
- **Tattoo:** #Tattoo #TattooArt #Inked #BodyArt

---

## 🧪 Tests

```bash
# Tests unitaires (8 tests)
python test_text_ai.py

# Démonstration complète
python demo_text_ai.py

# Test module principal
python text_ai.py

# Test intégration
python text_ai_integrator.py
```

---

## 📊 Format de caption

```
Hook principal
Phrase contextuelle (optionnelle)

#Hashtag1 #Hashtag2 #Hashtag3 ...

— "Slogan"
```

**Exemple:**
```
Vivez l'expérience palace
Une perspective exceptionnelle sur notre établissement.

#PalaceRitz #LuxeParis #HauteCouture #LuxuryHotel #FiveStarHotel

— "L'Excellence à la Française"
```

---

## ⚙️ Configuration

### Dans script.py
```python
# Import conditionnel (safe)
try:
    from text_ai_integrator import inject_text_to_story
    TEXT_AI_AVAILABLE = True
except:
    TEXT_AI_AVAILABLE = False

# Utilisation
if TEXT_AI_AVAILABLE:
    inject_text_to_story(...)
```

### Désactiver
```python
# Option 1: Ne pas importer
# (supprimer text_ai.py et text_ai_integrator.py)

# Option 2: Flag global
TEXT_AI_AVAILABLE = False  # Forcer désactivation
```

---

## 📁 Fichiers créés

```
text_ai.py                      # Module principal (696 lignes)
text_ai_integrator.py           # Intégration safe (382 lignes)
test_text_ai.py                 # Tests unitaires (368 lignes)
demo_text_ai.py                 # Démonstrations (385 lignes)
TEXTE_IA_IMPLEMENTATION.md      # Documentation complète
QUICKSTART_TEXTE_IA.md          # Ce guide
```

---

## 🔒 Garanties

- ✅ **Pas de crash** si module manquant (import conditionnel)
- ✅ **Pas de crash** si erreur génération (try/except)
- ✅ **Pas d'impact** sur pipeline vidéo/musique
- ✅ **Backward compatible** 100%
- ✅ **Performance** négligeable (< 20ms)

---

## ⚠️ Troubleshooting

### Module non disponible
```
[TEXT_AI] Module Texte IA non disponible (fonctionnalité optionnelle)
```
→ Normal si fichiers manquants, système continue sans caption

### Erreur génération
```
[TEXT_AI] ⚠ Erreur génération caption: ...
```
→ Non bloquant, système continue, caption non généré

### Caption non sauvegardé
→ Vérifier permissions dossier
→ Vérifier espace disque

---

## 💡 Exemples rapides

### Palace
```python
context = {"business_type": "palace", "content_type": "prestige"}
# → Hooks: "Vivez l'expérience palace", "L'art de l'hospitalité"
# → Tags: #LuxuryHotel #PalaceHotel #FiveStarHotel
# → Slogan: "L'Excellence à la Française"
```

### Fitness
```python
context = {"business_type": "salle_sport", "content_type": "superieur"}
# → Hooks: "Dépassez vos limites", "Transformez votre corps"
# → Tags: #Fitness #Gym #GymLife #Workout
# → Slogan: "Votre Force, Notre Mission"
```

### Restaurant
```python
context = {"business_type": "resto_gastro", "content_type": "prestige"}
# → Hooks: "Une expérience culinaire inoubliable"
# → Tags: #Gastronomie #Finedining #MichelinStar
# → Slogan: "L'Excellence Gastronomique"
```

---

## 📞 Support

**Documentation complète:** `TEXTE_IA_IMPLEMENTATION.md`
**Tests:** `python test_text_ai.py`
**Démo:** `python demo_text_ai.py`

---

**🎉 Module TEXTE IA PREMIUM v1.0 - Prêt à l'emploi!**
