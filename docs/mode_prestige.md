# Mode Prestige – Référence Officielle Universal

## 1. Rôle du mode
- **Objectif :** Studio drone virtuel dans le monde réel, permettant la création de missions de vol, la composition vidéo avancée et la génération IA sur des lieux réels partout dans le monde.
- **À qui il s’adresse :** Clients premium, agences haut de gamme, studios de production, dronistes, créateurs de contenu exigeant innovation et contrôle total sur la mission et le rendu vidéo.
- **Différence avec le Mode Supérieur :** Le Mode Prestige active tous les modules premium, dont le drone virtuel, la cartographie, le HDR, le 8K, etc. Il ne s’agit pas d’un simple traitement d’image, mais d’une orchestration complète de mission drone virtuelle et de composition vidéo IA.

## 2. Entrées et prérequis
- **INPUT principal (obligatoire) :**
  - Saisie d’un lieu n’importe où dans le monde (adresse, monument, ville-pays, ou coordonnées GPS + rayon)
- **Types de données utilisées :**
  - Données cartographiques, 3D, plans de vol, waypoints, paramètres de mission, options vidéo (4K/8K, LUTs, HDR, etc.)
- **Où se trouvent les fichiers :**
  - Dossier client complet, fichiers de mission, données de cartographie, profils premium.
- **Préconditions techniques :**
  - Licence Prestige active, modules premium installés, AI Fortress opérationnel, configuration avancée chargée, accès aux modules DroneLike.
- **Contraintes :**
  - Machine compatible, ressources suffisantes, dépendances premium installées.

## 3. Pipeline officielle (ordre strict)
1. **Saisie du lieu** (adresse/monument/coords GPS)
2. **Construction de la scène navigable** (cartographie/3D autour du lieu)
   - Fallback simulation plausible si données 3D indisponibles
3. **Paramétrage du vol par le droniste**
   - Type de plan (orbit, fly-through, reveal, top-down, etc.)
   - Altitude, vitesse, durée
   - Waypoints / trajectoire
   - Orientation caméra (pan/tilt/FOV)
   - IA propose/optimise la trajectoire, mais le droniste garde le contrôle
4. **Composition vidéo**
   - Choix des plans/séquences, ordre, montage
   - IA génère preview rapide + rendu final (4K/8K si option)
5. **Pipeline Prestige**
   - Stabilisation orientation drone
   - Smoothing trajectoire
   - Rendu séquence vidéo
   - Export vidéo final (multi-format)
   - Export rapport mission

## 4. Options du mode
| Nom interne   | Rôle                                 | Valeurs possibles / défaut |
|---------------|--------------------------------------|----------------------------|
| `location`    | Lieu de la mission                   | Adresse, monument, ville, GPS |
| `plan_type`   | Type de plan drone                   | orbit, fly-through, reveal, top-down, etc. |
| `altitude`    | Altitude de vol                      | mètre, plage définie       |
| `speed`       | Vitesse de vol                       | m/s, plage définie         |
| `duration`    | Durée de la séquence                 | secondes/minutes           |
| `waypoints`   | Points de passage                    | Liste de coordonnées       |
| `camera_orientation` | Orientation caméra              | pan, tilt, FOV             |
| `luts`        | LUTs cinématiques                    | Liste de LUTs disponibles  |
| `quality`     | Qualité export vidéo                 | 4K, 8K, HDR                |
| `hdr`         | HDR activé                           | True/False                 |
| `upscale`     | Upscaling IA                         | True/False                 |
| `soundtrack`  | Ajout musique premium                | True/False                 |
| `virtual_flight` | Simulation drone virtuel           | True/False                 |
| `mapping_data`| Données de cartographie              | Fichiers de plans, JSON, etc. |
| `candlelight` | Option d’ambiance                    | True/False (optionnelle)   |

## 5. Modules utilisés
- **Modules activés :**
  - `modules/prestige/prestige.py` (pipeline principal)
  - `drone_vision_ai.py` (effets drone, color grading, vignette)
  - `core/ai_auto_enhance.py` (améliorations IA premium)
  - `modules/drone_like/` (cartographie, navigation, simulation)
  - `drone_model_3d.py`, `drone_virtual_engine.py`, `drone_live_preview.py`
  - Modules HDR, upscaling, watermark, LUTs, musique premium, etc.
- **Modules non utilisés / mis en veille :**
  - Modules Mode Supérieur (pipeline simple)
  - Modules non premium (traitements standards)
  - Modules non utilisés pour la vidéo, la 3D ou la cartographie

## 6. Gestion de la performance
- Mise en veille automatique des modules non indispensables pour prioriser le drone virtuel et la cartographie.
- Allocation maximale des ressources aux modules premium.
- Logs détaillés sur l’activation/désactivation des modules.

## 7. Comportement UI attendu
- Bouton “Mode Prestige” à droite (action principale).
- Panneau de gauche : options avancées (lieu, mission, plans, LUTs, HDR, drone, cartographie…)
- Clic sur le bouton : appel au contrôleur, lancement du pipeline complet Prestige, application des options sélectionnées.
- Différence visuelle : interface premium, animations spécifiques, feedback détaillé.
- Différence sonore : son d’activation premium.

## 8. Limitations / ce que le mode ne fait pas
- Ne pas utiliser pour des traitements rapides ou standards (privilégier Mode Supérieur).
- Ne pas activer sur des machines non compatibles (dépendances premium requises).
- Ne pas utiliser sans licence Prestige valide.
- Ne pas activer les modules non nécessaires pour préserver la performance.
- Ne pas utiliser comme simple pipeline d’amélioration vidéo/image.

## 9. Phrase de description commerciale
> Le Mode Prestige Universal est le studio drone virtuel dans le monde réel : il permet de créer, paramétrer et composer des missions vidéo sur n’importe quel lieu, avec une orchestration IA et un rendu premium inégalé.
