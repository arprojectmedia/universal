# Instructions - Logo AR-Project

## Fichier Image à Placer

**Nom du fichier :** `arproject-logo.png`  
**Emplacement :** `C:\Users\alexa\PyCharmMiscProject\images\arproject-logo.png`

## Action Requise

Veuillez **enregistrer votre logo** (l'image que vous m'avez envoyée) sous le nom :

```
arproject-logo.png
```

Et le placer dans le dossier :

```
C:\Users\alexa\PyCharmMiscProject\images\
```

## Recommandations Format

Pour un rendu optimal dans le dashboard :

- **Format recommandé :** PNG avec fond transparent
- **Dimensions suggérées :** Largeur libre, Hauteur 200-300px (sera redimensionné à 56px automatiquement)
- **Qualité :** Haute résolution pour éviter le flou lors du redimensionnement

## Vérification

Une fois le logo placé, ouvrez `dashboard_mockup.html` dans votre navigateur :

```powershell
start dashboard_mockup.html
```

Le logo devrait s'afficher avec :
- ✅ Effet glow cyan autour
- ✅ Animation pulse subtile
- ✅ Hover zoom légèrement au survol
- ✅ Dimensions proportionnelles (hauteur 56px)

## En Cas de Problème

**Si le logo ne s'affiche pas :**
1. Vérifiez que le fichier s'appelle bien `arproject-logo.png` (pas de majuscules)
2. Vérifiez l'emplacement : `images/arproject-logo.png` depuis la racine du projet
3. Rafraîchissez le navigateur (Ctrl+F5)

**Si le logo est déformé :**
- Le CSS utilise `object-fit: contain` pour préserver les proportions
- Vérifiez que l'image originale n'est pas déjà déformée

## Alternative Rapide (PowerShell)

Pour copier votre logo dans le bon dossier :

```powershell
# Depuis votre dossier de téléchargements (ajustez le chemin)
Copy-Item "C:\Users\alexa\Downloads\logo-ar-project.png" -Destination "C:\Users\alexa\PyCharmMiscProject\images\arproject-logo.png"
```
