"""
QUICK START - Mode Prestige avec Drone-Like Vision
===================================================

Installation : Aucune (déjà intégré dans Prestige/)

Usage rapide :
--------------

1. Import basique :

    from Prestige import create_prestige_mode
    
    prestige = create_prestige_mode()
    # → DroneLike Vision activé automatiquement


2. Activation conditionnelle (feature flag) :

    from Prestige import ModePrestige
    
    prestige = ModePrestige()
    
    if prestige.settings.get("DRONELIKE_ENABLED", True):
        prestige.activate_drone_like_vision()
    
    # Vérifier le statut :
    print(prestige.get_status())


3. Configuration personnalisée :

    prestige = create_prestige_mode({
        "DRONELIKE_ENABLED": True,
        "SATELLITE_ENABLED": False,
        "INTRO_ENABLED": True
    })


4. Variables d'environnement (PowerShell) :

    $env:DRONELIKE_ENABLED = "false"
    & python your_script.py


Feature Flags disponibles :
----------------------------

    DRONELIKE_ENABLED   = True   # Sous-système DroneLike Vision
    SATELLITE_ENABLED   = True   # Transitions satellite→drone
    INTRO_ENABLED       = True   # Intro cinématique
    WATERMARK_ENABLED   = False  # Watermark client


Tests :
-------

    # Test panneau de contrôle
    cd universal/Prestige
    python ModePrestige.py
    
    # Test intégration
    python example_integration.py
    
    # Test sous-système DroneLikeVision
    cd DroneLikeVision/tests
    python test_smoke.py


API rapide :
------------

    prestige = create_prestige_mode()
    
    # Activer/désactiver
    prestige.activate_drone_like_vision()
    prestige.deactivate_drone_like_vision()
    
    # Statut
    status = prestige.get_status()
    # → {'dronelike_active': True, ...}
    
    # Configuration
    prestige.settings.get("DRONELIKE_ENABLED", True)
    prestige.settings.set("DRONELIKE_ENABLED", False)


Documentation complète :
------------------------

    README_MODEPRESTIGE.md        # Guide complet
    DELIVERY_MODEPRESTIGE.md      # Résumé de livraison
    example_integration.py        # Exemples d'intégration


Dépannage :
-----------

    Q: DroneLike Vision non disponible ?
    A: Vérifier que DroneLikeVision/DroneLikeCore.py existe
       et que numpy est installé
    
    Q: Feature flag ignoré ?
    A: Priorité = env var > settings_dict > defaults
       Vérifier les variables d'environnement
    
    Q: Import Error "No module named 'Prestige'" ?
    A: Ajouter le parent au path Python :
       sys.path.insert(0, str(Path(__file__).parent.parent))


Code minimum :
--------------

    from Prestige import create_prestige_mode
    
    # Une seule ligne suffit !
    prestige = create_prestige_mode()
    
    # DroneLike Vision est maintenant actif
    # prestige.get_status()['dronelike_active'] == True


Contact/Support :
-----------------

    Documentation : README_MODEPRESTIGE.md
    Exemples      : example_integration.py
    Tests         : ModePrestige.py (standalone)
"""

if __name__ == "__main__":
    print(__doc__)
