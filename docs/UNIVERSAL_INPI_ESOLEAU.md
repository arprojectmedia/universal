# UNIVERSAL - Document de dépôt e-Soleau INPI

## INFORMATIONS GÉNÉRALES

**Titre du logiciel** : UNIVERSAL  
**Date de création** : 2025  
**Nature** : Logiciel informatique  
**Langage** : Python 3.x  
**Domaine** : Production automatisée de contenu vidéo professionnel  

---

## DESCRIPTION OFFICIELLE DU LOGICIEL

UNIVERSAL est un logiciel informatique destiné à la production automatisée de contenus vidéo professionnels pour les entreprises. Le logiciel analyse, traite et optimise des fichiers multimédias (images, vidéos) afin de générer des contenus adaptés aux réseaux sociaux et plateformes de diffusion.

### Objectifs du logiciel

Le logiciel a pour objectif de :

1. Automatiser la production de contenus vidéo de qualité professionnelle
2. Adapter automatiquement le contenu au type d'établissement client
3. Optimiser les médias pour les formats de diffusion (Instagram, TikTok, YouTube)
4. Générer automatiquement des éléments textuels adaptés (accroches, hashtags, légendes)
5. Sélectionner et appliquer une ambiance musicale appropriée
6. Assurer la sécurité et la confidentialité des données clients

---

## DOMAINE D'USAGE

Le logiciel est destiné aux professionnels de la communication, agences de marketing digital, et entreprises souhaitant produire du contenu vidéo pour leurs clients dans les secteurs suivants :

- Hôtellerie et hébergement (palaces, hôtels, resorts)
- Bien-être et santé (spas, centres de thalassothérapie)
- Restauration (restaurants gastronomiques, établissements commerciaux)
- Beauté et esthétique (salons de coiffure, instituts de beauté)
- Sport et fitness (salles de sport, clubs de fitness)
- Commerce de détail (boutiques, magasins spécialisés)
- Services spécialisés (tatouage, automobile, autres secteurs)

---

## ARCHITECTURE TECHNIQUE

### Structure modulaire

Le logiciel repose sur une architecture modulaire composée de modules indépendants et interopérables :

#### Module principal (script.py)
Pipeline central orchestrant l'ensemble du traitement des médias, depuis l'ingestion des fichiers sources jusqu'à l'export final.

#### Module de traitement d'images
Analyse qualitative des images (netteté, luminosité, orientation), normalisation automatique, recadrage adaptatif selon les formats de destination.

#### Module de traitement vidéo
Analyse qualitative des vidéos, détection de segments optimaux, extraction automatique, application de filtres et effets.

#### Module d'intelligence artificielle textuelle (text_ai.py, text_ai_integrator.py)
Génération automatique d'accroches marketing, hashtags ciblés et légendes personnalisées adaptées au secteur d'activité du client. Le module évite automatiquement les termes inappropriés selon le type d'établissement.

#### Module d'intelligence artificielle musicale (music_ai.py)
Sélection automatique d'une ambiance musicale adaptée au type d'établissement client. Le module détecte automatiquement le style (palace, spa, restaurant, salle de sport, etc.) et sélectionne une musique appropriée dans une bibliothèque de tags musicaux.

Styles supportés : elegant, zen, energetic, commercial, refined, upbeat, workout, rock, alternative, urban, modern, indie, ambient, relaxing, et autres.

#### Module de gestion des profils clients (client_profiles.py)
Stockage persistant des préférences clients : slogans personnalisés, accroches favorites, hashtags favoris, préférences musicales. Le module permet une personnalisation complète du contenu généré par établissement.

#### Module de sécurité avancée (secure_ai_fortress.py)
Chiffrement des données sensibles par algorithme AES-256, génération de tokens uniques par client (SHA256), coffre-fort numérique chiffré pour les configurations IA, mode de fonctionnement strict désactivant les logs personnels.

#### Module de gestion de la confidentialité (privacy_manager.py)
Anonymisation automatique des identifiants clients (SHA256), système de logs sécurisé avec filtrage automatique des données sensibles (emails, numéros de téléphone, clés API), nettoyage automatique des logs de services tiers, journal d'audit des accès.

#### Module pont de sécurité (fortress_privacy_bridge.py)
Intégration entre les modules de sécurité et de confidentialité, combinaison automatique anonymisation et chiffrement, synchronisation du mode strict entre les modules de sécurité.

#### Module multilingue (i18n_manager.py)
Support de quatre langues pour l'interface utilisateur : français, anglais, chinois, russe. Système de traduction avec fallback automatique, persistance des préférences linguistiques par client.

#### Module de protection des performances (performance_guard.py)
Analyse automatique des risques (mémoire, résolution vidéo, durée), désactivation automatique de modules à risque si nécessaire, recommandations adaptatives pour optimiser les performances.

#### Module d'activation automatique (prestige_auto_enable.py)
Activation ou désactivation automatique des modules selon le mode de prestation choisi, protection contre les erreurs d'exécution.

### Modes de fonctionnement

Le logiciel propose deux modes de fonctionnement distincts :

#### Mode SUPÉRIEUR
Mode optimisé pour la production rapide de stories pour réseaux sociaux (Instagram, TikTok). Format vertical 9:16, durée courte (15-30 secondes), traitement allégé, génération automatique de contenu textuel et musical, export optimisé pour publication immédiate.

Modules activés : traitement images/vidéos, intelligence artificielle textuelle, intelligence artificielle musicale, profils clients, sécurité, confidentialité, multilingue.

Modules désactivés : modules de rendu 3D avancé, effets cinématographiques complexes.

#### Mode PRESTIGE
Mode professionnel pour la production de vidéos haute résolution (4K/8K) de qualité cinématographique. Planification de missions drone virtuelles, rendu 3D photoréaliste, effets cinématographiques (profondeur de champ, flou de mouvement, grain de film), étalonnage colorimétrique professionnel, export haute résolution en codecs professionnels (H.265, ProRes).

Modules activés : tous les modules du mode SUPÉRIEUR plus les modules de rendu 3D, moteur de monde virtuel, intelligence artificielle de vision, moteur cinématique, effets visuels avancés (HDR, golden hour, LUT cinéma).

---

## FONCTIONNALITÉS PRINCIPALES

### Traitement automatisé
Le logiciel détecte automatiquement la qualité des médias sources, applique les corrections nécessaires, sélectionne les meilleurs segments, et génère le contenu final sans intervention manuelle.

### Adaptation intelligente
Le système détecte automatiquement le type d'établissement client et adapte tous les éléments (musique, texte, effets) en conséquence.

### Génération de contenu textuel
Production automatique d'accroches marketing, hashtags ciblés, légendes personnalisées, avec intégration du slogan client.

### Sélection musicale intelligente
Choix automatique d'une ambiance musicale appropriée selon le secteur d'activité, avec évitement automatique des styles inappropriés (exemple : évite le rap pour les palaces, évite la musique zen pour les salles de sport).

### Personnalisation par client
Chaque client dispose d'un profil persistant avec ses préférences (slogan, accroches favorites, hashtags favoris, préférences musicales). Le système peut fonctionner en mode automatique (100% intelligence artificielle), mode mixte (combinaison intelligence artificielle et favoris), ou mode manuel (favoris uniquement).

### Export multi-formats
Le logiciel exporte automatiquement les contenus aux formats optimaux pour chaque plateforme de destination (Instagram, TikTok, YouTube, etc.).

---

## SYSTÈME MULTILINGUE

Le logiciel intègre un système de traduction complet supportant quatre langues :

- Français (langue de base)
- Anglais (English)
- Chinois simplifié (中文)
- Russe (Русский)

Tous les messages système, prompts utilisateur, et logs sont traduits dans ces quatre langues. Le système inclut un mécanisme de fallback automatique vers le français si une traduction est manquante.

Les modules de sécurité (Secure AI Fortress, Privacy Manager, Fortress-Privacy Bridge) sont entièrement traduits et supportent les quatre langues.

---

## SÉCURITÉ ET CONFIDENTIALITÉ

### Chiffrement des données
Le logiciel utilise l'algorithme de chiffrement AES-256 pour sécuriser toutes les données sensibles (préférences clients, configurations, slogans, accroches).

### Anonymisation
Les identifiants clients sont anonymisés par algorithme de hachage SHA256 dans tous les logs et journaux d'audit.

### Mode strict
Le logiciel propose un mode strict optionnel qui désactive complètement l'enregistrement des données personnelles dans les logs.

### Coffre-fort numérique
Un système de coffre-fort chiffré stocke de manière sécurisée les slogans, accroches, hashtags et configurations IA de chaque client.

### Isolation des données
Chaque client dispose d'un dossier isolé avec ses propres exports, logs et préférences. Un système de token unique identifie chaque client de manière sécurisée.

### Filtrage automatique
Les logs système filtrent automatiquement les données sensibles (adresses email, numéros de téléphone, clés API) pour éviter toute fuite d'information.

---

## DÉPENDANCES LOGICIELLES

Le logiciel nécessite les bibliothèques tierces suivantes pour son fonctionnement :

### Traitement d'images et vidéos
- Pillow (bibliothèque de manipulation d'images Python)
- OpenCV (bibliothèque de vision par ordinateur)
- NumPy (calculs numériques et matrices)
- MoviePy (édition vidéo)
- FFmpeg (encodage vidéo, logiciel externe obligatoire)

### Intelligence artificielle
- MediaPipe (détection de poses et mains)
- OpenAI (API d'intelligence artificielle pour génération de texte)

### Traduction et langues
- deep-translator (traduction automatique)
- langdetect (détection de langue)

### Géolocalisation
- geopy (services de géocodage pour Mode PRESTIGE)

### Audio
- pydub (manipulation de fichiers audio)
- scipy (traitement du signal audio)

### Visualisation
- matplotlib (génération de graphiques)

### Rendu 3D (Mode PRESTIGE)
- PyVista (visualisation et rendu 3D)
- VTK (Visualization Toolkit)

### Configuration
- python-dotenv (gestion de fichiers de configuration)

---

## PROPRIÉTÉ INTELLECTUELLE

### Auteur
Le logiciel UNIVERSAL a été développé par le déposant.

### Code source
Le code source complet du logiciel est conservé par l'auteur et n'est pas diffusé publiquement. Seuls les exécutables et la documentation utilisateur sont mis à disposition des clients licenciés.

### Dépôt
Ce document constitue le dépôt officiel du logiciel UNIVERSAL auprès de l'INPI via l'enveloppe e-Soleau.

---

## UTILISATION PRÉVUE

Le logiciel est destiné à un usage professionnel dans le cadre de prestations de services de production de contenu vidéo. L'auteur se réserve le droit de commercialiser le logiciel sous forme de licence d'utilisation, d'abonnement, ou de prestation de service.

Le logiciel peut être utilisé :
- En mode licence (installation chez le client)
- En mode SaaS (Software as a Service, hébergé)
- En mode prestation de service (l'auteur exécute la production pour le client)

---

## CARACTÉRISTIQUES DISTINCTIVES

### Automatisation complète
Le logiciel ne nécessite aucune intervention manuelle pour la sélection de la musique, la génération des textes, ou l'optimisation des médias. Tous ces processus sont automatisés par intelligence artificielle.

### Adaptation intelligente au secteur
Le système détecte automatiquement le type d'établissement (palace, spa, restaurant, salle de sport, etc.) et adapte tous les éléments en conséquence, y compris l'évitement automatique de styles inappropriés.

### Double mode de fonctionnement
Le mode SUPÉRIEUR permet une production rapide de stories pour réseaux sociaux, tandis que le mode PRESTIGE génère des vidéos de qualité cinématographique avec rendu 3D photoréaliste.

### Sécurité intégrée
Le chiffrement AES-256, l'anonymisation SHA256, le coffre-fort numérique et le mode strict constituent un système de sécurité complet intégré au logiciel.

### Multilingue natif
Le support de quatre langues (français, anglais, chinois, russe) est intégré nativement dans tous les modules, y compris les modules de sécurité.

### Gestion multiclient
Le système gère plusieurs clients simultanément avec isolation complète des données, tokens uniques, et préférences individuelles persistantes.

---

## DÉCLARATION FINALE

Le soussigné déclare être l'auteur unique du logiciel UNIVERSAL décrit dans ce document. Le code source complet et la documentation technique sont conservés par l'auteur.

Ce dépôt e-Soleau constitue une preuve de création antérieure du logiciel UNIVERSAL à la date du dépôt auprès de l'INPI.

---

**Document officiel de dépôt INPI**  
**Enveloppe e-Soleau**  
**UNIVERSAL - Logiciel d'automatisation de contenu vidéo professionnel**  
**Version : 2.0 (2025)**
