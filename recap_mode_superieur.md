# Récapitulatif des fonctionnalités du MODE SUPÉRIEUR

| Clé / Fonctionnalité                | Type         | Valeur par défaut | Limites / Choix / Description                                 | Fichier source                        |
|-------------------------------------|--------------|-------------------|----------------------------------------------------------------|---------------------------------------|
| install_for_superieur_mode          | function     | -                 | Installe les packages premium requis pour Mode Supérieur       | core/premium_installer.py             |
| PREMIUM_PACKAGES (filtrés)          | list         | -                 | MoviePy, SciPy, Pillow (obligatoires pour SUPERIEUR/BOTH)      | core/premium_installer.py             |
| activate_superieur_mode             | function     | -                 | Désactive tous les modules premium (Mode Supérieur)            | prestige_auto_enable.py, script.py     |
| HORIZON_CORRECTION_AVAILABLE        | bool         | False             | Correction automatique d’horizon vidéo (si module dispo)       | script.py, modules.horizon_correction  |
| HORIZON_CORRECTION_IMAGE_AVAILABLE  | bool         | False             | Correction horizon photos (si module dispo)                    | script.py, core.ai_auto_enhance       |
| USER_ADAPTIVE_AVAILABLE             | bool         | False             | IA adaptative client (si module dispo)                         | script.py, modules.user_adaptive_ai    |
| SMART_CONTEXT_AVAILABLE             | bool         | False             | Détection contexte métier (si module dispo)                    | script.py, modules.smart_context_ai    |
| seuil_ia                            | int          | 50                | 0-100 (modifiable utilisateur, défaut 50)                      | script.py                             |
| VALID_MODES                         | list         | [Lite, Supérieur, Prestige, Superior] | Modes autorisés (Superior = alias Supérieur) | core/mode_preferences.py               |
| DEFAULT_MODE                        | str          | Prestige          | Mode par défaut                                                | core/mode_preferences.py               |
| normalize_mode                      | function     | -                 | Convertit "Superior" en "Supérieur"                            | core/mode_preferences.py               |
| get_mode / set_mode                 | function     | -                 | Récupère / définit le mode pour une machine                    | core/mode_preferences.py               |
| Désactivation modules premium       | action       | -                 | Automatique à l’activation du mode Supérieur                   | script.py, prestige_auto_enable.py     |
| Correction horizon vidéo            | action       | -                 | Automatique si HORIZON_CORRECTION_AVAILABLE                    | script.py, modules.horizon_correction  |
| Correction horizon photo            | action       | -                 | Automatique si HORIZON_CORRECTION_IMAGE_AVAILABLE              | script.py, core.ai_auto_enhance       |
| IA adaptative client                | action       | -                 | Automatique si USER_ADAPTIVE_AVAILABLE                         | script.py, modules.user_adaptive_ai    |
| Détection contexte métier           | action       | -                 | Automatique si SMART_CONTEXT_AVAILABLE                         | script.py, modules.smart_context_ai    |

**Remarques :**
- Les modules/fonctionnalités marqués "si module dispo" sont optionnels et activés dynamiquement selon l’environnement.
- Les packages premium obligatoires pour le mode Supérieur sont MoviePy, SciPy, Pillow (voir filtre dans PREMIUM_PACKAGES).
- Aucune modification du mode Prestige n’est incluse ici (conformément à la consigne).

---

*Généré automatiquement le 30/12/2025 à partir du code source, sans invention ni extrapolation.*
