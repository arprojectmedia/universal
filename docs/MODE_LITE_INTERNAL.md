# ⚙️ Mode "lite" - Documentation Interne Admin

## Objectif
Le mode "lite" est un **fallback interne** pour anciennes licences Standard. Il **n'est PAS exposé** aux clients finaux.

## Comportement

### Côté CLIENT
❌ **Jamais visible** - Le client dashboard affiche uniquement:
- MODE SUPÉRIEUR
- MODE PRESTIGE

### Côté ADMIN
✅ **Visible** - L'admin panel montre 3 modes avec badge "Admin Only" sur "Standard"

### Côté BACKEND
✅ **Utilisé en interne** - Assignation automatique:
```python
# admin_server.py ligne 293
if client_type == "Premium":
    current_mode = "prestige"
elif client_type == "Pro":
    current_mode = "superior"
elif client_type == "Standard":  # Anciennes licences
    current_mode = "lite"
```

## Règles de Validation

```python
# core/mode_preferences.py validate_mode_for_license()

# Lite: Toutes licences (Standard/Pro/Premium)
# Superior: Pro ou Premium uniquement
# Prestige: Premium uniquement
```

## Activation Modules

### Mode "lite" (Superior en backend)
```python
# prestige_auto_enable.py disable_all_premium_modules()

# Désactive TOUS les 24 modules premium
for module in PREMIUM_MODULES:
    os.environ[module.env_var] = "0"

# Installe uniquement packages de base
install_for_superieur_mode()  # moviepy, scipy, Pillow
```

### Pourquoi conserver "lite" ?
1. **Rétrocompatibilité:** Anciennes licences Standard continuent de fonctionner
2. **Fallback gracieux:** Si licence corrompue, système reste utilisable
3. **Séparation admin/client:** Admin peut voir l'état réel, client voit interface simplifiée

## Migration Future (Optionnel)

Si décision de supprimer complètement "lite":

### Étape 1: Backend
```python
# admin_server.py ligne 293
# AVANT
if client_type == "Standard":
    current_mode = "lite"

# APRÈS
if client_type == "Standard":
    current_mode = "superior"  # Force Superior même pour Standard
```

### Étape 2: Mode Preferences
```python
# core/mode_preferences.py ligne 25
# AVANT
VALID_MODES = ["Lite", "Supérieur", "Prestige", "Superior"]

# APRÈS
VALID_MODES = ["Supérieur", "Prestige", "Superior"]
```

### Étape 3: Admin Templates
```html
<!-- templates/admin/modes.html ligne 34 -->
<!-- SUPPRIMER complètement la carte "Mode Standard" -->
```

### Impact Migration
- ⚠️ Licences Standard existantes passeront automatiquement en mode Superior
- ⚠️ Nécessite migration données: `mode_preferences.json` (lite → superior)
- ✅ Simplification code (moins de branches conditionnelles)
- ✅ Alignement total client/admin (2 modes partout)

## Décision Recommandée
**CONSERVER "lite" en interne** avec badge "Admin Only" dans l'UI admin.

**Raison:** Rétrocompatibilité sans complexité ajoutée. L'utilisateur final ne voit jamais "lite", objectif atteint.
