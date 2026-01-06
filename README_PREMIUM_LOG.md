# README - Premium Log System

## 📋 Vue d'ensemble

Système de logging Premium centralisé dans `universal_premium.log` pour traçabilité complète de tous les traitements d'images.

**Fichier**: `universal_premium.log` (racine projet)  
**Format**: `[DATE] [FICHIER] [ACTION] [STATUT] [DURÉE ms] [DETAILS]`  
**Compatibilité**: Windows + Linux (newline universel)  
**Thread-safe**: ✅ Lock pour écritures concurrentes

---

## 🎯 Objectifs

1. **Traçabilité complète**: Chaque traitement logged avec timestamp précis
2. **Performance monitoring**: Durées en millisecondes pour chaque étape
3. **Débogage facilité**: Statuts SUCCESS/REJECTED/ERROR explicites
4. **Aucune perte**: Même les images rejetées sont tracées
5. **Cross-platform**: Compatible Windows/Linux sans modification

---

## 📝 Format Log

### Structure

```
[DATE] [FICHIER] [ACTION] [STATUT] [DURÉE ms] [DETAILS optionnels]
```

### Exemple Réel

```
[2025-11-07 14:08:30] [restaurant_plat2.jpg] [QUALITY_FILTER] [SUCCESS] [213.68ms] blur=16924.2 entropy=6.87
[2025-11-07 14:08:30] [restaurant_plat2.jpg] [ENHANCEMENT] [SUCCESS] [130.74ms] size=941.5KB corrections=rotation+crop+resize+clean_edges
[2025-11-07 14:08:30] [restaurant_plat2.jpg] [WORKFLOW_COMPLETE] [SUCCESS] [349.80ms] quality=ACCEPTED enhancement=SUCCESS
```

### Champs

| Champ | Description | Exemple |
|-------|-------------|---------|
| **DATE** | Timestamp format `YYYY-MM-DD HH:MM:SS` | `2025-11-07 14:08:30` |
| **FICHIER** | Nom fichier image traité | `restaurant_plat2.jpg` |
| **ACTION** | Type opération (voir types ci-dessous) | `QUALITY_FILTER` |
| **STATUT** | Résultat (SUCCESS/REJECTED/ERROR/FAILED) | `SUCCESS` |
| **DURÉE** | Temps exécution en millisecondes | `213.68ms` |
| **DETAILS** | Infos supplémentaires (optionnel) | `blur=16924.2 entropy=6.87` |

---

## 🔧 Types d'Actions

### 1. QUALITY_FILTER

Filtrage qualité automatique (netteté + entropie)

**Statuts possibles**:
- `SUCCESS`: Image acceptée (qualité suffisante)
- `REJECTED`: Image rejetée (flou ou vide)
- `SKIPPED`: Module non disponible

**Details typiques**:
```
blur=16924.2 entropy=6.87
```

**Exemple**:
```
[2025-11-07 14:08:30] [photo.jpg] [QUALITY_FILTER] [SUCCESS] [213.68ms] blur=16924.2 entropy=6.87
[2025-11-07 14:08:30] [photo_floue.jpg] [QUALITY_FILTER] [REJECTED] [172.22ms] blur=0.0 entropy=-0.00
```

### 2. ENHANCEMENT

Enhancement IA (rotation, crop, resize, nettoyage)

**Statuts possibles**:
- `SUCCESS`: Traitement réussi, fichier généré
- `ERROR`: Échec traitement (validation, exception, etc.)

**Details typiques**:
```
size=941.5KB corrections=rotation+crop+resize+clean_edges
Validation: Angle horizon 3.2° > 2°
```

**Exemple**:
```
[2025-11-07 14:08:30] [restaurant.jpg] [ENHANCEMENT] [SUCCESS] [130.74ms] size=941.5KB corrections=rotation+crop+resize+clean_edges
[2025-11-07 14:08:30] [photo_horizon.jpg] [ENHANCEMENT] [ERROR] [245.12ms] Validation: Angle horizon 3.2° > 2°
```

### 3. WORKFLOW_COMPLETE

Workflow complet terminé (succès ou échec global)

**Statuts possibles**:
- `SUCCESS`: Workflow complété, image traitée
- `FAILED`: Workflow échoué (rejet qualité ou enhancement)
- `ERROR`: Exception durant workflow

**Details typiques**:
```
quality=ACCEPTED enhancement=SUCCESS
quality=REJECTED enhancement=NOT_PROCESSED
```

**Exemple**:
```
[2025-11-07 14:08:30] [restaurant.jpg] [WORKFLOW_COMPLETE] [SUCCESS] [349.80ms] quality=ACCEPTED enhancement=SUCCESS
[2025-11-07 14:08:30] [photo_floue.jpg] [WORKFLOW_COMPLETE] [FAILED] [175.33ms] quality=REJECTED enhancement=NOT_PROCESSED
```

---

## 📊 Cas d'Usage

### Scénario 1: Image Traitée avec Succès

```
[2025-11-07 14:08:30] [restaurant_plat2.jpg] [QUALITY_FILTER] [SUCCESS] [213.68ms] blur=16924.2 entropy=6.87
[2025-11-07 14:08:30] [restaurant_plat2.jpg] [ENHANCEMENT] [SUCCESS] [130.74ms] size=941.5KB corrections=rotation+crop+resize+clean_edges
[2025-11-07 14:08:30] [restaurant_plat2.jpg] [WORKFLOW_COMPLETE] [SUCCESS] [349.80ms] quality=ACCEPTED enhancement=SUCCESS
```

**Analyse**:
- Qualité OK (blur=16924.2, entropy=6.87)
- Enhancement réussi (130ms, 941.5KB)
- Workflow total: 349ms
- Image traitée ✅

### Scénario 2: Image Rejetée (Qualité)

```
[2025-11-07 14:08:30] [photo_floue.jpg] [QUALITY_FILTER] [REJECTED] [172.22ms] blur=0.0 entropy=-0.00
```

**Analyse**:
- Image floue (blur=0.0) ET vide (entropy=-0.00)
- Rejet immédiat (pas d'enhancement)
- Temps minimal: 172ms
- Image déplacée exports/rejects/ ✅

### Scénario 3: Enhancement Échoué

```
[2025-11-07 14:08:30] [photo_horizon.jpg] [QUALITY_FILTER] [SUCCESS] [180.45ms] blur=12450.3 entropy=5.42
[2025-11-07 14:08:30] [photo_horizon.jpg] [ENHANCEMENT] [ERROR] [245.12ms] Validation: Angle horizon 3.2° > 2°
[2025-11-07 14:08:30] [photo_horizon.jpg] [WORKFLOW_COMPLETE] [FAILED] [430.57ms] quality=ACCEPTED enhancement=ERROR_VALIDATION: Angle horizon 3.2° > 2°
```

**Analyse**:
- Qualité OK (blur=12450.3, entropy=5.42)
- Enhancement échoué (horizon 3.2° > seuil 2°)
- Workflow total: 430ms
- Image rejetée (validation stricte) ⚠️

---

## 🔍 Analyse Logs

### Filtrer par Statut

**Succès uniquement** (Windows PowerShell):
```powershell
Select-String -Path universal_premium.log -Pattern "\[SUCCESS\]"
```

**Erreurs uniquement**:
```powershell
Select-String -Path universal_premium.log -Pattern "\[ERROR\]|\[REJECTED\]|\[FAILED\]"
```

**Linux/Bash**:
```bash
grep "SUCCESS" universal_premium.log
grep -E "ERROR|REJECTED|FAILED" universal_premium.log
```

### Filtrer par Action

**Quality Filter uniquement**:
```powershell
Select-String -Path universal_premium.log -Pattern "\[QUALITY_FILTER\]"
```

**Enhancement uniquement**:
```powershell
Select-String -Path universal_premium.log -Pattern "\[ENHANCEMENT\]"
```

### Analyser Performances

**Workflow > 1 seconde**:
```powershell
Select-String -Path universal_premium.log -Pattern "\[WORKFLOW_COMPLETE\]" | Where-Object { $_ -match "(\d+\.\d+)ms" -and [double]$Matches[1] -gt 1000 }
```

**Moyenne durée Quality Filter**:
```powershell
$durations = Select-String -Path universal_premium.log -Pattern "\[QUALITY_FILTER\].*?(\d+\.\d+)ms" | ForEach-Object { [double]$_.Matches.Groups[1].Value }
$average = ($durations | Measure-Object -Average).Average
Write-Host "Moyenne Quality Filter: $average ms"
```

### Compter Rejets

**Total rejets qualité**:
```powershell
(Select-String -Path universal_premium.log -Pattern "\[QUALITY_FILTER\] \[REJECTED\]").Count
```

**Total succès enhancement**:
```powershell
(Select-String -Path universal_premium.log -Pattern "\[ENHANCEMENT\] \[SUCCESS\]").Count
```

---

## 🛡️ Garanties Système

### 1. Aucune Image Perdue

✅ **Toutes les images sont tracées**:
- Images acceptées → logged avec SUCCESS
- Images rejetées qualité → logged avec REJECTED
- Images échouées enhancement → logged avec ERROR
- Exceptions → logged avec ERROR

**Preuve**:
```
Total images traitées = Count(WORKFLOW_COMPLETE)
```

### 2. Thread-Safe

✅ **Écritures concurrentes sécurisées**:
```python
_premium_log_lock = threading.Lock()

def _write_premium_log(...):
    with _premium_log_lock:
        with open(PREMIUM_LOG_FILE, 'a', ...) as f:
            f.write(log_entry + os.linesep)
```

**Garantie**: Pas de corruption fichier lors du multithreading

### 3. Cross-Platform

✅ **Compatible Windows + Linux**:
```python
# Newline universel
with open(PREMIUM_LOG_FILE, 'a', encoding='utf-8', newline='') as f:
    f.write(log_entry + os.linesep)
```

**Tests**:
- Windows: `\r\n` (CRLF)
- Linux: `\n` (LF)
- `os.linesep` gère automatiquement

### 4. Append Mode

✅ **Logs persistants entre sessions**:
```python
# Mode 'a' = append
with open(PREMIUM_LOG_FILE, 'a', ...) as f:
    f.write(...)
```

**Comportement**:
- Session 1 → logs ajoutés
- Session 2 → logs ajoutés (pas d'écrasement)
- Historique complet préservé

---

## 📈 Métriques Calculables

### Performance

1. **Durée moyenne Quality Filter**:
   ```
   AVG(durée WHERE action=QUALITY_FILTER)
   ```

2. **Durée moyenne Enhancement**:
   ```
   AVG(durée WHERE action=ENHANCEMENT AND status=SUCCESS)
   ```

3. **Workflow le plus lent**:
   ```
   MAX(durée WHERE action=WORKFLOW_COMPLETE)
   ```

### Taux Succès

1. **Taux acceptation qualité**:
   ```
   COUNT(QUALITY_FILTER SUCCESS) / COUNT(QUALITY_FILTER) * 100
   ```

2. **Taux succès enhancement**:
   ```
   COUNT(ENHANCEMENT SUCCESS) / COUNT(ENHANCEMENT) * 100
   ```

3. **Taux succès global**:
   ```
   COUNT(WORKFLOW_COMPLETE SUCCESS) / COUNT(WORKFLOW_COMPLETE) * 100
   ```

### Volumétrie

1. **Taille moyenne fichiers générés**:
   ```
   AVG(size WHERE ENHANCEMENT SUCCESS)
   ```

2. **Total images traitées**:
   ```
   COUNT(WORKFLOW_COMPLETE SUCCESS)
   ```

3. **Total images rejetées**:
   ```
   COUNT(WORKFLOW_COMPLETE FAILED)
   ```

---

## 🔧 Configuration

### Emplacement Fichier

**Par défaut**: `universal_premium.log` (racine projet)

**Changer l'emplacement** (universal_workflow.py):
```python
# Ligne ~68
PREMIUM_LOG_FILE = "universal_premium.log"  # Modifier ici
```

**Exemple chemin absolu**:
```python
PREMIUM_LOG_FILE = "/var/log/universal_premium.log"  # Linux
PREMIUM_LOG_FILE = r"C:\Logs\universal_premium.log"  # Windows
```

### Rotation Logs

**Rotation manuelle** (PowerShell):
```powershell
# Archiver log actuel
Move-Item universal_premium.log "universal_premium_$(Get-Date -Format 'yyyyMMdd').log"

# Nouveau fichier créé automatiquement au prochain traitement
```

**Rotation Linux**:
```bash
# Archiver log actuel
mv universal_premium.log "universal_premium_$(date +%Y%m%d).log"
```

**Rotation automatique** (logrotate Linux):
```
/path/to/universal_premium.log {
    daily
    rotate 30
    compress
    missingok
    notifempty
}
```

---

## 🐛 Débogage

### Problème: Fichier Non Créé

**Cause**: Permissions manquantes

**Solution**:
```bash
# Linux
chmod 666 universal_premium.log

# Windows
icacls universal_premium.log /grant Users:F
```

### Problème: Logs Dupliqués

**Cause**: Multithreading sans lock (déjà corrigé)

**Vérification**:
```python
# Vérifier présence lock dans universal_workflow.py
_premium_log_lock = threading.Lock()

def _write_premium_log(...):
    with _premium_log_lock:  # ← Doit être présent
        ...
```

### Problème: Encodage Incorrect

**Cause**: Caractères spéciaux (accents)

**Solution**: UTF-8 forcé
```python
with open(PREMIUM_LOG_FILE, 'a', encoding='utf-8', ...) as f:
    ...
```

---

## 📚 Exemples d'Analyse

### Exemple 1: Identifier Images Lentes

**PowerShell**:
```powershell
Select-String -Path universal_premium.log -Pattern "\[WORKFLOW_COMPLETE\]" |
    ForEach-Object {
        if ($_ -match "\[(.*?)\].*?\[WORKFLOW_COMPLETE\].*?\[(\d+\.\d+)ms\]") {
            [PSCustomObject]@{
                Fichier = $Matches[1]
                Duree = [double]$Matches[2]
            }
        }
    } |
    Sort-Object Duree -Descending |
    Select-Object -First 10
```

### Exemple 2: Rapport Journalier

**PowerShell**:
```powershell
$today = Get-Date -Format "yyyy-MM-dd"
$logs = Get-Content universal_premium.log | Where-Object { $_ -match "^\[$today" }

$total = ($logs | Select-String "\[WORKFLOW_COMPLETE\]").Count
$success = ($logs | Select-String "\[WORKFLOW_COMPLETE\] \[SUCCESS\]").Count
$failed = $total - $success

Write-Host "Rapport du $today"
Write-Host "Total: $total"
Write-Host "Succès: $success"
Write-Host "Échecs: $failed"
Write-Host "Taux: $([math]::Round($success/$total*100, 2))%"
```

### Exemple 3: Export CSV Analyse

**PowerShell**:
```powershell
Select-String -Path universal_premium.log -Pattern "\[WORKFLOW_COMPLETE\]" |
    ForEach-Object {
        if ($_ -match "\[(.*?)\] \[(.*?)\] \[WORKFLOW_COMPLETE\] \[(.*?)\] \[(\d+\.\d+)ms\] (.*)") {
            [PSCustomObject]@{
                Date = $Matches[1]
                Fichier = $Matches[2]
                Statut = $Matches[3]
                Duree_ms = [double]$Matches[4]
                Details = $Matches[5]
            }
        }
    } |
    Export-Csv -Path "rapport_workflow.csv" -NoTypeInformation
```

---

## ✅ Checklist Intégration

- [x] Fichier `universal_premium.log` créé automatiquement
- [x] Format `[DATE] [FICHIER] [ACTION] [STATUT] [DURÉE]` respecté
- [x] 3 types actions logged: QUALITY_FILTER, ENHANCEMENT, WORKFLOW_COMPLETE
- [x] Thread-safe avec `_premium_log_lock`
- [x] Compatible Windows/Linux (`os.linesep`)
- [x] Append mode (historique préservé)
- [x] Aucune image perdue (toutes tracées)
- [x] UTF-8 encoding
- [x] Logging SUCCESS/REJECTED/ERROR/FAILED
- [x] Durées en millisecondes
- [x] Details optionnels (blur, entropy, size, corrections)

---

**Auteur**: AR-Project  
**Version**: 2.2.0 PREMIUM  
**Date**: 2025-11-07  
**Fichier**: `universal_premium.log`
