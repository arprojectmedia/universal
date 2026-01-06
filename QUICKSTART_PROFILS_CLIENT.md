# 🚀 PROFILS CLIENT - Quick Start Guide

## ⚡ Démarrage rapide en 5 minutes

### 1. Créer un profil (méthode CLI)

```bash
python config_client_profile.py
```

Choisir option **2** et suivre les instructions.

---

### 2. Créer un profil (méthode code)

```python
from client_profiles import save_client_profile

profile = {
    "client_id": "mon_client",
    "business_type": "hotel",
    "slogan": "Votre Excellence au Quotidien",
    "favorite_hooks": ["Hook 1", "Hook 2", "Hook 3"],
    "favorite_hashtags": ["#MonClient", "#Excellence", "#Service"],
    "hooks_mode": "mix",
    "hashtags_mode": "mix",
    "music_preferences": {
        "preferred_styles": ["elegant", "lounge"],
        "forbidden_styles": ["trap", "metal"],
        "intensity": "medium"
    }
}

save_client_profile("mon_client", profile)
```

---

### 3. Utiliser un profil avec MODE SUPÉRIEUR

```python
from client_profiles import merge_hooks_with_profile, merge_hashtags_with_profile, inject_slogan_into_caption
from music_ai import auto_apply_music_to_story

client_id = "mon_client"

# Hooks
ai_hooks = ["AI Hook 1", "AI Hook 2", "AI Hook 3"]
final_hooks = merge_hooks_with_profile(client_id, ai_hooks, max_hooks=5)

# Hashtags
ai_tags = ["luxury", "hotel", "travel"]
final_tags = merge_hashtags_with_profile(client_id, ai_tags, max_tags=10)

# Caption
caption = f"{final_hooks[0]}\n\n{' '.join(final_tags)}"
final_caption = inject_slogan_into_caption(caption, client_id)

# Musique
success, output = auto_apply_music_to_story(
    video_path="story.mp4",
    style="hotel",
    mood="elegant",
    client_id=client_id  # ← Active le profil
)
```

---

### 4. Utiliser un profil avec MODE PRESTIGE

```python
from client_profiles import inject_slogan_into_caption
from music_ai import apply_music_to_prestige_video

client_id = "mon_client"

# Caption avec slogan
caption = "Notre établissement vu du ciel."
final_caption = inject_slogan_into_caption(caption, client_id)

# Musique
success, output = apply_music_to_prestige_video(
    video_path="drone_4k.mp4",
    client_name="Mon Client",
    mood="cinematic",
    client_id=client_id  # ← Active le profil
)
```

---

## 📋 Modes de génération

### AUTO
```python
"hooks_mode": "auto"
```
→ Utilise **uniquement l'IA**, ignore les favoris

### MIX ⭐ (Recommandé)
```python
"hooks_mode": "mix"
```
→ Commence par les **favoris**, complète avec **IA**

### MANUAL_ONLY
```python
"hooks_mode": "manual_only"
```
→ Utilise **uniquement favoris** (fallback IA si vide)

---

## 🎵 Préférences musicales

### Styles préférés → +5 bonus
```python
"preferred_styles": ["elegant", "lounge", "jazz"]
```

### Styles interdits → Filtrés
```python
"forbidden_styles": ["trap", "metal", "techno"]
```

### Intensité
```python
"intensity": "low" | "medium" | "high"
```

---

## 🔍 Commandes utiles

### Lister tous les profils
```bash
python -c "from client_profiles import list_all_clients; print(list_all_clients())"
```

### Afficher un profil
```bash
python -c "from client_profiles import load_client_profile; import json; print(json.dumps(load_client_profile('mon_client'), indent=2))"
```

### Valider un profil
```bash
python -c "from client_profiles import load_client_profile, validate_profile; p = load_client_profile('mon_client'); is_valid, errors = validate_profile(p); print('✓ Valide' if is_valid else f'✗ Erreurs: {errors}')"
```

### Tester le système
```bash
python demo_profils_client.py
```

---

## 📁 Fichiers importants

| Fichier | Description |
|---------|-------------|
| `config/client_profiles.json` | Base de données profils (à sauvegarder) |
| `client_profiles.py` | Module principal |
| `config_client_profile.py` | Interface de configuration |
| `README_PROFILS_CLIENT.md` | Documentation complète |
| `IMPLEMENTATION_PROFILS_CLIENT.md` | Résumé d'implémentation |

---

## 🏷 Types d'entreprises

```
palace, hotel, spa, luxe, resto_gastro, fast_food, 
salon_coiffure, coiffeur, salle_sport, gym, tattoo, 
streetwear, garage_auto, boutique, commerce, autre
```

---

## 💡 Exemples rapides

### Palace
```python
{
    "business_type": "palace",
    "slogan": "L'Excellence à la Française",
    "preferred_styles": ["classical", "orchestral", "elegant"],
    "forbidden_styles": ["trap", "drill"],
    "intensity": "medium"
}
```

### Salle de sport
```python
{
    "business_type": "salle_sport",
    "slogan": "Dépassez Vos Limites",
    "preferred_styles": ["energetic", "workout", "motivational"],
    "forbidden_styles": ["classical", "ambient"],
    "intensity": "high"
}
```

### Fast-food
```python
{
    "business_type": "fast_food",
    "slogan": "Le Goût qui Fait Revenir",
    "preferred_styles": ["pop", "upbeat", "commercial"],
    "forbidden_styles": ["classical", "jazz"],
    "intensity": "medium"
}
```

---

## ⚠️ Troubleshooting

### Profil non trouvé
```
⚠ Profil non trouvé: mon_client
```
→ Vérifier l'orthographe du `client_id` ou créer le profil

### Module non disponible
```
⚠ Module client_profiles non disponible
```
→ Vérifier que `client_profiles.py` est dans le même dossier

### Erreur de validation
```
✗ Champ manquant: slogan
```
→ Utiliser `config_client_profile.py` pour édition guidée

---

## 🎯 Support

**Documentation complète:** `README_PROFILS_CLIENT.md`
**Tests:** `python demo_profils_client.py`
**Configuration:** `python config_client_profile.py`

---

**🎉 Prêt à l'emploi en 5 minutes!**
