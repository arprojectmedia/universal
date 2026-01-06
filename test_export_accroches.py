#!/usr/bin/env python3
"""
Test de la fonction export_accroches_client()
"""

import sys
import os

# Importer depuis le module dédié
from export_accroches import export_accroches_client, export_accroches_client_from_session

print("🧪 Test export_accroches_client()")
print("=" * 60)

# Test 1 : Appel direct
print("\n📝 Test 1 : Appel direct avec paramètres")
print("-" * 60)

test_dir = "C:/Users/alexa/PyCharmMiscProject/temp/test_export"

result = export_accroches_client(
    client_name="Restaurant Vitalisoire",
    mode="supérieur",
    tonalite="emotionnel",
    reseau="Instagram",
    format_type="Post",
    phrase_accroche="Découvrez une expérience culinaire unique dans un cadre exceptionnel 🍽️",
    hashtags=["cuisine", "gastronomie", "restaurant", "foodlover", "thonon"],
    export_dir=test_dir
)

if result:
    print(f"\n✅ Test 1 réussi : {result}")
    
    # Lire et afficher le contenu
    print("\n📄 Contenu du fichier généré :")
    print("-" * 60)
    with open(result, 'r', encoding='utf-8') as f:
        print(f.read())
else:
    print("❌ Test 1 échoué")

# Test 2 : Depuis session data
print("\n" + "=" * 60)
print("📝 Test 2 : Depuis données de session JSON")
print("-" * 60)

session_data = {
    'client': 'Restaurant Vitalisoire',
    'mode': 'prestige',
    'tonalite': 'inspirationnel',
    'reseau': 'TikTok',
    'format': 'Reel',
    'phrase_ia': 'Une cuisine qui raconte une histoire, des saveurs qui éveillent les sens 🌟',
    'hashtags': ['tiktokfood', 'restaurant', 'gastronomie', 'hautesavoie', 'lacleman']
}

test_dir2 = "C:/Users/alexa/PyCharmMiscProject/temp/test_export2"

result2 = export_accroches_client_from_session(
    session_data=session_data,
    export_dir=test_dir2
)

if result2:
    print(f"\n✅ Test 2 réussi : {result2}")
    
    # Lire et afficher le contenu
    print("\n📄 Contenu du fichier généré :")
    print("-" * 60)
    with open(result2, 'r', encoding='utf-8') as f:
        print(f.read())
else:
    print("❌ Test 2 échoué")

# Résumé
print("\n" + "=" * 60)
print("📊 RÉSUMÉ DES TESTS")
print("=" * 60)
print(f"Test 1 (Appel direct)    : {'✅ PASS' if result else '❌ FAIL'}")
print(f"Test 2 (Session data)    : {'✅ PASS' if result2 else '❌ FAIL'}")

if result and result2:
    print("\n🎉 Tous les tests réussis !")
    print(f"\nFichiers créés :")
    print(f"  - {result}")
    print(f"  - {result2}")
else:
    print("\n⚠️  Certains tests ont échoué")
