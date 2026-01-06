# Rapport d'alignement UI Mode Supérieur

## Fichiers Python modifiés
- `admin_server.py` (racine du projet)

## Endpoints ajoutés
- `POST /api/ui/start-superieur-flow`

## Fonctions du script réutilisées
- `run_startup_check()`
- `initialize_universal_language()` (via injection paramètre)
- `normaliser_nom()`
- `activate_superieur_mode(silent=True)`

## Description du flux complet "Mode Supérieur UI"
1. **Clic bouton "Mode Supérieur" (UI page d'accueil Universal Pro)**
2. **UI** : Affiche panneau/flux guidé :
   - Étape 1 : choix de la langue (liste alignée sur le script)
   - Étape 2 : champ "Nom du client"
3. **UI** : Envoie un POST vers `/api/ui/start-superieur-flow` avec :
   - `language` = valeur choisie
   - `client_name` = texte saisi
4. **Backend** :
   - Appelle `run_startup_check()` (vérification système)
   - Initialise la langue via `initialize_universal_language(language)`
   - Normalise le nom client via `normaliser_nom(client_name)`
   - Crée l'arborescence client (dossiers : temp, exports, images, vidéos, rejets, accepter) **identique au script**
   - Active le mode Supérieur via `activate_superieur_mode(silent=True)`
   - Retourne à l'UI :
     - `project_id` (nom client normalisé)
     - `client_path` (chemin du dossier client)
     - `language` (langue retenue)
     - `mode: "superior"`
     - chemins des dossiers créés
5. **UI** : Affiche à l'utilisateur :
   - Nom client normalisé
   - Chemin du dossier client
   - Chemin du dossier TEMP pour déposer les fichiers
   - Confirmation que la pipeline utilisera strictement cette arborescence

---

**Aucune logique métier modifiée, aucune duplication, aucune régression.**
**Le flux UI Mode Supérieur est strictement aligné sur le comportement du script principal lancé en terminal.**
