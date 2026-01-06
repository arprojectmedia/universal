# Script de test pour vérifier la gestion de la clé OpenAI
# Ce script permet de tester sans modifier le fichier .env principal

import os
import sys

# Simuler une vraie clé OpenAI pour les tests
os.environ['OPENAI_API_KEY'] = 'sk-proj-test-key-for-testing-only-1234567890abcdefghijklmnopqrstuvwxyz'

# Importer les fonctions du script principal
sys.path.insert(0, os.path.dirname(__file__))

print("=" * 60)
print("TEST : Verification de la gestion de la cle OpenAI")
print("=" * 60)

try:
    from dotenv import load_dotenv
    load_dotenv(override=True)
    
    # Test 1 : Vérifier le chargement
    api_key = os.getenv('OPENAI_API_KEY')
    print(f"\n[TEST 1] Cle chargee : {api_key[:20]}..." if api_key else "[TEST 1] ECHEC : Aucune cle")
    
    # Test 2 : Vérifier que ce n'est pas le placeholder
    if api_key == "votre_cle_openai_ici":
        print("[TEST 2] ECHEC : Placeholder detecte")
    else:
        print("[TEST 2] OK : Cle valide detectee (pas un placeholder)")
    
    # Test 3 : Vérifier le format
    if api_key and api_key.startswith('sk-'):
        print("[TEST 3] OK : Format de cle OpenAI correct (commence par 'sk-')")
    else:
        print("[TEST 3] ATTENTION : La cle ne commence pas par 'sk-'")
    
    print("\n" + "=" * 60)
    print("RESULTAT : Tests termines")
    print("=" * 60)
    
except Exception as e:
    print(f"\n[ERREUR] Exception lors des tests : {e}")
    sys.exit(1)
