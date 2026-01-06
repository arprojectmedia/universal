# Universal Pro – Cartographie du projet

## Structure principale

- **admin_server.py** : Backend principal FastAPI/Uvicorn, endpoints API, gestion des modules et de la sécurité.
- **client_dashboard/** : Frontend client, pages HTML, JS, i18n, sélecteur de langue, assets visuels.
- **universal/** : Modules cœur Universal Pro, logique métier, extensions avancées (Prestige, Superior).
- **modules/** : Modules complémentaires (Candlelight, DroneLike, SmartContextAI, etc.), activables selon le mode/licence.
- **assets/** : Ressources statiques (images, icônes, musiques, etc.), utilisées par le client et certains modules.
- **translations/** : Fichiers JSON de langues (fr, en, ru, zh), utilisés pour l’i18n côté client.
- **docs/** : Documentation technique et fonctionnelle du projet Universal Pro.
- **core/** : Fonctions avancées, gestion des devices, automatisation, performance, etc.
- **Prestige/** : Sources et scripts spécifiques au mode Prestige.
- **data/**, **exports/**, **output/** : Données utilisateurs, exports, fichiers générés.

## Rôles des dossiers principaux

- **admin_server.py** : Serveur backend, API, gestion des endpoints et sécurité.
- **client_dashboard/** : Interface utilisateur, pages, scripts JS, gestion de l’i18n et des interactions.
- **universal/** : Logique métier Universal Pro, modules cœur, extensions modes avancés.
- **modules/** : Modules complémentaires, activables selon licence/mode.
- **assets/** : Ressources statiques pour le frontend et les modules.
- **translations/** : Dictionnaires de langues pour l’internationalisation.
- **core/** : Fonctions avancées, automatisation, gestion des devices.
- **Prestige/** : Scripts et sources pour le mode Prestige.
- **docs/** : Documentation du projet.
