# Mode Supérieur – Référence Officielle Universal

## 1. Rôle du mode
- **Objectif :** Traitement automatique haut niveau, rapide et fiable, pour la production d’images de qualité professionnelle avec un workflow simplifié.
- **À qui il s’adresse :** Agences, indépendants, créateurs de contenu, photographes professionnels recherchant efficacité et rapidité sans options avancées.
- **Différence avec le Mode Prestige :** Le Mode Supérieur privilégie la rapidité et la simplicité, sans activer les modules premium avancés (drone, HDR, 8K…).

## 2. Entrées et prérequis
- **Types de données utilisées :** Images (JPEG, PNG, etc.)
- **Où se trouvent les fichiers :** Dossier client (`C:\clients\<client>\images`), fichiers uploadés via l’UI ou API.
- **Préconditions techniques :** Système Universal démarré, AI Fortress opérationnel si activé, configuration client chargée, licence active.
- **Contraintes :** Pas de traitement vidéo, pas de modules premium.

## 3. Pipeline officielle (ordre strict)
1. Vérification système (`run_startup_check`)
2. Initialisation langue (`initialize_universal_language`)
3. Normalisation nom client (`normaliser_nom`)
4. Création arborescence projet (dossiers temp, exports, images, etc.)
5. Activation du mode (`activate_superieur_mode`)
6. Upload et stockage image (API/Interface)
7. Lecture directive IA (optionnelle, `precompose.py`)
   - Si directive présente : précomposition IA, image générée dans `WORK/_precomposed/`
   - Sinon : pipeline inchangé
8. Traitement image principal (`process_image_superior`)
   - Micro-contraste
   - Denoising
   - Color grading neutre
   - Vignettage subtil
   - Export final

## 4. Options du mode
| Nom interne   | Rôle                                 | Valeurs possibles / défaut |
|---------------|--------------------------------------|----------------------------|
| `preset`      | Profil de traitement                 | "clean" (défaut), autres selon `superior_presets.json` |
| `intensity`   | Force micro-contraste                | float, défaut 0.7          |
| `contrast`    | Contraste global                     | float, défaut 1.12         |
| `denoise`     | Denoising (réduction bruit)          | int, défaut 7              |
| `vignette`    | Force du vignettage                  | float, défaut 0.12         |
| `category`    | Catégorie IA (précompose)            | "default" (optionnel)      |
| `network`     | Réseau IA (précompose)               | "default" (optionnel)      |
| **Directives IA** | Précomposition IA optionnelle     | Fichier texte, global ou par image |

## 5. Modules utilisés
- **Modules activés :**
  - `modules/superior/superior.py` (pipeline principal)
  - `precompose.py` (si directive IA)
  - `script.py` (helpers, activation mode)
  - Dépendances : OpenCV, PIL, JSON
- **Modules non utilisés / mis en veille :**
  - Modules Premium/Prestige (HDR, 8K, DroneLike, cartographie, etc.)
  - Modules vidéo avancés (MoviePy, etc.)

## 6. Gestion de la performance
- Pipeline optimisée pour la rapidité et la fiabilité.
- Aucun module premium activé.
- Consommation mémoire et CPU réduite.

## 7. Comportement UI attendu
- Bouton “Mode Supérieur” à droite (action principale).
- Panneau de gauche : options spécifiques au mode (langue, nom client, directives IA).
- Clic sur le bouton : appel au contrôleur, lancement du script depuis le début, application des options sélectionnées.
- Différence visuelle : interface épurée, feedback rapide.
- Différence sonore : son d’activation simple.

## 8. Limitations / ce que le mode ne fait pas
- Pas de traitement vidéo, pas de drone virtuel, pas de HDR, pas de 8K, pas de cartographie avancée, pas d’options premium.
- Ne pas utiliser pour des besoins de rendu ultra-haute qualité ou d’effets cinématiques avancés.

## 9. Phrase de description commerciale
> Le Mode Supérieur Universal offre un traitement d’image professionnel, rapide et fiable, idéal pour les créateurs exigeant efficacité et simplicité sans compromis sur la qualité.
