# 🚁 GUIDE DRONISTE - MODE PRESTIGE

## 🎯 Démarrage Rapide

### 1. Lancer le script
```bash
python script.py
```

### 2. Choisir le mode PRESTIGE
```
Choisissez le mode : [1] Supérieur / [2] Prestige : 2
```

### 3. Entrer l'adresse du client
```
Adresse complète du client : Tour Eiffel, Paris, France
```

---

## 📦 Fichiers générés

Après exécution, vous trouverez dans `exports/` :

### 📹 Vidéos de référence
```
exports/drone_virtuel_prestige/
├── [Client]_Survol_Panoramique_[GPS].mp4      (15s, 80m, 5m/s)
├── [Client]_Approche_Cinematique_[GPS].mp4    (12s, 120m, 8m/s)
├── [Client]_Vue_Aerienne_Statique_[GPS].mp4   (10s, 100m, 0m/s)
└── [Client]_Survol_Rapide_[GPS].mp4           (8s, 60m, 15m/s)
```

### 📄 Plan de vol
```
exports/drone/
├── drone_plan_prestige.json    → Pour logiciels de planification
└── drone_plan_prestige.txt     → Pour lecture humaine
```

---

## 📖 Lire le plan de vol

### Format JSON (programmation drone)
```json
{
  "segments": [
    {
      "segment_id": 1,
      "name": "Survol_Panoramique",
      "gps": {
        "latitude": 48.858370,
        "longitude": 2.294481
      },
      "altitude_meters": 80.0,
      "duration_seconds": 15.0,
      "speed_ms": 5.0,
      "trajectory_type": "orbit"
    }
  ]
}
```

### Format TXT (instructions)
```
PLAN 1: Survol_Panoramique
--------------------------------------------------------------------------------

PARAMÈTRES DE VOL:
  • Latitude:  48.858370°
  • Longitude: 2.294481°
  • Altitude:  80 mètres
  • Durée:     15 secondes
  • Vitesse:   5.0 m/s
  • Type:      orbit

INSTRUCTIONS DRONISTE:
  1. Positionner le drone au point GPS indiqué
  2. Monter à l'altitude de 80m
  3. Effectuer une rotation circulaire autour du point
  4. Vitesse de rotation: 5.0 m/s
  5. Durée totale: 15 secondes
  6. Caméra orientée vers le centre (gimbal auto)
```

---

## 🎬 Types de plans disponibles

### 1. Survol Panoramique (orbit)
- **Durée :** 15 secondes
- **Altitude :** 80 mètres
- **Vitesse :** 5 m/s
- **Mouvement :** Rotation circulaire autour du point
- **Caméra :** Orientée vers le centre
- **Usage :** Vue d'ensemble, présentation lieu

### 2. Approche Cinématique (approach)
- **Durée :** 12 secondes
- **Altitude :** 120 mètres
- **Vitesse :** 8 m/s
- **Mouvement :** Avancée progressive vers le point
- **Caméra :** Orientée vers l'avant
- **Usage :** Mise en contexte, arrivée sur lieu

### 3. Vue Aérienne Statique (static)
- **Durée :** 10 secondes
- **Altitude :** 100 mètres
- **Vitesse :** 0 m/s (hover)
- **Mouvement :** Position stationnaire
- **Caméra :** Orientée vers le sol (45°)
- **Usage :** Plan fixe, détails, photo aérienne

### 4. Survol Rapide (flyby)
- **Durée :** 8 secondes
- **Altitude :** 60 mètres
- **Vitesse :** 15 m/s (mode sport)
- **Mouvement :** Passage latéral rapide
- **Caméra :** Perpendiculaire à la trajectoire
- **Usage :** Plan dynamique, effet cinéma

---

## 🛠️ Workflow sur le terrain

### Préparation (à domicile)
1. ✅ Lancer le script MODE PRESTIGE
2. ✅ Entrer l'adresse client
3. ✅ Consulter les 4 vidéos de référence
4. ✅ Lire le plan de vol TXT
5. ✅ Vérifier les coordonnées GPS
6. ✅ Estimer l'autonomie batterie nécessaire

### Sur le terrain
1. ✅ Ouvrir `drone_plan_prestige.txt` sur smartphone/tablette
2. ✅ Programmer le drone avec GPS du PLAN 1
3. ✅ Exécuter le vol selon les instructions
4. ✅ Comparer avec la vidéo de référence
5. ✅ Répéter pour PLAN 2, 3, 4
6. ✅ Vérifier la qualité des prises

### Post-production
1. ✅ Transférer les fichiers drone vers PC
2. ✅ Comparer avec les vidéos virtuelles
3. ✅ Sélectionner les meilleures prises
4. ✅ Éditer si nécessaire
5. ✅ Livrer au client

---

## 📍 Programmer votre drone

### DJI Drones (Mavic, Phantom, etc.)
1. Ouvrir **DJI Fly** ou **DJI GO 4**
2. Mode **Waypoint** ou **Mission**
3. Copier GPS depuis `drone_plan_prestige.json`
4. Entrer altitude et vitesse
5. Sauvegarder et exécuter

### Autres drones (Parrot, Autel, etc.)
1. Ouvrir l'application constructeur
2. Mode **Plan de vol** ou **Autonomous**
3. Importer JSON si compatible
4. Ou entrer manuellement GPS/altitude/vitesse
5. Lancer le vol autonome

### Pilotage manuel
1. Utiliser `drone_plan_prestige.txt` comme guide
2. Programmer GPS dans le GPS du drone
3. Monter à l'altitude indiquée
4. Suivre les instructions de mouvement
5. Chronométrer la durée

---

## ⚠️ Checklist sécurité

Avant chaque vol, vérifier :
- [ ] Batterie drone chargée (>80%)
- [ ] Conditions météo (vent <30 km/h)
- [ ] Zone autorisée (pas de no-fly zone)
- [ ] Visibilité > 500m
- [ ] Pas d'obstacles autour du point GPS
- [ ] Altitude légale respectée (max 120m en France)
- [ ] Assurance drone valide
- [ ] Déclaration DGAC à jour

---

## 💡 Conseils Pro

### Optimisation des prises
- 🌅 **Heure dorée** : 1h après lever/avant coucher du soleil
- ☀️ **Soleil dans le dos** : Meilleure exposition
- 🌬️ **Vent faible** : Matin ou soir (< 20 km/h)
- 📷 **Réglages caméra** : 4K 30fps, ISO auto, ND filter si soleil fort

### Économie batterie
- Plan STATIC = moins énergivore (10s)
- Plan FLYBY = plus énergivore (vitesse 15 m/s)
- Prévoir 1 batterie = 2-3 plans complets
- Toujours avoir 1 batterie de secours

### Qualité vidéo
- Activer **D-Cinelike** ou **D-Log** (si disponible)
- **Gimbal smooth** : Paramètres doux pour mouvements fluides
- **Éviter jerky movements** : Suivre exactement les vitesses du plan
- **Post-stabilisation** : Toujours possible en montage

---

## 🔄 Modifier le plan de vol

Si besoin d'ajuster les paramètres :

### Changements mineurs (sur terrain)
- Altitude : ±10m selon obstacles
- Vitesse : ±2 m/s selon vent
- Durée : ±2s selon cadrage

### Changements majeurs (relancer script)
- Nouveau GPS : Entrer nouvelle adresse
- Nouvelles trajectoires : Modifier `trajectoires_presets` dans script
- Plus de plans : Ajouter segments dans la liste

---

## 📞 Support

### Problèmes courants

**GPS non trouvé**
- Vérifier l'orthographe de l'adresse
- Essayer format : "Rue, Ville, Pays"
- Utiliser nom de lieu connu (monument, place)

**Vidéos de référence différentes de la réalité**
- Normal : Vidéos = simulation virtuelle
- But : Avoir une idée de composition et trajectoire
- Sur terrain : Adapter selon obstacles réels

**Drone n'atteint pas l'altitude**
- Vérifier restrictions aériennes locales
- Ajuster altitude dans plan de vol
- Respecter max légal (120m France)

---

## 🎓 Formation recommandée

Pour utiliser au mieux le MODE PRESTIGE :
1. ✅ **Brevet théorique drone** (obligatoire)
2. ✅ **Formation pratique** vol GPS/waypoint
3. ✅ **Connaissance logiciels** DJI Fly, Litchi, etc.
4. ✅ **Bases montage vidéo** (DaVinci, Premiere)

---

## 📊 Exemples de missions

### Mission 1 : Immobilier résidentiel
- **Plans utilisés :** Static + Panoramique
- **Durée :** 25s total
- **Batterie :** 1 seule suffisante
- **Difficulté :** ★☆☆☆☆

### Mission 2 : Événement sportif
- **Plans utilisés :** Flyby + Approach
- **Durée :** 20s total
- **Batterie :** 1 seule suffisante
- **Difficulté :** ★★★☆☆

### Mission 3 : Film promotionnel
- **Plans utilisés :** Tous les 4
- **Durée :** 45s total
- **Batterie :** 2 nécessaires
- **Difficulté :** ★★★★☆

---

## ✅ Checklist complète mission

### Avant départ (domicile)
- [ ] Générer plan de vol MODE PRESTIGE
- [ ] Visionner les 4 vidéos de référence
- [ ] Lire plan TXT complet
- [ ] Noter GPS sur papier/tablette
- [ ] Vérifier météo du jour
- [ ] Charger toutes les batteries

### Sur place (setup)
- [ ] Identifier point GPS sur terrain
- [ ] Vérifier espace dégagé
- [ ] Monter le drone
- [ ] Calibrer boussole/IMU si besoin
- [ ] Programmer premier waypoint

### Pendant vol
- [ ] Suivre plan à la lettre
- [ ] Chronométrer chaque plan
- [ ] Vérifier cadrage en temps réel
- [ ] Ajuster si obstacle imprévu
- [ ] Surveiller batterie

### Après vol
- [ ] Visionner rushes sur smartphone
- [ ] Refaire plans ratés si nécessaire
- [ ] Noter problèmes rencontrés
- [ ] Ranger matériel
- [ ] Mettre cartes SD en sécurité

---

## 🚀 MODE PRESTIGE = TRAVAIL DEPUIS DOMICILE

**Vous ne vous déplacez plus "à l'aveugle" !**

✅ Plan de vol préparé avant départ  
✅ GPS exacts programmés à l'avance  
✅ Durée de mission estimée précisément  
✅ Autonomie batterie calculée  
✅ Vidéos de référence pour validation  

**= Gain de temps + Professionnalisme + Sécurité**

---

**Bon vol ! 🚁✨**
