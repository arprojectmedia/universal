# 📁 SYSTÈME DE PROFILS CLIENT - Documentation Complète

## 🎯 Vue d'ensemble

Le système de **PROFILS CLIENT** permet de stocker et gérer des préférences personnalisées pour chaque client, incluant:

- **Slogan** de l'établissement
- **Hooks favoris** (accroches marketing)
- **Hashtags favoris** (tags réseaux sociaux)
- **Préférences musicales** (styles préférés/interdits)
- **Modes de génération** (auto/mix/manual_only)

Ces profils s'intègrent automatiquement dans:
- **MODE SUPÉRIEUR** (Stories Instagram/Snapchat)
- **MODE PRESTIGE** (Vidéos drone 4K/8K)

---

## 📂 Architecture du système

### Structure de stockage

```
config/
└── client_profiles.json    # Base de données JSON des profils
```

### Modules Python

```
client_profiles.py           # Module principal de gestion des profils
config_client_profile.py     # Script interactif de configuration
music_ai.py                  # Intégration musique intelligente
```

---

## 🗂 Structure d'un profil

```json
{
  "palace_ritz": {
    "client_id": "palace_ritz",
    "business_type": "palace",
    "slogan": "L'Excellence à la Française",
    
    "favorite_hooks": [
      "Découvrez le luxe absolu",
      "Un art de vivre unique",
      "L'élégance incarnée"
    ],
    
    "favorite_hashtags": [
      "#PalaceRitz",
      "#LuxeParis",
      "#HauteCouture"
    ],
    
    "hooks_mode": "mix",
    "hashtags_mode": "mix",
    
    "music_preferences": {
      "preferred_styles": ["classical", "orchestral", "elegant"],
      "forbidden_styles": ["trap", "drill", "techno"],
      "intensity": "medium"
    }
  }
}
```

---

## 🏷 Types d'entreprises supportés

Le système supporte **16 types d'entreprises**:

| Type | Description |
|------|-------------|
| `palace` | Hôtels de luxe 5* |
| `hotel` | Hôtels standard |
| `spa` | Centres de bien-être |
| `luxe` | Boutiques de luxe |
| `resto_gastro` | Restaurants gastronomiques |
| `fast_food` | Restauration rapide |
| `salon_coiffure` | Salons de coiffure |
| `coiffeur` | Coiffeurs indépendants |
| `salle_sport` | Salles de sport/fitness |
| `gym` | Gyms/crossfit |
| `tattoo` | Studios de tatouage |
| `streetwear` | Boutiques streetwear |
| `garage_auto` | Garages automobiles |
| `boutique` | Boutiques généralistes |
| `commerce` | Commerces divers |
| `autre` | Autres types |

---

## 🎛 Modes de génération

### Hooks et Hashtags

Trois modes disponibles pour contrôler la génération:

#### 1. **Mode AUTO**
```python
"hooks_mode": "auto"
```
- Utilise **uniquement l'IA** pour générer les hooks
- Ignore complètement les hooks favoris
- Idéal pour: Nouveaux clients sans préférences établies

#### 2. **Mode MIX** ⭐ (Recommandé)
```python
"hooks_mode": "mix"
```
- Commence par les **hooks favoris**
- Complète avec de l'**IA** si besoin de plus
- Exemple: 3 favoris + 2 IA = 5 hooks au total
- Idéal pour: Clients avec quelques hooks testés + découverte de nouveaux

#### 3. **Mode MANUAL_ONLY**
```python
"hooks_mode": "manual_only"
```
- Utilise **uniquement les favoris**
- Fallback IA si la liste de favoris est vide (sécurité)
- Idéal pour: Clients avec des hooks très spécifiques validés

---

## 🎵 Préférences musicales

### Styles préférés
```python
"preferred_styles": ["jazz", "lounge", "chill"]
```
- Donne un **bonus de +5 points** au score de correspondance
- Augmente les chances de sélection de ces styles

### Styles interdits
```python
"forbidden_styles": ["trap", "metal", "dubstep"]
```
- **Filtre complètement** ces styles de la sélection
- Garantit qu'ils ne seront jamais utilisés

### Intensité
```python
"intensity": "low" | "medium" | "high"
```
- `low`: Musique d'ambiance discrète
- `medium`: Équilibre présence/discrétion (défaut)
- `high`: Musique dynamique et présente

---

## 🚀 Utilisation pratique

### 1. Création d'un profil (méthode interactive)

```bash
python config_client_profile.py
```

Menu interactif:
```
🎯 GESTION DES PROFILS CLIENTS
1. Lister tous les profils
2. Créer un nouveau profil
3. Modifier un profil existant
4. Supprimer un profil
5. Afficher les détails d'un profil
6. Valider un profil
0. Quitter
```

### 2. Création d'un profil (méthode programmatique)

```python
from client_profiles import save_client_profile

profile = {
    "client_id": "fitness_club_premium",
    "business_type": "salle_sport",
    "slogan": "Dépassez Vos Limites",
    "favorite_hooks": [
        "Transformez votre corps",
        "Rejoignez la communauté",
        "Votre force, notre mission"
    ],
    "favorite_hashtags": [
        "#FitnessClubPremium",
        "#MotivationQuotidienne",
        "#TransformationPhysique"
    ],
    "hooks_mode": "mix",
    "hashtags_mode": "mix",
    "music_preferences": {
        "preferred_styles": ["energetic", "workout", "motivational"],
        "forbidden_styles": ["classical", "ambient", "meditation"],
        "intensity": "high"
    }
}

save_client_profile(profile)
```

### 3. Utilisation dans MODE SUPÉRIEUR (Stories)

```python
from music_ai import auto_apply_music_to_story

success, output_path = auto_apply_music_to_story(
    video_path="story.mp4",
    style="salle_sport",
    mood="energetic",
    volume=0.65,
    client_id="fitness_club_premium"  # ← Active le profil
)
```

### 4. Utilisation dans MODE PRESTIGE (Drone 4K/8K)

```python
from music_ai import apply_music_to_prestige_video

success, output_path = apply_music_to_prestige_video(
    video_path="drone_4k.mp4",
    client_name="Fitness Club Premium",
    mood="cinematic",
    volume=0.55,
    client_id="fitness_club_premium"  # ← Active le profil
)
```

### 5. Intégration hooks/hashtags

```python
from client_profiles import merge_hooks_with_profile, merge_hashtags_with_profile

# Génération IA (exemple)
ai_hooks = generate_hooks_ai(theme="fitness", count=5)

# Fusion avec favoris selon le mode
final_hooks = merge_hooks_with_profile(
    client_id="fitness_club_premium",
    ai_hooks=ai_hooks,
    max_hooks=5
)

# Résultat en mode "mix":
# ['Hook favori 1', 'Hook favori 2', 'Hook favori 3', 'Hook IA 1', 'Hook IA 2']
```

### 6. Injection du slogan

```python
from client_profiles import inject_slogan_into_caption

caption = "Découvrez notre nouveau programme de transformation physique."
final_caption = inject_slogan_into_caption(
    text=caption,
    client_id="fitness_club_premium",
    separator="\n\n"
)

# Résultat:
# "Découvrez notre nouveau programme de transformation physique.
# 
# — "Dépassez Vos Limites""
```

---

## 🔧 API du module `client_profiles.py`

### Gestion des profils

#### `load_client_profile(client_id: str) -> dict`
Charge un profil client. Fusionne avec DEFAULT_PROFILE si incomplet.

```python
profile = load_client_profile("palace_ritz")
```

#### `save_client_profile(profile: dict) -> bool`
Sauvegarde ou met à jour un profil.

```python
success = save_client_profile(profile)
```

#### `delete_client_profile(client_id: str) -> bool`
Supprime un profil.

```python
success = delete_client_profile("old_client")
```

#### `list_all_clients() -> List[str]`
Liste tous les IDs clients existants.

```python
clients = list_all_clients()  # ['palace_ritz', 'fitness_club', ...]
```

---

### Accesseurs

#### `get_client_slogan(client_id: str) -> str`
Récupère le slogan d'un client.

```python
slogan = get_client_slogan("palace_ritz")
```

#### `get_favorite_hooks(client_id: str) -> List[str]`
Récupère les hooks favoris.

```python
hooks = get_favorite_hooks("palace_ritz")
```

#### `get_favorite_hashtags(client_id: str) -> List[str]`
Récupère les hashtags favoris (normalisés avec #).

```python
tags = get_favorite_hashtags("palace_ritz")
```

#### `get_music_preferences(client_id: str) -> dict`
Récupère les préférences musicales complètes.

```python
music_prefs = get_music_preferences("palace_ritz")
# {'preferred_styles': [...], 'forbidden_styles': [...], 'intensity': 'medium'}
```

#### `get_hooks_mode(client_id: str) -> str`
Récupère le mode de génération des hooks.

```python
mode = get_hooks_mode("palace_ritz")  # 'auto', 'mix', ou 'manual_only'
```

#### `get_hashtags_mode(client_id: str) -> str`
Récupère le mode de génération des hashtags.

```python
mode = get_hashtags_mode("palace_ritz")
```

#### `get_business_type(client_id: str) -> str`
Récupère le type d'entreprise.

```python
biz_type = get_business_type("palace_ritz")  # 'palace'
```

---

### Helpers d'intégration

#### `merge_hooks_with_profile(client_id: str, ai_hooks: List[str], max_hooks: int) -> List[str]`
Fusionne hooks favoris + IA selon le mode configuré.

```python
final_hooks = merge_hooks_with_profile(
    client_id="palace_ritz",
    ai_hooks=["Hook IA 1", "Hook IA 2", "Hook IA 3"],
    max_hooks=5
)
# Mode 'mix' → ['Favori 1', 'Favori 2', 'Favori 3', 'Hook IA 1', 'Hook IA 2']
```

#### `merge_hashtags_with_profile(client_id: str, ai_hashtags: List[str], max_hashtags: int) -> List[str]`
Fusionne hashtags favoris + IA selon le mode configuré.

```python
final_tags = merge_hashtags_with_profile(
    client_id="palace_ritz",
    ai_hashtags=["luxury", "paris", "travel"],
    max_hashtags=10
)
# Mode 'mix' → ['#PalaceRitz', '#LuxeParis', '#HauteCouture', '#luxury', '#paris', ...]
```

#### `inject_slogan_into_caption(text: str, client_id: str, separator: str = "\n\n") -> str`
Ajoute le slogan à un texte avec formatage.

```python
final_text = inject_slogan_into_caption(
    text="Découvrez notre établissement...",
    client_id="palace_ritz",
    separator="\n\n"
)
# "Découvrez notre établissement...\n\n— "L'Excellence à la Française""
```

#### `validate_profile(profile: dict) -> Tuple[bool, List[str]]`
Valide la structure et les valeurs d'un profil.

```python
is_valid, errors = validate_profile(profile)
if not is_valid:
    for error in errors:
        print(f"Erreur: {error}")
```

---

## ✅ Exemples de profils par type

### 🏰 Palace / Hôtel de luxe

```json
{
  "client_id": "palace_ritz",
  "business_type": "palace",
  "slogan": "L'Art de l'Hospitalité Française",
  "favorite_hooks": [
    "Vivez l'expérience palace",
    "L'élégance à la française",
    "Où le rêve devient réalité"
  ],
  "favorite_hashtags": [
    "#PalaceRitz",
    "#LuxuryHotel",
    "#ParisianElegance"
  ],
  "hooks_mode": "mix",
  "hashtags_mode": "mix",
  "music_preferences": {
    "preferred_styles": ["classical", "orchestral", "elegant", "piano"],
    "forbidden_styles": ["trap", "drill", "techno", "dubstep"],
    "intensity": "medium"
  }
}
```

### 💪 Salle de sport

```json
{
  "client_id": "fitness_club_premium",
  "business_type": "salle_sport",
  "slogan": "Dépassez Vos Limites",
  "favorite_hooks": [
    "Transformez votre corps",
    "Rejoignez notre communauté",
    "Votre force, notre mission"
  ],
  "favorite_hashtags": [
    "#FitnessClubPremium",
    "#MotivationQuotidienne",
    "#TransformationPhysique"
  ],
  "hooks_mode": "mix",
  "hashtags_mode": "auto",
  "music_preferences": {
    "preferred_styles": ["energetic", "workout", "motivational", "edm"],
    "forbidden_styles": ["classical", "ambient", "meditation", "jazz"],
    "intensity": "high"
  }
}
```

### 🍔 Fast-food / Restauration rapide

```json
{
  "client_id": "burger_kingdom",
  "business_type": "fast_food",
  "slogan": "Le Goût qui Vous Fait Revenir",
  "favorite_hooks": [
    "Nos burgers cultes sont de retour",
    "Livraison en moins de 30 min",
    "100% viande française"
  ],
  "favorite_hashtags": [
    "#BurgerKingdom",
    "#Foodporn",
    "#BurgerLover"
  ],
  "hooks_mode": "mix",
  "hashtags_mode": "mix",
  "music_preferences": {
    "preferred_styles": ["pop", "upbeat", "fun", "commercial"],
    "forbidden_styles": ["classical", "jazz", "meditation"],
    "intensity": "medium"
  }
}
```

### 🎨 Salon de tatouage

```json
{
  "client_id": "ink_masters_studio",
  "business_type": "tattoo",
  "slogan": "Art Corporel, Âme Éternelle",
  "favorite_hooks": [
    "Votre peau est notre toile",
    "Tatouages personnalisés par des artistes",
    "Hygiène irréprochable, créativité sans limite"
  ],
  "favorite_hashtags": [
    "#InkMasters",
    "#TattooArt",
    "#CustomTattoo"
  ],
  "hooks_mode": "manual_only",
  "hashtags_mode": "mix",
  "music_preferences": {
    "preferred_styles": ["rock", "alternative", "indie", "urban"],
    "forbidden_styles": ["country", "classical", "children"],
    "intensity": "medium"
  }
}
```

### 👕 Boutique streetwear

```json
{
  "client_id": "urban_tribe_store",
  "business_type": "streetwear",
  "slogan": "Express Your Tribe",
  "favorite_hooks": [
    "Nouvelle drop exclusive",
    "Édition limitée - 48h seulement",
    "Le style qui fait la différence"
  ],
  "favorite_hashtags": [
    "#UrbanTribe",
    "#StreetwearStyle",
    "#HypeBeast"
  ],
  "hooks_mode": "mix",
  "hashtags_mode": "auto",
  "music_preferences": {
    "preferred_styles": ["hiphop", "trap", "urban", "drill"],
    "forbidden_styles": ["classical", "country", "jazz"],
    "intensity": "high"
  }
}
```

---

## 🔄 Intégration dans les workflows

### MODE SUPÉRIEUR (Stories Instagram/Snapchat)

```python
# Pipeline complet avec profil
from client_profiles import merge_hooks_with_profile, merge_hashtags_with_profile, inject_slogan_into_caption
from music_ai import auto_apply_music_to_story

client_id = "fitness_club_premium"

# 1. Génération hooks IA
ai_hooks = generate_hooks_ai(theme="fitness", count=5)
final_hooks = merge_hooks_with_profile(client_id, ai_hooks, max_hooks=3)

# 2. Génération hashtags IA
ai_tags = generate_hashtags_ai(theme="fitness", count=20)
final_tags = merge_hashtags_with_profile(client_id, ai_tags, max_hashtags=10)

# 3. Caption avec slogan
caption = f"{final_hooks[0]}\n\n{' '.join(final_tags)}"
final_caption = inject_slogan_into_caption(caption, client_id)

# 4. Application musique
success, output_path = auto_apply_music_to_story(
    video_path="story.mp4",
    style="salle_sport",
    mood="energetic",
    volume=0.65,
    client_id=client_id
)

# 5. Publier avec caption
publish_story(output_path, caption=final_caption)
```

### MODE PRESTIGE (Drone 4K/8K)

```python
from client_profiles import inject_slogan_into_caption
from music_ai import apply_music_to_prestige_video

client_id = "palace_ritz"

# 1. Génération vidéo drone (supposée faite)
drone_video = "output/palace_ritz_4k.mp4"

# 2. Caption description
caption = "Découvrez le Palace Ritz Paris vu du ciel. Une architecture d'exception au cœur de la capitale."
final_caption = inject_slogan_into_caption(caption, client_id)

# 3. Application musique intelligente
success, output_path = apply_music_to_prestige_video(
    video_path=drone_video,
    client_name="Palace Ritz Paris",
    category="luxe",
    mood="cinematic",
    volume=0.55,
    client_id=client_id
)

# 4. Export final
export_prestige_video(output_path, caption=final_caption, resolution="4K")
```

---

## ⚙️ Compatibilité et fallbacks

### Backward Compatibility

Tous les paramètres `client_id` sont **optionnels**:

```python
# Sans profil (comportement original)
auto_apply_music_to_story(video_path="story.mp4", style="hotel")

# Avec profil
auto_apply_music_to_story(video_path="story.mp4", style="hotel", client_id="palace_ritz")
```

### Graceful Fallbacks

Si un profil n'existe pas ou est incomplet:

- **Slogan manquant**: Utilise "Votre Excellence au Quotidien"
- **Hooks favoris vides**: Utilise 100% IA
- **Hashtags favoris vides**: Utilise 100% IA
- **Mode invalide**: Utilise "auto" par défaut
- **Musique sans profil**: Utilise sélection IA standard

### Gestion des erreurs

```python
try:
    profile = load_client_profile("unknown_client")
    # Profil par défaut retourné, pas d'exception
except Exception as e:
    # Gérer erreur système (permissions, etc.)
    pass
```

---

## 🧪 Tests et validation

### Tester un profil

```bash
python config_client_profile.py
# Menu → 6. Valider un profil
```

### Test programmatique

```python
from client_profiles import validate_profile

profile = load_client_profile("palace_ritz")
is_valid, errors = validate_profile(profile)

if not is_valid:
    print("Erreurs détectées:")
    for error in errors:
        print(f"  - {error}")
```

### Test d'intégration complète

```python
# test_integration_profile.py
from client_profiles import *
from music_ai import *

def test_complete_workflow():
    client_id = "test_palace"
    
    # 1. Créer profil
    profile = {
        "client_id": client_id,
        "business_type": "palace",
        "slogan": "Test Excellence",
        "favorite_hooks": ["Hook 1", "Hook 2"],
        "favorite_hashtags": ["#Test1", "#Test2"],
        "hooks_mode": "mix",
        "hashtags_mode": "mix",
        "music_preferences": {
            "preferred_styles": ["classical"],
            "forbidden_styles": ["trap"],
            "intensity": "medium"
        }
    }
    
    assert save_client_profile(profile), "Erreur save"
    
    # 2. Charger profil
    loaded = load_client_profile(client_id)
    assert loaded["client_id"] == client_id, "Erreur load"
    
    # 3. Merger hooks
    ai_hooks = ["AI Hook 1", "AI Hook 2", "AI Hook 3"]
    merged = merge_hooks_with_profile(client_id, ai_hooks, max_hooks=5)
    assert len(merged) == 4, "Erreur merge hooks"  # 2 favoris + 2 IA (max 5)
    
    # 4. Merger hashtags
    ai_tags = ["tag1", "tag2", "tag3"]
    merged_tags = merge_hashtags_with_profile(client_id, ai_tags, max_hashtags=5)
    assert len(merged_tags) == 5, "Erreur merge hashtags"
    
    # 5. Slogan
    caption = "Test caption"
    final = inject_slogan_into_caption(caption, client_id)
    assert "Test Excellence" in final, "Erreur slogan"
    
    # 6. Nettoyer
    assert delete_client_profile(client_id), "Erreur delete"
    
    print("✓ Test d'intégration réussi!")

if __name__ == "__main__":
    test_complete_workflow()
```

---

## 📊 Statistiques et monitoring

### Voir les profils actifs

```python
from client_profiles import list_all_clients

clients = list_all_clients()
print(f"Nombre de profils: {len(clients)}")
for client_id in clients:
    profile = load_client_profile(client_id)
    print(f"  - {client_id} ({profile['business_type']})")
```

### Analyser les préférences

```python
from collections import Counter

all_preferred_styles = []
for client_id in list_all_clients():
    prefs = get_music_preferences(client_id)
    all_preferred_styles.extend(prefs.get("preferred_styles", []))

style_counts = Counter(all_preferred_styles)
print("Styles les plus demandés:")
for style, count in style_counts.most_common(5):
    print(f"  {style}: {count}")
```

---

## 🚨 Troubleshooting

### Profil non trouvé

**Symptôme**: `print(f"⚠ Profil non trouvé: {client_id}")`

**Solution**: 
- Vérifier l'orthographe du client_id
- Lister les profils disponibles: `list_all_clients()`
- Créer le profil si besoin: `config_client_profile.py`

### Module client_profiles non disponible

**Symptôme**: `print(f"⚠ Module client_profiles non disponible")`

**Solution**:
- Vérifier que `client_profiles.py` est dans le même répertoire
- Vérifier les imports Python
- Le système fonctionne en mode fallback (sans profil)

### Erreur de validation

**Symptôme**: `validate_profile()` retourne `False` avec liste d'erreurs

**Solution**:
- Corriger les champs manquants ou invalides
- Utiliser le script interactif pour édition guidée
- Référence: structure du profil ci-dessus

### Musique non respectée

**Symptôme**: Styles interdits quand même utilisés

**Solution**:
- Vérifier que `client_id` est bien passé à la fonction
- Vérifier que le profil contient bien `forbidden_styles`
- Vérifier que les noms de styles correspondent aux fichiers musicaux

---

## 🎓 Best Practices

### 1. Nommage des client_id
- Utiliser snake_case: `palace_ritz`, `fitness_club_premium`
- Éviter espaces et caractères spéciaux
- Être cohérent avec le nom commercial

### 2. Configuration des modes
- **Nouveaux clients**: `auto` pour découvrir
- **Clients établis**: `mix` pour équilibre
- **Clients très spécifiques**: `manual_only` avec favoris validés

### 3. Hooks favoris
- 3-5 hooks testés et validés
- Éviter les hooks trop longs (>80 caractères)
- Varier les angles (produit, émotion, communauté)

### 4. Hashtags favoris
- 3-5 hashtags de marque (#NomEtablissement, #SlLogan)
- Éviter les hashtags génériques seuls (#love, #instagood)
- Vérifier la disponibilité sur Instagram

### 5. Préférences musicales
- Preferred: 3-5 styles alignés avec l'identité de marque
- Forbidden: Styles vraiment incompatibles (pas juste "moins bien")
- Tester l'intensité avant validation finale

### 6. Maintenance des profils
- Réviser les profils tous les 3-6 mois
- Mettre à jour les favoris avec les meilleures performances
- Archiver les profils inactifs

---

## 📞 Support

Pour toute question ou problème:

1. Consulter cette documentation
2. Tester avec `config_client_profile.py` → Option 6 (Valider)
3. Vérifier les logs de sortie (messages ✓/✗/⚠)
4. Contacter le support technique

---

## 📝 Changelog

### Version 1.0 (2024)
- ✅ Système de profils client complet
- ✅ 16 types d'entreprises supportés
- ✅ 3 modes de génération (auto/mix/manual_only)
- ✅ Intégration musique intelligente
- ✅ Intégration hooks/hashtags
- ✅ Injection slogan automatique
- ✅ Script de configuration interactif
- ✅ Validation de profils
- ✅ Backward compatibility

---

**🎉 Système PROFILS CLIENT v1.0 - Documentation complète**
