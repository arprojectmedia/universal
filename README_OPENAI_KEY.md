# Configuration de la clé API OpenAI

## ⚠️ IMPORTANT - Changement majeur ⚠️

**Depuis cette version, SEULE la clé OpenAI définie dans le fichier `.env` est utilisée.**

- ✅ Le fichier `.env` **remplace** toute variable d'environnement système existante
- ✅ Toutes les anciennes sources de clés (config_IA.json, clés par module, clés par client) sont **désactivées** et **ignorées**
- ✅ Le script détecte automatiquement si vous utilisez le placeholder par défaut et vous avertit

## 📋 Configuration rapide

### 1. Créer le fichier .env

À la racine du projet, créez un fichier `.env` (ou copiez `.env.example`) :

```bash
cp .env.example .env
```

### 2. Ajouter votre clé OpenAI

Éditez le fichier `.env` et remplacez par votre vraie clé :

```env
OPENAI_API_KEY=sk-proj-votre_cle_reelle_ici
```

### 3. Obtenir votre clé OpenAI

1. Connectez-vous sur : https://platform.openai.com/
2. Allez dans **Account** → **API Keys**
3. Créez une nouvelle clé ou copiez une clé existante
4. Format attendu : `sk-proj-...` ou `sk-...`

## 🔒 Sécurité

- ✅ Le fichier `.env` est **ignoré par Git** (voir `.gitignore`)
- ✅ Les clés sont **masquées dans les logs** (seuls les 6 derniers caractères sont visibles)
- ✅ Le script **bloque l'exécution** si aucune clé valide n'est trouvée
- ✅ Ne committez **JAMAIS** le fichier `.env` dans Git

## 🚀 Priorité de chargement (nouvelle logique)

**1. OPENAI_API_KEY du fichier .env** ← **UNIQUE SOURCE**  
   ~~2. Clé spécifique client~~ ← **DÉSACTIVÉ**  
   ~~3. Clé spécifique module~~ ← **DÉSACTIVÉ**  
   ~~4. Clé par défaut (config_IA.json)~~ ← **DÉSACTIVÉ**

## 📝 Logs attendus

Au démarrage du script, vous devriez voir :

```
[INFO] ✅ Fichier .env chargé avec succès
[INFO] ✅ OpenAI API key loaded from .env (OPENAI_API_KEY): ********abc123
[INFO] ✅ Clé OpenAI active : env:********abc123
```

## ❌ Erreurs courantes

### Erreur : "Aucune clé OPENAI_API_KEY trouvée dans le fichier .env"

**Solution :**
1. Vérifiez que le fichier `.env` existe à la racine du projet
2. Vérifiez que la ligne `OPENAI_API_KEY=...` est présente
3. Vérifiez qu'il n'y a pas d'espace avant ou après le `=`

### Erreur : "401 - Incorrect API key provided"

**Solution :**
1. Votre clé OpenAI est invalide ou expirée
2. Créez une nouvelle clé sur https://platform.openai.com/account/api-keys
3. Remplacez la valeur dans le fichier `.env`
4. Relancez le script

### Erreur : "Impossible de charger le fichier .env"

**Solution :**
1. Installez la dépendance : `pip install python-dotenv`
2. Vérifiez que le fichier `.env` est bien à la racine du projet

## 📦 Migration depuis l'ancienne version

Si vous utilisiez des clés dans `config_IA.json` :

1. Récupérez votre clé depuis `IA/config_IA.json`
2. Copiez-la dans le fichier `.env` :
   ```env
   OPENAI_API_KEY=votre_ancienne_cle
   ```
3. Les anciennes clés dans les fichiers JSON ne sont plus utilisées

## ✅ Vérification

Pour tester que votre clé fonctionne :

```bash
python script.py
```

Le script affichera :
- ✅ Si tout fonctionne : connexion réussie à OpenAI
- ❌ Si problème : messages d'erreur explicites avec solutions

## 🔧 Support

En cas de problème persistant :
1. Vérifiez les logs au démarrage du script
2. Assurez-vous que votre clé OpenAI est valide
3. Vérifiez que `python-dotenv` est installé
4. Consultez la documentation OpenAI : https://platform.openai.com/docs

---

**Dernière mise à jour :** Novembre 2025  
**Version :** 2.0 - Gestion centralisée des clés via .env uniquement
