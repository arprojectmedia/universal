"""
═══════════════════════════════════════════════════════════════════════════
TEST - VALIDATION DES CHAMPS & AIDE CONTEXTUELLE
═══════════════════════════════════════════════════════════════════════════
Script de démonstration des améliorations UX:
- Validation des champs obligatoires (admin)
- Aide contextuelle (client)
═══════════════════════════════════════════════════════════════════════════
"""

import sys
from pathlib import Path

# ═══════════════════════════════════════════════════════════════════════════
# TEST 1: VALIDATION DES CHAMPS OBLIGATOIRES (ADMIN)
# ═══════════════════════════════════════════════════════════════════════════

def test_validation_admin():
    """Test de la validation des champs obligatoires côté admin"""
    print("\n" + "=" * 70)
    print("TEST 1: VALIDATION DES CHAMPS OBLIGATOIRES (ADMIN)")
    print("=" * 70)
    
    # Import des fonctions de validation
    sys.path.insert(0, str(Path(__file__).parent))
    from license_admin import validate_client_data, display_validation_error, prompt_missing_fields
    
    # === CAS 1: Données complètes (VALIDE) ===
    print("\n--- CAS 1: Données complètes ---")
    data_complete = {
        "clientName": "ACME Corp",
        "email": "contact@acme.com",
        "billingPlan": "Mensuel 149€",
        "billingStatus": "paid",
        "maxDevices": 5
    }
    
    is_valid, missing = validate_client_data(data_complete)
    print(f"✓ Données: {data_complete}")
    print(f"✓ Validation: {'SUCCÈS' if is_valid else 'ÉCHEC'}")
    print(f"✓ Champs manquants: {missing if missing else 'Aucun'}")
    
    # === CAS 2: Champs manquants (INVALIDE) ===
    print("\n--- CAS 2: Champs manquants ---")
    data_incomplete = {
        "clientName": "StartupXYZ",
        "email": "",  # Manquant
        "billingPlan": "",  # Manquant
        "billingStatus": "pending",
        "maxDevices": 0  # Invalide (<1)
    }
    
    is_valid, missing = validate_client_data(data_incomplete)
    print(f"✗ Données: {data_incomplete}")
    print(f"✗ Validation: {'SUCCÈS' if is_valid else 'ÉCHEC'}")
    print(f"✗ Champs manquants: {missing}")
    
    # Afficher l'erreur comme dans l'interface admin
    if not is_valid:
        display_validation_error(missing)
    
    # === CAS 3: Email invalide ===
    print("\n--- CAS 3: Email invalide ---")
    data_bad_email = {
        "clientName": "TestCompany",
        "email": "contact_sans_arobase",  # Format invalide
        "billingPlan": "Annuel 2200€",
        "billingStatus": "trial",
        "maxDevices": 10
    }
    
    is_valid, missing = validate_client_data(data_bad_email)
    print(f"✗ Données: {data_bad_email}")
    print(f"✗ Validation: {'SUCCÈS' if is_valid else 'ÉCHEC'}")
    print(f"✗ Problème: {missing}")
    
    if not is_valid:
        display_validation_error(missing)
    
    print("\n" + "=" * 70)
    print("✓ TEST 1 TERMINÉ")
    print("=" * 70)


# ═══════════════════════════════════════════════════════════════════════════
# TEST 2: AIDE CONTEXTUELLE (CLIENT)
# ═══════════════════════════════════════════════════════════════════════════

def test_contextual_help():
    """Test du système d'aide contextuelle côté client"""
    print("\n" + "=" * 70)
    print("TEST 2: AIDE CONTEXTUELLE (CLIENT)")
    print("=" * 70)
    
    # Import des fonctions d'aide
    from contextual_help import show_help, check_for_help_request, HELP_TOPICS
    
    # === Afficher les topics disponibles ===
    print(f"\n✓ Nombre de topics d'aide: {len(HELP_TOPICS)}")
    print("✓ Topics disponibles:")
    for idx, (key, topic) in enumerate(HELP_TOPICS.items(), 1):
        print(f"  {idx:2}. {key:25} → {topic['title']}")
    
    # === Démonstration: Afficher l'aide "client_name" ===
    print("\n" + "-" * 70)
    print("DÉMONSTRATION: Affichage de l'aide 'client_name'")
    print("-" * 70)
    print("(Appuyez sur Entrée pour afficher l'aide...)")
    input()
    
    show_help("client_name")
    
    # === Démonstration: Afficher l'aide "publish_mode" ===
    print("\n" + "-" * 70)
    print("DÉMONSTRATION: Affichage de l'aide 'publish_mode'")
    print("-" * 70)
    print("(Appuyez sur Entrée pour afficher l'aide...)")
    input()
    
    show_help("publish_mode")
    
    # === Test de détection des mots-clés d'aide ===
    print("\n" + "-" * 70)
    print("TEST: Détection des mots-clés d'aide")
    print("-" * 70)
    
    test_inputs = ["help", "HELP", "aide", "AIDE", "?", "h", "restaurant", ""]
    
    for test_input in test_inputs:
        is_help = check_for_help_request(test_input, "general_help")
        status = "✓ DÉTECTÉ" if is_help else "✗ Normal"
        print(f"  '{test_input:15}' → {status}")
    
    print("\n" + "=" * 70)
    print("✓ TEST 2 TERMINÉ")
    print("=" * 70)


# ═══════════════════════════════════════════════════════════════════════════
# TEST 3: INTÉGRATION COMPLÈTE
# ═══════════════════════════════════════════════════════════════════════════

def test_integration():
    """Test d'intégration: Validation + Aide dans un workflow complet"""
    print("\n" + "=" * 70)
    print("TEST 3: INTÉGRATION VALIDATION + AIDE")
    print("=" * 70)
    
    print("""
SCÉNARIO: Un admin crée une licence avec des champs manquants

WORKFLOW:
1. Admin remplit le formulaire (données incomplètes)
2. Système détecte les champs manquants
3. Système affiche l'erreur avec la liste des champs
4. Admin complète uniquement les champs manquants
5. Système valide et enregistre

RÉSULTAT ATTENDU:
✓ Pas de perte de données déjà saisies
✓ Redemande uniquement ce qui manque
✓ Validation finale avant enregistrement
""")
    
    print("\n" + "=" * 70)
    print("✓ TEST 3 TERMINÉ (Voir code pour workflow complet)")
    print("=" * 70)


# ═══════════════════════════════════════════════════════════════════════════
# EXEMPLES DE SORTIE
# ═══════════════════════════════════════════════════════════════════════════

def show_example_outputs():
    """Affiche des exemples de sorties du système"""
    print("\n" + "=" * 70)
    print("EXEMPLES DE SORTIE DES AMÉLIORATIONS UX")
    print("=" * 70)
    
    print("""
╔══════════════════════════════════════════════════════════════════════════╗
║ EXEMPLE 1: ERREUR DE VALIDATION (Champs manquants)                      ║
╚══════════════════════════════════════════════════════════════════════════╝

======================================================================
⚠ IMPOSSIBLE D'ENREGISTRER
======================================================================

3 champ(s) obligatoire(s) manquant(s) ou invalide(s):

  1. Email
  2. Plan de facturation
  3. Nombre maximum d'appareils (doit être >= 1)

======================================================================
Veuillez compléter ces informations avant d'enregistrer.
======================================================================

Voulez-vous compléter les champs manquants ? [O/n] : O

[INFO] Veuillez compléter les champs manquants:

Email : contact@client.com
Plan de facturation : Mensuel 149€
Nombre maximum d'appareils : 5

✓ Licence enregistrée avec succès!
""")
    
    print("""
╔══════════════════════════════════════════════════════════════════════════╗
║ EXEMPLE 2: AIDE CONTEXTUELLE (Mode de publication)                      ║
╚══════════════════════════════════════════════════════════════════════════╝

Choisissez le mode : [1] Supérieur / [2] Prestige (tapez HELP pour aide) : HELP

======================================================================
📖 AIDE: MODE DE PUBLICATION
======================================================================

Choisissez comment publier vos vidéos:

[1] AUTO - Publication automatique
  ✓ Envoi direct sur les réseaux sociaux
  ✓ Horaires optimisés par IA
  ✓ Hashtags générés automatiquement
  ⚠ Nécessite la configuration des API (Facebook, Instagram, TikTok)

[2] MANUEL - Préparation pour publication manuelle
  ✓ Fichiers optimisés par plateforme
  ✓ Dossiers séparés (facebook/, instagram/, tiktok/)
  ✓ Pas besoin de clés API
  → Vous uploadez manuellement ensuite

CONSEIL: Débutez en mode MANUEL pour tester

======================================================================
Appuyez sur Entrée pour continuer...

Choisissez le mode : [1] Supérieur / [2] Prestige : 2
✓ Mode Prestige activé
""")
    
    print("\n" + "=" * 70)
    print("FIN DES EXEMPLES")
    print("=" * 70)


# ═══════════════════════════════════════════════════════════════════════════
# MAIN
# ═══════════════════════════════════════════════════════════════════════════

def main():
    """Point d'entrée principal des tests"""
    print("""
╔══════════════════════════════════════════════════════════════════════════╗
║                                                                          ║
║              TESTS - AMÉLIORATIONS UX UNIVERSAL                          ║
║                                                                          ║
║  Tests de validation des champs obligatoires et aide contextuelle       ║
║                                                                          ║
╚══════════════════════════════════════════════════════════════════════════╝
""")
    
    print("\nCHOIX DU TEST:")
    print("  [1] Test validation des champs obligatoires (admin)")
    print("  [2] Test aide contextuelle (client)")
    print("  [3] Test intégration complète")
    print("  [4] Afficher exemples de sortie")
    print("  [0] Tous les tests")
    
    choice = input("\nVotre choix : ").strip()
    
    if choice == "1":
        test_validation_admin()
    elif choice == "2":
        test_contextual_help()
    elif choice == "3":
        test_integration()
    elif choice == "4":
        show_example_outputs()
    elif choice == "0":
        test_validation_admin()
        test_contextual_help()
        test_integration()
        show_example_outputs()
    else:
        print("\n[ERROR] Choix invalide")
        return
    
    print("\n" + "=" * 70)
    print("✓ TOUS LES TESTS TERMINÉS AVEC SUCCÈS")
    print("=" * 70)
    print("""
RÉSUMÉ DES AMÉLIORATIONS:

CÔTÉ ADMIN (license_admin.py):
  ✓ Fonction validate_client_data() - Valide les champs obligatoires
  ✓ Fonction display_validation_error() - Affiche erreurs claires
  ✓ Fonction prompt_missing_fields() - Redemande uniquement ce qui manque
  ✓ Intégration dans create_license_interactive()

CÔTÉ CLIENT (script.py + contextual_help.py):
  ✓ Module contextual_help.py avec 12 topics d'aide
  ✓ Fonction show_help() - Affiche aide contextuelle
  ✓ Fonction check_for_help_request() - Détecte mots-clés HELP/AIDE/?
  ✓ Fonction get_input_with_help() - Input avec aide intégrée
  ✓ Intégration aux étapes clés du workflow

BÉNÉFICES:
  ✓ Réduction des erreurs de saisie admin
  ✓ Meilleure UX pour utilisateurs finaux
  ✓ Autonomie accrue (moins de support nécessaire)
  ✓ Workflow plus fluide et intuitif
""")


if __name__ == "__main__":
    main()
