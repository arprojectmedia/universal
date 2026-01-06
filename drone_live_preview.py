"""
DroneLike Live Preview - PHASE 7
Mini-interface de prévisualisation en direct pour pilotage interactif.

Ce module permet d'afficher une fenêtre matplotlib qui se met à jour
en temps réel pendant le pilotage drone virtuel (PHASE 5/6).

Fonctionnalités:
- Initialisation fenêtre matplotlib (mode interactif)
- Mise à jour frame en temps réel (imshow + draw)
- Fermeture propre (plt.close)
- Gestion erreurs backend (headless, etc.)

IMPORTANT: Module optionnel - désactivable via flag ENABLE_DRONE_LIVE_PREVIEW.
"""

import os
import sys
from typing import Optional, Any
import numpy as np

# Import matplotlib avec gestion erreurs backend
try:
    import matplotlib
    matplotlib.use('TkAgg')  # Backend interactif (Windows/Linux/Mac)
    import matplotlib.pyplot as plt
    MATPLOTLIB_AVAILABLE = True
except ImportError:
    print("[UI][WARN] Matplotlib non disponible - Live preview désactivé")
    MATPLOTLIB_AVAILABLE = False
except Exception as e:
    print(f"[UI][WARN] Erreur initialisation matplotlib: {e}")
    MATPLOTLIB_AVAILABLE = False

# Import PIL pour charger PNG
try:
    from PIL import Image
    PIL_AVAILABLE = True
except ImportError:
    PIL_AVAILABLE = False


# ============================================================================
# ÉTAT GLOBAL LIVE PREVIEW
# ============================================================================

class LivePreviewState:
    """État global de la fenêtre live preview."""
    
    def __init__(self):
        self.active = False  # Preview actuellement active
        self.figure = None  # Figure matplotlib
        self.axis = None  # Axes matplotlib
        self.image_plot = None  # Image plot (imshow)
        self.backend_available = MATPLOTLIB_AVAILABLE
        self.failed_once = False  # Si échec, désactiver pour session
    
    def reset(self):
        """Réinitialise état."""
        self.active = False
        self.figure = None
        self.axis = None
        self.image_plot = None


# Instance globale
_preview_state = LivePreviewState()


# ============================================================================
# INITIALISATION FENÊTRE
# ============================================================================

def init_live_preview_window(title: str = "DroneLike Live Preview",
                             width: int = 8, height: int = 6) -> bool:
    """
    Initialise fenêtre de prévisualisation live.
    
    Args:
        title: Titre fenêtre
        width: Largeur figure (inches)
        height: Hauteur figure (inches)
    
    Returns:
        bool: Succès initialisation
    """
    global _preview_state
    
    # Vérifications
    if not _preview_state.backend_available:
        print("[UI][WARN] Live preview non disponible, backend graphique indisponible")
        return False
    
    if _preview_state.failed_once:
        print("[UI][WARN] Live preview désactivé suite à erreur précédente")
        return False
    
    try:
        # Mode interactif matplotlib
        plt.ion()
        
        # Création figure
        _preview_state.figure = plt.figure(figsize=(width, height))
        _preview_state.figure.canvas.manager.set_window_title(title)
        
        # Axes
        _preview_state.axis = _preview_state.figure.add_subplot(111)
        _preview_state.axis.set_title("Position actuelle drone virtuel")
        _preview_state.axis.axis('off')  # Masquer axes
        
        # Image placeholder (noir)
        placeholder = np.zeros((480, 640, 3), dtype=np.uint8)
        _preview_state.image_plot = _preview_state.axis.imshow(placeholder)
        
        # Affichage initial
        plt.draw()
        plt.pause(0.001)
        
        _preview_state.active = True
        print(f"[UI] Live preview activé (matplotlib) - Fenêtre: {title}")
        return True
        
    except Exception as e:
        print(f"[UI][ERR] Erreur initialisation live preview: {e}")
        _preview_state.failed_once = True
        _preview_state.active = False
        return False


# ============================================================================
# MISE À JOUR FRAME
# ============================================================================

def update_live_preview(image_source: Any, frame_number: Optional[int] = None) -> bool:
    """
    Met à jour la fenêtre avec nouvelle frame.
    
    Args:
        image_source: Peut être:
            - Chemin PNG (str)
            - Array numpy (H, W, 3)
            - Image PIL
        frame_number: Numéro frame (optionnel, pour logs)
    
    Returns:
        bool: Succès mise à jour
    """
    global _preview_state
    
    # Vérifications
    if not _preview_state.active:
        return False
    
    if _preview_state.failed_once:
        return False
    
    try:
        # Conversion image source → array numpy
        if isinstance(image_source, str):
            # Chemin PNG
            if not os.path.exists(image_source):
                print(f"[UI][WARN] Frame non trouvée: {image_source}")
                return False
            
            if PIL_AVAILABLE:
                img = Image.open(image_source)
                image_array = np.array(img)
            else:
                # Fallback: matplotlib peut charger PNG directement
                image_array = plt.imread(image_source)
                
        elif isinstance(image_source, np.ndarray):
            # Array numpy direct
            image_array = image_source
            
        elif PIL_AVAILABLE and isinstance(image_source, Image.Image):
            # Image PIL
            image_array = np.array(image_source)
            
        else:
            print(f"[UI][WARN] Type image non supporté: {type(image_source)}")
            return False
        
        # Mise à jour image plot
        _preview_state.image_plot.set_data(image_array)
        
        # Mise à jour titre avec numéro frame
        if frame_number is not None:
            _preview_state.axis.set_title(f"Frame {frame_number} - Position drone virtuel")
        
        # Rafraîchissement fenêtre
        plt.draw()
        plt.pause(0.001)  # Micro-pause pour update
        
        if frame_number is not None:
            print(f"[UI] Frame live mise à jour: {frame_number}")
        else:
            print("[UI] Frame live mise à jour")
        
        return True
        
    except Exception as e:
        print(f"[UI][ERR] Erreur mise à jour live preview: {e}")
        # Désactiver pour cette session si erreur critique
        _preview_state.failed_once = True
        _preview_state.active = False
        return False


# ============================================================================
# FERMETURE PROPRE
# ============================================================================

def close_live_preview() -> None:
    """
    Ferme proprement la fenêtre de prévisualisation.
    """
    global _preview_state
    
    if not _preview_state.active:
        return
    
    try:
        if _preview_state.figure is not None:
            plt.close(_preview_state.figure)
        
        # Désactiver mode interactif
        plt.ioff()
        
        print("[UI] Live preview fermé proprement")
        
    except Exception as e:
        print(f"[UI][WARN] Erreur fermeture live preview: {e}")
    
    finally:
        _preview_state.reset()


# ============================================================================
# UTILITAIRES
# ============================================================================

def is_live_preview_active() -> bool:
    """
    Retourne si la preview est actuellement active.
    
    Returns:
        bool: Preview active
    """
    return _preview_state.active


def is_live_preview_available() -> bool:
    """
    Retourne si la preview est disponible (backend OK).
    
    Returns:
        bool: Backend disponible
    """
    return _preview_state.backend_available and not _preview_state.failed_once


# ============================================================================
# WRAPPER SÉCURISÉ
# ============================================================================

def safe_update_live_preview(image_source: Any, frame_number: Optional[int] = None) -> None:
    """
    Wrapper sécurisé pour update_live_preview.
    Ne lève jamais d'exception (pour ne pas interrompre pilotage).
    
    Args:
        image_source: Source image (PNG path, array, PIL)
        frame_number: Numéro frame (optionnel)
    """
    try:
        update_live_preview(image_source, frame_number)
    except Exception as e:
        # Absorber toutes les erreurs silencieusement
        # (déjà loggé dans update_live_preview)
        pass


# ============================================================================
# TESTS ET VALIDATION
# ============================================================================

if __name__ == "__main__":
    print("=== Test DroneLike Live Preview - PHASE 7 ===")
    print("Module de prévisualisation en direct")
    print()
    
    print("Backend matplotlib:", "✓ Disponible" if MATPLOTLIB_AVAILABLE else "✗ Indisponible")
    print("Backend PIL:", "✓ Disponible" if PIL_AVAILABLE else "✗ Indisponible")
    print()
    
    # Test initialisation
    print("Test 1: Initialisation fenêtre...")
    success = init_live_preview_window("Test Preview")
    print("Résultat:", "✓ OK" if success else "✗ Échec")
    print()
    
    if success:
        # Test mise à jour avec image test
        print("Test 2: Mise à jour avec image placeholder...")
        test_img = np.random.randint(0, 255, (480, 640, 3), dtype=np.uint8)
        update_live_preview(test_img, frame_number=1)
        print("→ Vérifiez qu'une fenêtre s'est ouverte")
        print()
        
        # Attente utilisateur
        input("Appuyez sur Entrée pour continuer...")
        
        # Test fermeture
        print("Test 3: Fermeture fenêtre...")
        close_live_preview()
        print("→ Fenêtre devrait être fermée")
    else:
        print("⚠ Tests interrompus (backend indisponible)")
    
    print()
    print("Tests terminés")
