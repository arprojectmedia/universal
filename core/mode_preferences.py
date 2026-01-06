"""
╔════════════════════════════════════════════════════════════════════════════╗
║                                                                            ║
║                    MODE PREFERENCES - UNIVERSAL PRO                        ║
║              Stockage des préférences de mode par machine                  ║
║                                                                            ║
║  • Mode Lite / Supérieur / Prestige                                       ║
║  • Persistance par machine                                                ║
║  • Validation selon licence                                               ║
║                                                                            ║
╚════════════════════════════════════════════════════════════════════════════╝
"""

import json
from pathlib import Path
from typing import Dict, Optional, Tuple
from datetime import datetime

# ═══════════════════════════════════════════════════════════════════════════
# CONFIGURATION
# ═══════════════════════════════════════════════════════════════════════════

MODE_PREFS_FILE = Path(__file__).parent.parent / "mode_preferences.json"

VALID_MODES = ["Lite", "Supérieur", "Prestige", "Superior"]  # Superior = alias de Supérieur
DEFAULT_MODE = "Prestige"

# ═══════════════════════════════════════════════════════════════════════════
# STORAGE
# ═══════════════════════════════════════════════════════════════════════════

def load_mode_preferences() -> Dict[str, Dict[str, str]]:
    """
    Charger les préférences de mode depuis le fichier JSON
    
    Returns:
        {machine_id: {"mode": "Prestige", "updated_at": "2025-11-26T..."}}
    """
    if not MODE_PREFS_FILE.exists():
        return {}
    
    try:
        with open(MODE_PREFS_FILE, 'r', encoding='utf-8') as f:
            return json.load(f)
    except Exception as e:
        print(f"[MODE_PREFS] ⚠ Erreur chargement: {e}")
        return {}

def save_mode_preferences(prefs: Dict[str, Dict[str, str]]) -> bool:
    """
    Sauvegarder les préférences de mode dans le fichier JSON
    
    Returns:
        True si succès
    """
    try:
        with open(MODE_PREFS_FILE, 'w', encoding='utf-8') as f:
            json.dump(prefs, f, indent=2)
        return True
    except Exception as e:
        print(f"[MODE_PREFS] ⚠ Erreur sauvegarde: {e}")
        return False

# ═══════════════════════════════════════════════════════════════════════════
# MODE MANAGEMENT
# ═══════════════════════════════════════════════════════════════════════════

def normalize_mode(mode: str) -> str:
    """
    Normaliser le nom du mode (Superior → Supérieur)
    
    Args:
        mode: Nom du mode
    
    Returns:
        Nom normalisé
    """
    if mode == "Superior":
        return "Supérieur"
    return mode

def get_mode(machine_id: str) -> str:
    """
    Récupérer le mode actuel pour une machine
    
    Args:
        machine_id: ID de la machine
    
    Returns:
        Mode actuel (Lite/Supérieur/Prestige)
    """
    prefs = load_mode_preferences()
    
    if machine_id in prefs:
        return prefs[machine_id].get("mode", DEFAULT_MODE)
    
    return DEFAULT_MODE

def set_mode(machine_id: str, mode: str) -> Tuple[bool, str]:
    """
    Définir le mode pour une machine
    
    Args:
        machine_id: ID de la machine
        mode: Mode à définir (Lite/Supérieur/Prestige/Superior)
    
    Returns:
        (success, message)
    """
    try:
        # Normaliser le mode
        mode = normalize_mode(mode)
        
        # Valider le mode
        if mode not in ["Lite", "Supérieur", "Prestige"]:
            return False, f"Mode invalide: {mode}. Modes autorisés: Lite, Supérieur, Prestige"
        
        # Charger les préférences
        prefs = load_mode_preferences()
        
        # Mettre à jour
        prefs[machine_id] = {
            "mode": mode,
            "updated_at": datetime.now().isoformat()
        }
        
        # Sauvegarder
        if save_mode_preferences(prefs):
            return True, f"Mode changé vers {mode} avec succès"
        else:
            return False, "Erreur lors de la sauvegarde du mode"
            
    except Exception as e:
        return False, f"Erreur changement de mode: {str(e)}"

def validate_mode_for_license(mode: str, license_data: Optional[Dict] = None) -> Tuple[bool, str]:
    """
    Valider si le mode est autorisé pour cette licence
    
    Args:
        mode: Mode à valider
        license_data: Données de licence (optionnel)
    
    Returns:
        (authorized, message)
    """
    # Pour l'instant, tous les modes sont autorisés
    # À l'avenir, on pourra limiter selon le type de licence:
    # - Lite: Toujours disponible
    # - Supérieur: Licence Standard ou supérieure
    # - Prestige: Licence Premium uniquement
    
    mode = normalize_mode(mode)
    
    if mode not in ["Lite", "Supérieur", "Prestige"]:
        return False, f"Mode invalide: {mode}"
    
    # TODO: Ajouter validation selon license_data si nécessaire
    # if license_data:
    #     license_type = license_data.get("type", "standard")
    #     if mode == "Prestige" and license_type != "premium":
    #         return False, "Le mode Prestige nécessite une licence Premium"
    
    return True, "Mode autorisé"
