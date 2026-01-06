# 🚀 QUICKSTART - INSTALLATION UNIVERSAL CLIENT

Guide rapide pour installer et préparer l'environnement Universal (Mode Prestige & Mode Supérieur).

---

## ✅ Prérequis

Avant de lancer l'installateur, assurez-vous d'avoir :

1. **Python 3.10+** installé (recommandé : Python 3.12)
2. **pip** (gestionnaire de paquets Python)
3. **FFmpeg** installé et dans le PATH (recommandé pour export vidéo)
4. **Connexion internet** pour télécharger les dépendances

---

## 📦 Installation en 3 étapes

### 1. Lancer l'installateur

Ouvrez un terminal dans le dossier du projet et exécutez :

```bash
python setup_universal_client.py
```

### 2. Suivre les instructions

L'installateur va :

- ✅ Vérifier votre environnement (Python, OS, pip)
- ✅ Détecter les dépendances manquantes
- ✅ Proposer 3 options d'installation :
  - **Option 1** : Installation complète (core + extra) - Recommandé
  - **Option 2** : Installation minimale (core seulement)
  - **Option 3** : Annuler

### 3. Validation automatique

Une fois l'installation terminée, l'installateur :

- ✅ Valide automatiquement tous les modules
- ✅ Affiche un résumé détaillé
- ✅ Fournit les instructions de lancement

---

## 🎯 Options d'installation

### Option 1 : Installation complète (Recommandé)

Installe **toutes** les dépendances (core + extra) :

- Mode Prestige (drone virtuel 4K/8K)
- Mode Supérieur (stories IA avec musique)
- Tous les effets cinématiques (Gyro, LUT, DOF, Motion Blur, etc.)
- Fonctionnalités premium (AI Auto-Enhance, Smart Preview, etc.)

**Paquets installés :** ~25 bibliothèques core + ~5 extra

### Option 2 : Installation minimale

Installe **uniquement** les dépendances core :

- Fonctionnalités de base (Mode Prestige + Mode Supérieur)
- Effets cinématiques standard
- Pas de fonctionnalités premium avancées

**Paquets installés :** ~25 bibliothèques core

---

## 🔧 Dépendances installées

### Dépendances CORE (obligatoires)

Fichier : `requirements_core.txt`

- **Environnement** : python-dotenv, requests
- **Image** : Pillow, opencv-python
- **Vidéo** : moviepy, ffmpeg-python
- **Calcul** : numpy, scipy
- **Cartographie** : geopy, osmnx, networkx, shapely
- **3D** : pyvista, vtk
- **IA** : openai, langdetect, deep-translator
- **Audio** : pydub
- **Système** : psutil, simplejson

### Dépendances EXTRA (optionnelles)

Fichier : `requirements_extra.txt`

- **Visualisation** : matplotlib
- **Analyse** : scikit-image
- **Optimisation** : joblib, tqdm
- **Développement** : pytest, black, flake8

---

## 🚀 Lancer Universal

Une fois l'installation terminée, vous avez 2 options :

### Lancement sécurisé (Recommandé)

```bash
python launch_universal_secure.py
```

**Avantages :**
- Validation complète au démarrage (System Check, Auto-Loader, Validators)
- Détection des modules actifs/manquants
- Rapport détaillé avant lancement
- Garantit stabilité maximale

### Lancement rapide (Développeur)

```bash
python script.py
```

**Avantages :**
- Démarrage immédiat
- Validation rapide au démarrage
- Idéal pour développement/tests

---

## 📋 Vérifier l'installation

### Consulter les logs

Tous les événements d'installation sont enregistrés dans :

```
logs/install_log.txt
```

### Relancer l'installateur

Si des erreurs surviennent, corrigez les problèmes et relancez :

```bash
python setup_universal_client.py
```

### Validation manuelle

Pour tester uniquement la validation (sans installation) :

```bash
python system_check.py
```

---

## ⚠️ Problèmes courants

### Erreur : "Python version insuffisante"

**Solution :** Installez Python 3.10+ ou Python 3.12 (recommandé)

```bash
# Télécharger depuis : https://www.python.org/downloads/
```

### Erreur : "pip n'est pas installé"

**Solution :** Réinstallez Python en cochant "Add Python to PATH" et "Install pip"

### Erreur : "FFmpeg non trouvé"

**Solution (Windows) :**

1. Téléchargez FFmpeg : https://ffmpeg.org/download.html
2. Extrayez dans `C:\ffmpeg`
3. Ajoutez `C:\ffmpeg\bin` au PATH système

### Erreur : "Timeout lors de l'installation"

**Solution :** Relancez l'installateur. Certains paquets (pyvista, vtk) peuvent être longs à installer.

### Erreur : "Module X non trouvé" au lancement

**Solution :**

1. Relancez l'installateur avec Option 1 (installation complète)
2. Vérifiez les logs : `logs/install_log.txt`

---

## 🎓 Structure des fichiers

```
PyCharmMiscProject/
├── setup_universal_client.py     ← Installateur principal
├── requirements_core.txt          ← Dépendances obligatoires
├── requirements_extra.txt         ← Dépendances optionnelles
├── launch_universal_secure.py     ← Lancement sécurisé
├── script.py                      ← Lancement rapide
├── system_check.py                ← Validation système
├── module_auto_loader.py          ← Chargement automatique
├── prestige_validator.py          ← Validation Mode Prestige
├── superieur_validator.py         ← Validation Mode Supérieur
└── logs/
    └── install_log.txt            ← Logs d'installation
```

---

## 🌐 Compatibilité

- **Windows 10/11** : Support complet ✅
- **Linux (Ubuntu/Debian)** : Support expérimental ⚠️
- **macOS** : Support expérimental ⚠️

---

## 📞 Support

Pour toute question ou problème :

1. Consultez `logs/install_log.txt`
2. Relancez l'installateur
3. Contactez l'équipe AR-Project

---

## 🔄 Mise à jour

Pour mettre à jour Universal après installation :

```bash
# 1. Récupérer les dernières modifications
git pull

# 2. Relancer l'installateur
python setup_universal_client.py
```

---

## ✨ Prochaines étapes

Une fois Universal installé et validé :

1. **Mode Prestige** : Créez des vidéos drone 4K/8K avec effets cinématiques
2. **Mode Supérieur** : Générez des stories IA avec musique intelligente
3. **Profils clients** : Configurez vos clients avec `config_client_profile.py`
4. **Export 4K/8K** : Utilisez `video_export_4k.py` ou `export_8k_ai.py`

**Documentation complète :**
- `SECURISATION_COMPLETE.md` : Système de validation
- `INTEGRATION_HOOKS_HASHTAGS_SLOGAN.md` : Texte IA
- `GUIDE_PHASE10_RAPIDE.md` : Cartographie
- `GUIDE_PHASE11_CINEMATIC.md` : Effets cinématiques

---

**Version :** 1.0.0  
**Auteur :** AR-Project / Universal  
**Date :** 2025
