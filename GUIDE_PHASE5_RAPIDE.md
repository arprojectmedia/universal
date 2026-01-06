# 🎮 PHASE 5 - PILOTAGE INTERACTIF - GUIDE RAPIDE

## 🚀 Démarrage rapide

### 1. Lancer MODE PRESTIGE
```bash
python script.py
```

### 2. Configuration mission
```
Mode: PRESTIGE (option 2)
Lieu: château de ripaille
Scénario: vue aérienne
Style: orbit
```

### 3. **Choisir mode interactif**
```
CHOIX DU MODE D'EXÉCUTION

  1. Plan de vol automatique
  2. Pilotage interactif clavier  ← CHOISIR CETTE OPTION

Votre choix (1-2) [1]: 2
```

### 4. Piloter le drone
```
Position initiale affichée
↓
Tapez commandes clavier
↓
Frame PNG générée par commande
↓
Tapez 'x' pour quitter
```

---

## 🎮 Commandes essentielles

### Déplacements
```
z - Avancer
s - Reculer
q - Gauche
d - Droite
a - Monter
e - Descendre
```

### Caméra
```
j - Tourner gauche
l - Tourner droite
i - Incliner bas
k - Incliner haut
```

### Quitter
```
x - Sortir mode interactif
```

---

## 📁 Résultat

Frames PNG générées dans:
```
C:\clients\<client>\exports\drone_virtuel_prestige\interactive\
```

Chaque commande = 1 nouvelle frame PNG.

---

## 💡 Exemple session

```
Commande > z     (avancer 20m)
Commande > z     (encore 20m)
Commande > a     (monter 5m)
Commande > j     (tourner gauche 15°)
Commande > x     (quitter)

Résultat: 5 frames PNG générées
```

---

## 🔧 Personnalisation

Modifier dans `drone_interactive_pilot.py`:

```python
# Distances déplacement
MOVE_FORWARD_M = 20      # Modifier si trop/peu
MOVE_LATERAL_M = 15
MOVE_VERTICAL_M = 5

# Rotations caméra
YAW_ROTATION_DEG = 15    # Modifier si trop/peu
PITCH_ROTATION_DEG = 10
```

---

## ❓ Dépannage

### Pas de frames générées
**Cause:** PyVista non installé  
**Solution:** `pip install pyvista`

### Commande ignorée
**Cause:** Touche invalide  
**Solution:** Vérifier liste commandes (z/s/q/d/a/e/j/l/i/k/x)

### Impossible de quitter
**Cause:** Blocage boucle  
**Solution:** `Ctrl+C` (interception garantie)

---

## 📚 Documentation complète

Voir `PHASE5_INTERACTIVE_PILOT_COMPLETE.md` pour:
- Architecture technique détaillée
- Calculs conversions GPS
- Logs complets
- Cas d'usage professionnels

---

## ✅ Statut

**PHASE 5 - 100% OPÉRATIONNELLE**

Mode pilotage interactif clavier disponible dans MODE PRESTIGE.

---

**Questions?** Consultez `PHASE5_INTERACTIVE_PILOT_COMPLETE.md`
