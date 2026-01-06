@echo off
REM ═══════════════════════════════════════════════════════════════════════════
REM   LANCEUR DASHBOARD ADMIN - UNIVERSAL PRO (MODE SILENCIEUX)
REM   Option A (Local-First, Zéro Coût)
REM ═══════════════════════════════════════════════════════════════════════════

REM Définir le chemin Python du venv
set PYTHON_VENV=%~dp0.venv\Scripts\python.exe

REM Vérifier que le Python du venv existe (en silence)
if not exist "%PYTHON_VENV%" exit /b 1

REM Lancer le serveur en arrière-plan (totalement silencieux)
start "" /b "%PYTHON_VENV%" start_admin.py

REM Attendre 1 seconde que le serveur démarre
timeout /t 1 /nobreak >nul 2>&1

REM Ouvrir le navigateur
start http://127.0.0.1:8000

REM Fermer immédiatement cette fenêtre
exit
