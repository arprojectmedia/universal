# Script d'installation automatique - Mode Prestige
# Usage: .\setup_prestige.ps1

Write-Host ""
Write-Host "============================================================" -ForegroundColor Cyan
Write-Host "  UNIVERSAL - Mode Prestige · Installation Automatique" -ForegroundColor Cyan
Write-Host "============================================================" -ForegroundColor Cyan
Write-Host ""

# Étape 1: Vérifier Python
Write-Host "[1/5] Vérification Python..." -ForegroundColor Yellow
$pythonVersion = python --version 2>&1
if ($LASTEXITCODE -eq 0) {
    Write-Host "  ✓ Python trouvé: $pythonVersion" -ForegroundColor Green
} else {
    Write-Host "  ✗ Python non trouvé. Installez Python 3.10+ depuis python.org" -ForegroundColor Red
    exit 1
}

# Étape 2: Vérifier FFmpeg
Write-Host ""
Write-Host "[2/5] Vérification FFmpeg..." -ForegroundColor Yellow
$ffmpegVersion = ffmpeg -version 2>&1 | Select-String "ffmpeg version"
if ($LASTEXITCODE -eq 0) {
    Write-Host "  ✓ FFmpeg trouvé: $($ffmpegVersion.Line.Substring(0, 50))..." -ForegroundColor Green
} else {
    Write-Host "  ⚠ FFmpeg non trouvé (requis pour MoviePy)" -ForegroundColor Yellow
    Write-Host "    Installation recommandée: choco install ffmpeg" -ForegroundColor Yellow
    $continue = Read-Host "    Continuer sans FFmpeg? (y/N)"
    if ($continue -ne "y") {
        exit 1
    }
}

# Étape 3: Installer dépendances
Write-Host ""
Write-Host "[3/5] Installation dépendances Python..." -ForegroundColor Yellow
Write-Host "  (Cela peut prendre 2-5 minutes)" -ForegroundColor Gray
pip install -r requirements.txt

if ($LASTEXITCODE -eq 0) {
    Write-Host "  ✓ Dépendances installées" -ForegroundColor Green
} else {
    Write-Host "  ✗ Erreur installation dépendances" -ForegroundColor Red
    exit 1
}

# Étape 4: Créer fichier .env
Write-Host ""
Write-Host "[4/5] Configuration environnement..." -ForegroundColor Yellow
if (-Not (Test-Path ".env")) {
    Copy-Item ".env.example" ".env"
    Write-Host "  ✓ Fichier .env créé (depuis .env.example)" -ForegroundColor Green
} else {
    Write-Host "  ℹ Fichier .env existe déjà (non modifié)" -ForegroundColor Cyan
}

# Étape 5: Test import
Write-Host ""
Write-Host "[5/5] Test d'import du module..." -ForegroundColor Yellow
$testResult = python -c "from drone_live_vision import DronePipeline; print('OK')" 2>&1
if ($LASTEXITCODE -eq 0) {
    Write-Host "  ✓ Module importable: $testResult" -ForegroundColor Green
} else {
    Write-Host "  ✗ Erreur import: $testResult" -ForegroundColor Red
    Write-Host "    Essayez: pip install --upgrade -r requirements.txt" -ForegroundColor Yellow
}

# Résumé
Write-Host ""
Write-Host "============================================================" -ForegroundColor Cyan
Write-Host "  INSTALLATION TERMINÉE" -ForegroundColor Cyan
Write-Host "============================================================" -ForegroundColor Cyan
Write-Host ""
Write-Host "Prochaines étapes:" -ForegroundColor White
Write-Host "  1. Test démo:      python demo_prestige.py" -ForegroundColor Gray
Write-Host "  2. Aide CLI:       python universal_prestige.py --help" -ForegroundColor Gray
Write-Host "  3. Première vidéo: python universal_prestige.py --city 'Paris' --lang fr" -ForegroundColor Gray
Write-Host ""
Write-Host "Documentation:" -ForegroundColor White
Write-Host "  - Démarrage rapide: QUICKSTART.md" -ForegroundColor Gray
Write-Host "  - Guide complet:    README_PRESTIGE.md" -ForegroundColor Gray
Write-Host "  - Installation:     INSTALL.md" -ForegroundColor Gray
Write-Host ""
Write-Host "Bon vol avec DroneLive Vision ! 🚁✨" -ForegroundColor Green
Write-Host ""
