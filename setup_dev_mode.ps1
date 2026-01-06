# ╔════════════════════════════════════════════════════════════════════════════╗
# ║                                                                            ║
# ║               CONFIGURATION MODE DÉVELOPPEUR - UNIVERSAL                   ║
# ║            Active UNIVERSAL_DEV_MODE=1 de façon permanente                ║
# ║                                                                            ║
# ╚════════════════════════════════════════════════════════════════════════════╝

Write-Host ""
Write-Host "===================================================================" -ForegroundColor Cyan
Write-Host "CONFIGURATION MODE DEVELOPPEUR UNIVERSAL" -ForegroundColor Cyan
Write-Host "===================================================================" -ForegroundColor Cyan
Write-Host ""

# Vérifier l'état actuel
$currentValue = [System.Environment]::GetEnvironmentVariable("UNIVERSAL_DEV_MODE", "User")

if ($currentValue -eq "1") {
    Write-Host "Mode developpeur DEJA ACTIVE" -ForegroundColor Green
    Write-Host "  UNIVERSAL_DEV_MODE = $currentValue" -ForegroundColor Gray
    Write-Host ""
    Write-Host "Pour desactiver:" -ForegroundColor Yellow
    Write-Host "  [System.Environment]::SetEnvironmentVariable('UNIVERSAL_DEV_MODE', '0', 'User')" -ForegroundColor Gray
} else {
    Write-Host "Mode développeur actuellement: " -NoNewline
    if ($null -eq $currentValue -or $currentValue -eq "") {
        Write-Host "NON DÉFINI (installation automatique active)" -ForegroundColor Yellow
    } else {
        Write-Host "$currentValue (installation automatique active)" -ForegroundColor Yellow
    }
    Write-Host ""
    
    # Demander confirmation
    Write-Host "-------------------------------------------------------------------" -ForegroundColor Gray
    Write-Host "EFFET DU MODE DEVELOPPEUR:" -ForegroundColor White
    Write-Host "  * Desactive l'installation automatique des packages Premium" -ForegroundColor Green
    Write-Host "  * Pipeline leger et rapide" -ForegroundColor Green
    Write-Host "  * Controle total des dependances" -ForegroundColor Green
    Write-Host "  * Ideal pour developpement et debug" -ForegroundColor Green
    Write-Host ""
    Write-Host "  ATTENTION: Les clients ne doivent PAS activer ce mode" -ForegroundColor Yellow
    Write-Host "-------------------------------------------------------------------" -ForegroundColor Gray
    Write-Host ""
    
    $confirmation = Read-Host "Activer le mode développeur ? (O/N)"
    
    if ($confirmation -eq "O" -or $confirmation -eq "o" -or $confirmation -eq "Y" -or $confirmation -eq "y") {
        try {
            # Définir la variable d'environnement de façon permanente
            [System.Environment]::SetEnvironmentVariable("UNIVERSAL_DEV_MODE", "1", "User")
            
            # Mettre à jour la session actuelle
            $env:UNIVERSAL_DEV_MODE = "1"
            
            Write-Host ""
            Write-Host "===================================================================" -ForegroundColor Green
            Write-Host "MODE DEVELOPPEUR ACTIVE AVEC SUCCES" -ForegroundColor Green
            Write-Host "===================================================================" -ForegroundColor Green
            Write-Host ""
            Write-Host "Configuration appliquee:" -ForegroundColor White
            Write-Host "  * Variable: UNIVERSAL_DEV_MODE=1" -ForegroundColor Gray
            Write-Host "  * Scope: User (permanent)" -ForegroundColor Gray
            Write-Host "  * Session actuelle: Active" -ForegroundColor Gray
            Write-Host ""
            Write-Host "IMPORTANT: Redemarrer PowerShell pour appliquer dans les nouvelles sessions" -ForegroundColor Yellow
            Write-Host ""
            
            # Vérifier l'installation
            Write-Host "-------------------------------------------------------------------" -ForegroundColor Gray
            Write-Host "VERIFICATION:" -ForegroundColor White
            Write-Host ""
            Write-Host "Test dans la session actuelle..." -ForegroundColor Gray
            
            $testOutput = & python core/premium_installer.py test 2>&1 | Select-String "Mode développeur"
            
            if ($testOutput -match "True") {
                Write-Host "Mode developpeur detecte correctement" -ForegroundColor Green
            } else {
                Write-Host "Redemarrez PowerShell pour appliquer les changements" -ForegroundColor Yellow
            }
            
            Write-Host ""
            Write-Host "-------------------------------------------------------------------" -ForegroundColor Gray
            Write-Host "COMMANDES UTILES:" -ForegroundColor White
            Write-Host ""
            Write-Host "Verifier le mode actif:" -ForegroundColor Gray
            Write-Host "  echo `$env:UNIVERSAL_DEV_MODE" -ForegroundColor Cyan
            Write-Host ""
            Write-Host "Desactiver le mode developpeur:" -ForegroundColor Gray
            Write-Host "  [System.Environment]::SetEnvironmentVariable('UNIVERSAL_DEV_MODE', '0', 'User')" -ForegroundColor Cyan
            Write-Host ""
            Write-Host "Tester l'installation automatique (mode client):" -ForegroundColor Gray
            Write-Host "  `$env:UNIVERSAL_DEV_MODE = '0'; python demo_premium_installer.py" -ForegroundColor Cyan
            Write-Host ""
            Write-Host "===================================================================" -ForegroundColor Green
            
        } catch {
            Write-Host ""
            Write-Host "ERREUR lors de la configuration:" -ForegroundColor Red
            Write-Host "  $($_.Exception.Message)" -ForegroundColor Red
            Write-Host ""
            Write-Host "Configuration manuelle:" -ForegroundColor Yellow
            Write-Host "  [System.Environment]::SetEnvironmentVariable('UNIVERSAL_DEV_MODE', '1', 'User')" -ForegroundColor Cyan
            exit 1
        }
    } else {
        Write-Host ""
        Write-Host "Configuration annulee" -ForegroundColor Yellow
        Write-Host ""
        Write-Host "Pour activer manuellement:" -ForegroundColor Gray
        Write-Host "  [System.Environment]::SetEnvironmentVariable('UNIVERSAL_DEV_MODE', '1', 'User')" -ForegroundColor Cyan
        Write-Host ""
    }
}

Write-Host ""
Write-Host "===================================================================" -ForegroundColor Cyan
Write-Host "Pour plus d'informations:" -ForegroundColor White
Write-Host "  -> GUIDE_AUTO_INSTALLATION_PREMIUM.md" -ForegroundColor Gray
Write-Host "  -> PHASE_P7_4_COMPLETE.md" -ForegroundColor Gray
Write-Host "===================================================================" -ForegroundColor Cyan
Write-Host ""
