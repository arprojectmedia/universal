#!/bin/bash

# ╔════════════════════════════════════════════════════════════════════════════╗
# ║                                                                            ║
# ║               CONFIGURATION MODE DÉVELOPPEUR - UNIVERSAL                   ║
# ║            Active UNIVERSAL_DEV_MODE=1 de façon permanente                ║
# ║                                                                            ║
# ╚════════════════════════════════════════════════════════════════════════════╝

echo ""
echo "═══════════════════════════════════════════════════════════════"
echo "🔧 CONFIGURATION MODE DÉVELOPPEUR UNIVERSAL"
echo "═══════════════════════════════════════════════════════════════"
echo ""

# Détecter le shell
SHELL_NAME=$(basename "$SHELL")
SHELL_RC=""

if [ "$SHELL_NAME" = "zsh" ]; then
    SHELL_RC="$HOME/.zshrc"
elif [ "$SHELL_NAME" = "bash" ]; then
    SHELL_RC="$HOME/.bashrc"
else
    SHELL_RC="$HOME/.profile"
fi

# Vérifier l'état actuel
CURRENT_VALUE="${UNIVERSAL_DEV_MODE:-}"

if [ "$CURRENT_VALUE" = "1" ]; then
    echo "✓ Mode développeur DÉJÀ ACTIVÉ"
    echo "  UNIVERSAL_DEV_MODE = $CURRENT_VALUE"
    echo ""
    echo "Pour désactiver:"
    echo "  Supprimer 'export UNIVERSAL_DEV_MODE=1' de $SHELL_RC"
    echo "  source $SHELL_RC"
else
    if [ -z "$CURRENT_VALUE" ]; then
        echo "Mode développeur actuellement: NON DÉFINI (installation automatique active)"
    else
        echo "Mode développeur actuellement: $CURRENT_VALUE (installation automatique active)"
    fi
    echo ""
    
    echo "───────────────────────────────────────────────────────────────"
    echo "📋 EFFET DU MODE DÉVELOPPEUR:"
    echo "  ✓ Désactive l'installation automatique des packages Premium"
    echo "  ✓ Pipeline léger et rapide"
    echo "  ✓ Contrôle total des dépendances"
    echo "  ✓ Idéal pour développement et debug"
    echo ""
    echo "  ⚠ Les clients ne doivent PAS activer ce mode"
    echo "───────────────────────────────────────────────────────────────"
    echo ""
    
    read -p "Activer le mode développeur ? (O/N): " confirmation
    
    if [ "$confirmation" = "O" ] || [ "$confirmation" = "o" ] || [ "$confirmation" = "Y" ] || [ "$confirmation" = "y" ]; then
        # Vérifier si déjà présent dans le fichier RC
        if grep -q "UNIVERSAL_DEV_MODE" "$SHELL_RC" 2>/dev/null; then
            echo ""
            echo "⚠ Variable déjà présente dans $SHELL_RC"
            echo "  Mise à jour de la valeur..."
            
            # Créer une sauvegarde
            cp "$SHELL_RC" "${SHELL_RC}.backup.$(date +%Y%m%d_%H%M%S)"
            
            # Remplacer la ligne existante
            sed -i.tmp 's/^export UNIVERSAL_DEV_MODE=.*/export UNIVERSAL_DEV_MODE=1/' "$SHELL_RC"
            rm -f "${SHELL_RC}.tmp"
        else
            # Ajouter la variable
            echo "" >> "$SHELL_RC"
            echo "# Universal Development Mode (Phase P7.4)" >> "$SHELL_RC"
            echo "export UNIVERSAL_DEV_MODE=1" >> "$SHELL_RC"
        fi
        
        # Mettre à jour la session actuelle
        export UNIVERSAL_DEV_MODE=1
        
        echo ""
        echo "═══════════════════════════════════════════════════════════════"
        echo "✓ MODE DÉVELOPPEUR ACTIVÉ AVEC SUCCÈS"
        echo "═══════════════════════════════════════════════════════════════"
        echo ""
        echo "Configuration appliquée:"
        echo "  • Variable: UNIVERSAL_DEV_MODE=1"
        echo "  • Fichier: $SHELL_RC"
        echo "  • Session actuelle: Activé"
        echo ""
        echo "⚠ IMPORTANT: Exécutez 'source $SHELL_RC' ou ouvrez un nouveau terminal"
        echo ""
        
        # Vérifier l'installation
        echo "───────────────────────────────────────────────────────────────"
        echo "🧪 VÉRIFICATION:"
        echo ""
        echo "Test dans la session actuelle..."
        
        if command -v python3 &> /dev/null; then
            PYTHON_CMD="python3"
        else
            PYTHON_CMD="python"
        fi
        
        TEST_OUTPUT=$($PYTHON_CMD core/premium_installer.py test 2>&1 | grep "Mode développeur")
        
        if echo "$TEST_OUTPUT" | grep -q "True"; then
            echo "✓ Mode développeur détecté correctement"
        else
            echo "⚠ Exécutez 'source $SHELL_RC' pour appliquer les changements"
        fi
        
        echo ""
        echo "───────────────────────────────────────────────────────────────"
        echo "📖 COMMANDES UTILES:"
        echo ""
        echo "Vérifier le mode actif:"
        echo "  echo \$UNIVERSAL_DEV_MODE"
        echo ""
        echo "Désactiver temporairement:"
        echo "  unset UNIVERSAL_DEV_MODE"
        echo ""
        echo "Désactiver définitivement:"
        echo "  Supprimer 'export UNIVERSAL_DEV_MODE=1' de $SHELL_RC"
        echo "  source $SHELL_RC"
        echo ""
        echo "Tester l'installation automatique (mode client):"
        echo "  UNIVERSAL_DEV_MODE=0 python demo_premium_installer.py"
        echo ""
        echo "═══════════════════════════════════════════════════════════════"
        
    else
        echo ""
        echo "❌ Configuration annulée"
        echo ""
        echo "Pour activer manuellement:"
        echo "  echo 'export UNIVERSAL_DEV_MODE=1' >> $SHELL_RC"
        echo "  source $SHELL_RC"
        echo ""
    fi
fi

echo ""
echo "═══════════════════════════════════════════════════════════════"
echo "Pour plus d'informations:"
echo "  → GUIDE_AUTO_INSTALLATION_PREMIUM.md"
echo "  → PHASE_P7_4_COMPLETE.md"
echo "═══════════════════════════════════════════════════════════════"
echo ""
