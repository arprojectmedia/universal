"""
╔═══════════════════════════════════════════════════════════════════════════╗
║                                                                           ║
║                    RETRY LOGIC - Logique de retry avec backoff            ║
║                                                                           ║
╚═══════════════════════════════════════════════════════════════════════════╝
"""

import time
import functools
from typing import Callable, Any

def retry_with_backoff(max_attempts: int = 3, initial_delay: float = 1.0,
                       backoff_factor: float = 2.0, max_delay: float = 60.0):
    """
    Décorateur pour retry avec exponential backoff
    
    Args:
        max_attempts: Nombre maximum de tentatives
        initial_delay: Délai initial en secondes
        backoff_factor: Facteur multiplicatif du délai
        max_delay: Délai maximum en secondes
    """
    def decorator(func: Callable) -> Callable:
        @functools.wraps(func)
        def wrapper(*args, **kwargs) -> Any:
            delay = initial_delay
            last_exception = None
            
            for attempt in range(max_attempts):
                try:
                    return func(*args, **kwargs)
                except Exception as e:
                    last_exception = e
                    if attempt < max_attempts - 1:
                        print(f"[RETRY] Attempt {attempt + 1}/{max_attempts} failed: {e}")
                        print(f"[RETRY] Waiting {delay}s before retry...")
                        time.sleep(delay)
                        delay = min(delay * backoff_factor, max_delay)
                    else:
                        print(f"[RETRY] All {max_attempts} attempts failed")
            
            raise last_exception
        
        return wrapper
    return decorator
