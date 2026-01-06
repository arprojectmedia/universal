# 📦 GUIDE AUTO-INSTALLATION PACKAGES PREMIUM

**Phase P7.4 - Novembre 2025**

---

## 🎯 VUE D'ENSEMBLE

Universal intègre désormais un **système d'installation automatique** des packages Premium lors du basculement en Mode Supérieur ou Prestige. Plus besoin d'installer manuellement `torch`, `realesrgan`, `moviepy`, etc. - Universal s'occupe de tout !

---

## 🚀 FONCTIONNEMENT

### **Mode Client (défaut)**

Lors du choix du mode :

```
Choisissez le mode : [1] Supérieur / [2] Prestige : 2

═══════════════════════════════════════════════════════════════
📦 [AUTO-INSTALL] Vérification dépendances Premium...
═══════════════════════════════════════════════════════════════
[SCAN] 5 package(s) déjà installé(s)
[SCAN] 3 package(s) manquant(s)
───────────────────────────────────────────────────────────────

[INSTALL] Installation de 3 package(s)...
───────────────────────────────────────────────────────────────

[1/3] Installation de PyTorch...
        Package: torch
        Usage: Deep Learning pour AI upscaling
[████████████████████████████████████████] 33% - PyTorch...
        ✓ Installé avec succès (version 2.1.0)

[2/3] Installation de RealESRGAN...
        Package: realesrgan
        Usage: AI Upscaling 4K/8K
[████████████████████████████████████████] 66% - RealESRGAN...
        ✓ Installé avec succès (version 0.3.0)

[3/3] Installation de Colour Science...
        Package: colour-science
        Usage: LUT et Color Grading
[████████████████████████████████████████] 100% - Colour Science...
        ✓ Installé avec succès (version 0.4.3)

───────────────────────────────────────────────────────────────
📊 RÉSUMÉ INSTALLATION
───────────────────────────────────────────────────────────────
✓ Installés avec succès: 3/3
⚠ Échecs (fallback actif): 0/3
○ Déjà présents: 5

[SUCCESS] Packages installés:
  ✓ PyTorch
  ✓ RealESRGAN
  ✓ Colour Science
═══════════════════════════════════════════════════════════════
```

---

## 🔧 MODE DÉVELOPPEUR

### **Activer le mode développeur**

Pour **désactiver l'auto-installation** sur votre machine de développement :

#### **Windows (PowerShell)**
```powershell
$env:UNIVERSAL_DEV_MODE = "1"
```

Ou définir de façon permanente :
```powershell
[System.Environment]::SetEnvironmentVariable("UNIVERSAL_DEV_MODE", "1", "User")
```

#### **macOS / Linux (Bash/Zsh)**
```bash
export UNIVERSAL_DEV_MODE=1
```

Ou ajouter dans `~/.bashrc` / `~/.zshrc` :
```bash
echo 'export UNIVERSAL_DEV_MODE=1' >> ~/.bashrc
source ~/.bashrc
```

---

### **Vérifier le mode actif**

```powershell
# Windows
echo $env:UNIVERSAL_DEV_MODE

# macOS/Linux
echo $UNIVERSAL_DEV_MODE
```

**Sortie attendue** : `1` (mode développeur actif)

---

### **Comportement en mode développeur**

```
Choisissez le mode : [1] Supérieur / [2] Prestige : 2

═══════════════════════════════════════════════════════════════
🔧 [DEV MODE] Installation automatique désactivée
═══════════════════════════════════════════════════════════════
[DEV] Installation automatique DÉSACTIVÉE
[DEV] Variable UNIVERSAL_DEV_MODE=1 détectée
═══════════════════════════════════════════════════════════════

🚀 ACTIVATION MODE PRESTIGE - PRESET STANDARD
...
```

**Avantages** :
- ✅ Pas d'installation automatique pendant le développement
- ✅ Pipeline léger et rapide
- ✅ Contrôle total des dépendances
- ✅ Idéal pour debug et tests

---

## 📋 PACKAGES INSTALLÉS AUTOMATIQUEMENT

### **Mode Supérieur** (packages critiques uniquement)

| Package | Obligatoire | Description |
|---------|-------------|-------------|
| **Pillow** | ✅ Oui | Traitement d'images |
| **SciPy** | ✅ Oui | Stabilisation gyroscopique |
| **MoviePy** | ✅ Oui | Montage vidéo et export |

---

### **Mode Prestige** (tous les packages)

| Package | Obligatoire | Description |
|---------|-------------|-------------|
| **Pillow** | ✅ Oui | Traitement d'images |
| **SciPy** | ✅ Oui | Stabilisation gyroscopique |
| **MoviePy** | ✅ Oui | Montage vidéo et export |
| **PyTorch** | ⚠ Optionnel | Deep Learning pour AI upscaling |
| **RealESRGAN** | ⚠ Optionnel | AI Upscaling 4K/8K |
| **PyVista** | ⚠ Optionnel | Rendu 3D World Engine |
| **Colour Science** | ⚠ Optionnel | LUT et Color Grading |
| **PyMuPDF** | ⚠ Optionnel | Export PDF rapports |

**Packages obligatoires** : Universal **crashe** si absents  
**Packages optionnels** : Fallback gracieux si installation échoue

---

## 🛠️ COMMANDES MANUELLES

### **Vérifier les dépendances**

```bash
# Mode Supérieur
python core/premium_installer.py check SUPERIEUR

# Mode Prestige
python core/premium_installer.py check PRESTIGE

# Tous les packages
python core/premium_installer.py check BOTH
```

**Sortie exemple** :
```
═══════════════════════════════════════════════════════════════
📊 STATUT PACKAGES PREMIUM - MODE PRESTIGE
═══════════════════════════════════════════════════════════════

[INSTALLED] 5/8 package(s) installé(s)
  ✓ Pillow (v10.1.0) - Traitement d'images
  ✓ SciPy (v1.11.4) - Stabilisation gyroscopique
  ✓ MoviePy (v1.0.3) - Montage vidéo et export
  ✓ PyVista (v0.43.1) - Rendu 3D World Engine
  ✓ PyMuPDF (v1.23.8) - Export PDF rapports

[MISSING] 3/8 package(s) manquant(s)
  ❌ PyTorch - Deep Learning pour AI upscaling
      → pip install torch
  ⚠ RealESRGAN (optionnel) - AI Upscaling 4K/8K
      → pip install realesrgan
  ⚠ Colour Science (optionnel) - LUT et Color Grading
      → pip install colour-science
═══════════════════════════════════════════════════════════════
```

---

### **Installer manuellement**

```bash
# Mode Supérieur uniquement
python core/premium_installer.py install SUPERIEUR

# Mode Prestige complet
python core/premium_installer.py install PRESTIGE

# Tous les packages
python core/premium_installer.py install BOTH
```

---

### **Tests du système**

```bash
python core/premium_installer.py test
```

**Sortie attendue** :
```
═══════════════════════════════════════════════════════════════
TESTS PREMIUM_INSTALLER.PY
═══════════════════════════════════════════════════════════════

[TEST 1] Détection mode développeur:
  UNIVERSAL_DEV_MODE=0
  Mode développeur: False

[TEST 2] Scan packages installés:
  Packages installés: 5/8
  Packages manquants: 3/8

[TEST 3] Vérification package critique (Pillow):
  Pillow installé: True
  Version: 10.1.0

[TEST 4] Check dépendances Mode Supérieur:
  Total: 3
  Installés: 3
  Manquants: 0

[TEST 5] Check dépendances Mode Prestige:
  Total: 8
  Installés: 5
  Manquants: 3

[TEST 6] Détection système:
  OS: Windows
  Version: 10.0.22631
  Python: 3.11.0
  Commande pip: C:\...\python.exe -m pip

[TEST 7] Simulation installation automatique:
  [CLIENT] Installation automatique active
  [INFO] Test complet avec: python core/premium_installer.py install

═══════════════════════════════════════════════════════════════
[SUCCESS] TOUS LES TESTS RÉUSSIS (7/7)
═══════════════════════════════════════════════════════════════

Premium Installer opérationnel:
  [OK] Détection mode développeur
  [OK] Scan packages installés/manquants
  [OK] Vérification packages critiques
  [OK] Check dépendances par mode
  [OK] Détection OS/Python/pip
  [OK] Commandes d'installation prêtes
  [OK] Gestion d'erreurs robuste
```

---

## ⚠️ GESTION DES ERREURS

### **Installation échoue pour un package optionnel**

```
[2/3] Installation de RealESRGAN...
        Package: realesrgan
        Usage: AI Upscaling 4K/8K
[████████████████████████████████████████] 66% - RealESRGAN...
        ⚠ Échec (package optionnel): Erreur pip (code 1)
        → Fallback automatique activé pour RealESRGAN

[WARNING] Packages en erreur (fallback actif):
  ⚠ RealESRGAN
```

**Conséquence** : Universal **continue sans crasher**, upscaling utilisera Lanczos au lieu de RealESRGAN

---

### **Installation échoue pour un package critique**

```
[1/3] Installation de MoviePy...
        Package: moviepy
        Usage: Montage vidéo et export
[████████████████████████████████████████] 33% - MoviePy...
        ❌ ÉCHEC: Erreur pip (code 1): No module named 'decorator'
        → Installation manuelle requise: pip install moviepy
```

**Conséquence** : Universal **affiche un avertissement**, le client doit installer manuellement

---

### **Timeout d'installation**

Si un package prend plus de **5 minutes** à installer (ex: PyTorch) :

```
        ⚠ Échec (package optionnel): Timeout après 300s
        → Fallback automatique activé
```

**Solution** : Installer manuellement avec connexion stable :
```bash
pip install torch --index-url https://download.pytorch.org/whl/cu118
```

---

## 🌍 COMPATIBILITÉ MULTI-PLATEFORME

### **Windows**

✅ Testé sur Windows 10/11  
✅ PowerShell 5.1 / PowerShell 7  
✅ Python 3.8+

**Commande pip détectée** : `python.exe -m pip install`

---

### **macOS**

✅ Testé sur macOS 12+ (Monterey, Ventura, Sonoma)  
✅ Bash / Zsh  
✅ Python 3.8+

**Commande pip détectée** : `python3 -m pip install`

**Note spéciale** : PyTorch sur Apple Silicon (M1/M2/M3) :
```bash
pip install torch torchvision torchaudio
```

---

### **Linux**

✅ Testé sur Ubuntu 20.04+, Debian 11+, Fedora 36+  
✅ Bash / Zsh  
✅ Python 3.8+

**Commande pip détectée** : `python3 -m pip install`

**Note CUDA** : Pour GPU NVIDIA, installer PyTorch avec CUDA :
```bash
pip install torch torchvision torchaudio --index-url https://download.pytorch.org/whl/cu118
```

---

## 🔍 DIAGNOSTIC

### **L'installation automatique ne se déclenche pas**

**Vérifier** :
1. Mode développeur désactivé : `echo $env:UNIVERSAL_DEV_MODE` → devrait être vide ou `0`
2. Module disponible : `python -c "from core.premium_installer import check_premium_dependencies"`
3. pip fonctionnel : `python -m pip --version`

---

### **Packages installés mais non détectés**

**Vérifier** :
1. Environnement Python correct : `python -c "import sys; print(sys.executable)"`
2. Package dans le bon environnement : `python -m pip show moviepy`
3. Nom d'import correct (ex: `colour` pour `colour-science`)

**Solution** : Réinstaller dans le bon environnement :
```bash
python -m pip install --force-reinstall moviepy
```

---

## 📊 MÉTRIQUES

### **Temps d'installation moyen** (connexion 100 Mbps)

| Package | Taille | Temps |
|---------|--------|-------|
| Pillow | 3 MB | ~5s |
| SciPy | 30 MB | ~15s |
| MoviePy | 10 MB | ~10s |
| PyVista | 15 MB | ~12s |
| PyMuPDF | 20 MB | ~15s |
| Colour Science | 5 MB | ~8s |
| RealESRGAN | 8 MB | ~10s |
| **PyTorch** | **800 MB** | **~3-5 min** |

**Total Mode Supérieur** : ~30s  
**Total Mode Prestige (sans PyTorch)** : ~1-2 min  
**Total Mode Prestige (avec PyTorch)** : ~4-6 min

---

## ✅ CHECKLIST DÉPLOIEMENT CLIENT

Avant de livrer Universal à un client :

- [ ] Mode développeur **DÉSACTIVÉ** (`UNIVERSAL_DEV_MODE` non défini)
- [ ] `core/premium_installer.py` présent dans le package
- [ ] Tests d'installation réussis : `python core/premium_installer.py test`
- [ ] Documentation fournie (ce fichier)
- [ ] Connexion internet stable recommandée (pour télécharger packages)
- [ ] 2 GB d'espace disque libre (pour PyTorch)

---

## 🎓 EXEMPLE COMPLET

### **Workflow client - Mode Prestige**

```bash
# 1. Lancer Universal
python script.py

# 2. Choisir Mode Prestige
Choisissez le mode : [1] Supérieur / [2] Prestige : 2

# 3. Universal scanne les dépendances
📦 [AUTO-INSTALL] Vérification dépendances Premium...
[SCAN] 2 package(s) déjà installé(s)
[SCAN] 6 package(s) manquant(s)

# 4. Installation automatique démarre
[1/6] Installation de MoviePy...
[████████████████████████████████████████] 16% - MoviePy...
        ✓ Installé avec succès (version 1.0.3)

[2/6] Installation de SciPy...
[████████████████████████████████████████] 33% - SciPy...
        ✓ Installé avec succès (version 1.11.4)

# ... (installation continue pour 6 packages)

# 5. Résumé affiché
✓ Installés avec succès: 6/6
⚠ Échecs (fallback actif): 0/6
○ Déjà présents: 2

# 6. Activation Mode Prestige
🚀 ACTIVATION MODE PRESTIGE - PRESET STANDARD
[CINEMATIC] 8 module(s) activé(s)
  ✓ Cinema Rig
  ✓ Golden Hour HDR
  ✓ AI Upscaling 4K
  ...
```

**Total** : 1-2 minutes pour installation complète, puis Universal opérationnel avec tous les modules Premium actifs !

---

## 📞 SUPPORT

### **Problème d'installation**

1. **Vérifier connexion internet** : `ping google.com`
2. **Mettre à jour pip** : `python -m pip install --upgrade pip`
3. **Vérifier espace disque** : au moins 2 GB libres
4. **Installer manuellement** : `python core/premium_installer.py install PRESTIGE`

### **Mode développeur non détecté**

```powershell
# Windows - définir variable permanente
[System.Environment]::SetEnvironmentVariable("UNIVERSAL_DEV_MODE", "1", "User")

# Redémarrer PowerShell, puis vérifier
echo $env:UNIVERSAL_DEV_MODE  # Devrait afficher "1"
```

### **Logs détaillés**

Pour debug avancé, lancer avec verbose :
```bash
python core/premium_installer.py install PRESTIGE 2>&1 | Tee-Object install_log.txt
```

---

## 🚀 MISE À JOUR

### **Ajouter un nouveau package Premium**

Modifier `core/premium_installer.py` :

```python
PREMIUM_PACKAGES = [
    # Packages existants...
    PremiumPackage(
        name="Nouveau Package",
        pip_name="nouveau-package",
        import_name="nouveau_package",
        description="Description du package",
        required_for="PRESTIGE",  # ou "SUPERIEUR" ou "BOTH"
        optional=True  # ou False si critique
    ),
]
```

---

## 📝 NOTES TECHNIQUES

### **Architecture**

```
script.py
    ↓ (import)
prestige_auto_enable.py
    ↓ (import)
core/premium_installer.py
    ↓ (subprocess)
pip install <package>
```

### **Variables d'environnement**

- `UNIVERSAL_DEV_MODE=1` → Mode développeur (pas d'auto-installation)
- `DRONE_VIRTUAL_ENGINE=1` → Module Drone Virtual activé (via prestige_auto_enable)
- `CINEMA_RIG=1` → Module Cinema Rig activé (via prestige_auto_enable)
- etc.

### **Fallbacks**

Si `core/premium_installer.py` absent :
```python
PREMIUM_INSTALLER_AVAILABLE = False
# → Comportement original (try/except import, pas d'auto-installation)
```

---

## 🎉 CONCLUSION

Le système **Premium Auto-Installer** garantit une expérience **zéro-friction** pour les clients tout en préservant la **flexibilité** pour les développeurs. Plus besoin d'instructions d'installation complexes - Universal s'occupe de tout ! 🚀

**Version** : Phase P7.4 - Novembre 2025  
**Auteur** : Universal Development Team  
**Licence** : Propriétaire
