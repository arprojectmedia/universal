# ================================
# apply_premium_theme.ps1
# Applique le theme Premium au dashboard client
# ================================

$projectPath = "C:\Users\alexa\PyCharmMiscProject"
$cssDir = Join-Path $projectPath "client_dashboard"
$dashboardCss = Join-Path $cssDir "dashboard.css"
$premiumCss = Join-Path $cssDir "dashboard_premium.css"

$timestamp = Get-Date -Format "yyyyMMdd_HHmmss"
$backupCss = Join-Path $cssDir ("dashboard_backup_{0}.css" -f $timestamp)

Write-Host "=== UNIVERSAL PRO - APPLICATION DU THEME PREMIUM ==="
Write-Host "Dossier CSS : $cssDir"
Write-Host ""

if (-not (Test-Path $dashboardCss)) {
    Write-Host "ERREUR : fichier dashboard.css introuvable." -ForegroundColor Red
    exit 1
}

if (-not (Test-Path $premiumCss)) {
    Write-Host "ERREUR : fichier dashboard_premium.css introuvable." -ForegroundColor Red
    Write-Host "Assurez-vous qu'il existe dans $cssDir et qu'il contient le nouveau theme."
    exit 1
}

Write-Host "Sauvegarde de l`'ancien dashboard.css vers : $backupCss"
Copy-Item $dashboardCss $backupCss -Force

Write-Host "Application du theme premium depuis dashboard_premium.css..."
Copy-Item $premiumCss $dashboardCss -Force

Write-Host ""
Write-Host "Theme Premium applique avec succes." -ForegroundColor Green
Write-Host "   - Ancien theme sauvegarde dans : $backupCss"
Write-Host "   - Aucune modification du backend ou des routes API."
Write-Host ""
Write-Host "Vous pouvez maintenant rafraichir le navigateur sur : http://127.0.0.1:8002/client"
