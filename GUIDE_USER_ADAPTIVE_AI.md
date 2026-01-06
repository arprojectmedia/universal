# 🎯 UserAdaptiveAI - Adaptation Intelligente Client

## 📋 Vue d'ensemble

**UserAdaptiveAI** est un module d'apprentissage automatique qui adapte UNIVERSAL au comportement de chaque client, comme un iPhone qui apprend vos habitudes.

### Principe "iPhone-like"
```
OBSERVER → APPRENDRE → RECOMMANDER
```

- **OBSERVER** : Collecte automatique des métadonnées (angles, scènes, lumière)
- **APPRENDRE** : Analyse des patterns comportementaux
- **RECOMMANDER** : Ajustement automatique des paramètres Mode Supérieur

---

## ✅ Caractéristiques

### Mode d'activation
- ✅ **MODE SUPÉRIEUR UNIQUEMENT** (photos + vidéos)
- ❌ **N'affecte PAS le Mode Prestige**
- ❌ **N'affecte PAS AI-Fortress**
- ❌ **N'affecte PAS le système de licence**

### Compatibilité
- ✅ Compatible avec tous les modules existants
- ✅ Désactivable via flag `USER_ADAPTIVE_AVAILABLE`
- ✅ Aucune dépendance externe
- ✅ Fonctionne avec `client_profiles.py`

---

## 🚀 Utilisation

### Automatique (intégré dans UNIVERSAL)

Dès qu'un client traite des médias en **MODE SUPÉRIEUR**, UserAdaptiveAI :

1. **Collecte automatiquement** :
   - Angle d'horizon détecté/corrigé
   - Type de scène (intérieur/extérieur)
   - Conditions de lumière (jour/nuit/golden hour)
   - Besoin de stabilisation
   - Score de netteté

2. **Analyse après 5+ médias** :
   - Angle moyen d'inclinaison
   - Fréquence de stabilisation nécessaire
   - Scènes les plus fréquentes
   - Conditions d'éclairage habituelles

3. **Adapte les paramètres** :
   - Seuil correction horizon personnalisé
   - Niveau de stabilisation optimisé
   - Boost lumière selon habitudes
   - Protection teintes peau si portraits
   - Boost netteté si contenu flou

### Exemple concret

**Client A - Palace avec golden hour fréquent :**
```python
# Après 10 vidéos analysées
{
    "average_horizon_tilt": 1.8°,
    "most_common_lighting": "golden_hour",
    "stabilization_frequency": 0.25  # 25% des vidéos
}

# Recommandations automatiques
{
    "horizon_aggressiveness": 1.8°,  # Plus tolérant
    "warm_glow": 1.15,               # Boost golden hour
    "stabilization_level": "low"     # Rarement nécessaire
}
```

**Client B - Fitness avec vidéos tremblantes :**
```python
# Après 15 vidéos analysées
{
    "average_horizon_tilt": 2.5°,
    "stabilization_frequency": 0.85  # 85% des vidéos
}

# Recommandations automatiques
{
    "horizon_aggressiveness": 2.5°,  # Plus agressif
    "stabilization_level": "high"    # Stabilisation forte
}
```

---

## 📊 Visualiser les données

### Console Python
```python
from modules.user_adaptive_ai import analyze_client_behavior

# Analyser un client
analysis = analyze_client_behavior("palace_ritz")

print(f"Médias traités: {analysis['history_count']}")
print(f"Statut: {analysis['learning_status']}")
print(f"Angle moyen: {analysis['patterns']['average_horizon_tilt']:.2f}°")
```

### Exporter un rapport
```python
from modules.user_adaptive_ai import export_client_report

# Générer rapport JSON complet
export_client_report("palace_ritz", "rapports/palace_ritz_2025.json")
```

### Statistiques tous clients
```python
from modules.user_adaptive_ai import get_all_clients_stats

stats = get_all_clients_stats()
for client in stats:
    print(f"{client['client_id']}: {client['history_count']} médias")
```

---

## 🔧 Configuration avancée

### Désactiver temporairement
Dans `script.py`, ligne ~133 :
```python
USER_ADAPTIVE_AVAILABLE = False  # Désactive UserAdaptiveAI
```

### Réinitialiser un client
```python
from modules.user_adaptive_ai import delete_client_adaptive_data

delete_client_adaptive_data("palace_ritz")  # Supprime historique
```

### Seuils d'apprentissage
Dans `modules/user_adaptive_ai.py` :
```python
MIN_SAMPLES_FOR_LEARNING = 5            # Minimum médias avant recommandations
HORIZON_SENSITIVITY_THRESHOLD = 0.8     # Angle min pour apprentissage (°)
STABILIZATION_THRESHOLD = 0.6           # 60% = stabilisation "high"
```

---

## 📁 Stockage

### Fichier de données
```
config/
└── user_adaptive_data.json
```

**Format JSON :**
```json
{
  "palace_ritz": {
    "client_id": "palace_ritz",
    "usage_history": [
      {
        "timestamp": "2025-11-23T14:30:00",
        "media_type": "video",
        "scene_detected": "exterior",
        "lighting": "golden_hour",
        "horizon_angle": 1.5,
        "horizon_corrected": true,
        "stabilization_needed": false
      }
    ],
    "learned_patterns": {
      "average_horizon_tilt": 1.8,
      "stabilization_frequency": 0.25,
      "most_common_scene": "exterior",
      "most_common_lighting": "golden_hour",
      "total_processed": 13
    }
  }
}
```

### Rapports exportés
```
config/
└── reports/
    ├── palace_ritz_adaptive_report.json
    └── fitness_club_adaptive_report.json
```

---

## 🎓 Statuts d'apprentissage

| Médias traités | Statut | Description |
|----------------|--------|-------------|
| 0-4 | `insufficient_data` | Pas assez de données, valeurs par défaut |
| 5-19 | `learning` | Apprentissage en cours, recommandations partielles |
| 20+ | `optimized` | Apprentissage optimisé, recommandations complètes |

---

## 📈 Paramètres adaptatifs

### Vidéos (optimiser_videos)
| Paramètre | Défaut | Adapté selon |
|-----------|--------|--------------|
| `horizon_aggressiveness` | 1.2° | Angle moyen détecté |
| `stabilization_level` | medium | Fréquence stabilisation |
| `warm_glow` | 1.0x | Fréquence golden hour |
| `low_light_boost` | 1.0x | Fréquence nuit |

### Images (optimiser_images)
| Paramètre | Défaut | Adapté selon |
|-----------|--------|--------------|
| `horizon_aggressiveness` | 1.2° | Angle moyen détecté |
| `sharpness_boost` | 1.0x | Netteté moyenne |
| `contrast_preference` | 1.0x | Type de scène |
| `skin_tone_protect` | False | Fréquence intérieurs |

---

## 🔍 Logs et débogage

### Logs automatiques
```
[UserAdaptiveAI] ✓ Paramètres adaptatifs chargés pour palace_ritz
[UserAdaptiveAI]   • Horizon aggressiveness: 1.8°
[UserAdaptiveAI]   • Stabilisation: medium
[UserAdaptiveAI]   • Warm glow: 1.15
```

### Tests manuels
```bash
# Exécuter suite de tests complète
python test_user_adaptive_integration.py
```

**Résultat attendu :**
```
✓ PASS - Tracking vidéos
✓ PASS - Tracking images
✓ PASS - Analyse comportement
✓ PASS - Recommandations adaptatives
✓ PASS - Stats et export
✓ PASS - Intégration script.py

RÉSULTAT: 6/6 tests réussis
✓ UserAdaptiveAI 100% OPÉRATIONNEL
```

---

## ⚠️ Limitations

1. **Apprentissage progressif** : Besoin de 5+ médias avant recommandations
2. **Heuristiques basiques** : Détection scène/lumière via nom de fichier (v1.0)
3. **Historique limité** : Max 100 médias par client (évite fichier volumineux)
4. **Pas de ML avancé** : Calculs statistiques simples (moyenne, fréquence)

---

## 🛠️ API Complète

### Tracking
```python
track_media_processing(client_id, media_data)
```
Enregistre traitement média dans historique client.

### Recommandations
```python
get_adaptive_settings(client_id, media_type="video")
```
Retourne paramètres adaptatifs recommandés.

### Analyse
```python
analyze_client_behavior(client_id)
```
Retourne analyse complète comportement client.

### Statistiques
```python
get_all_clients_stats()
```
Retourne statistiques de tous les clients.

### Export
```python
export_client_report(client_id, output_path=None)
```
Exporte rapport détaillé en JSON.

### Nettoyage
```python
delete_client_adaptive_data(client_id)
```
Supprime toutes données adaptatives d'un client.

---

## 📞 Support

### Problèmes courants

**Q : Pourquoi les recommandations sont-elles toujours par défaut ?**  
R : Il faut au moins 5 médias traités. Vérifier `analyze_client_behavior(client_id)`.

**Q : Comment désactiver UserAdaptiveAI ?**  
R : Mettre `USER_ADAPTIVE_AVAILABLE = False` dans `script.py`.

**Q : Les données sont-elles sécurisées ?**  
R : Oui, stockage local JSON. Compatible avec FortressPrivacyBridge pour chiffrement (future version).

**Q : Puis-je modifier les seuils ?**  
R : Oui, éditer `MIN_SAMPLES_FOR_LEARNING` et autres constantes dans `user_adaptive_ai.py`.

---

## 🎯 Prochaines versions (v2.0+)

- [ ] Détection scène/lumière via analyse image IA (pas heuristique)
- [ ] Intégration avec `client_profiles.py` (fusion données)
- [ ] Chiffrement via FortressPrivacyBridge
- [ ] Interface Dashboard pour visualiser patterns
- [ ] Export PDF rapports clients
- [ ] Machine Learning avancé (prédiction paramètres)

---

## ✅ Checklist déploiement

- [x] Module `user_adaptive_ai.py` créé (664 lignes)
- [x] Import dans `script.py` avec flag `USER_ADAPTIVE_AVAILABLE`
- [x] Intégration `optimiser_videos()` (tracking + recommandations)
- [x] Intégration `optimiser_images()` (tracking + recommandations)
- [x] Tests automatisés `test_user_adaptive_integration.py`
- [x] Dossier `config/reports/` créé
- [x] Documentation complète (ce fichier)
- [x] 6/6 tests réussis

---

**Version :** 1.0  
**Date :** 2025-11-23  
**Auteur :** Assistant  
**Compatibilité :** UNIVERSAL MODE SUPÉRIEUR (photos + vidéos)
