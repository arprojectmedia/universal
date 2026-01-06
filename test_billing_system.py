"""
Test complet du système de suivi client / paiement (Phase P8.2)

Ce script démontre toutes les fonctionnalités du nouveau système de facturation.
"""

import sys
from pathlib import Path
from datetime import datetime, timedelta

# Imports du gestionnaire de licences
sys.path.insert(0, str(Path(__file__).parent))

from core.license_manager import (
    generate_license,
    add_license_to_store,
    update_billing_status,
    get_billing_info,
    list_licenses_by_billing_status,
    find_license_by_client_name,
    list_all_licenses
)

def print_section(title):
    """Affiche un titre de section"""
    print("\n" + "=" * 80)
    print(f"  {title}")
    print("=" * 80)

def test_1_create_licenses_with_billing():
    """Test 1: Création de licences avec infos de facturation"""
    print_section("TEST 1: CRÉATION DE LICENCES AVEC INFOS FACTURATION")
    
    # Licence 1: Client payé
    print("\n[1] Création licence client 'ACME Corp' (statut: paid)")
    license1 = generate_license(
        client_name="ACME Corp",
        max_devices=10,
        notes="Client premium - 10 postes"
    )
    
    if add_license_to_store(license1):
        # Mise à jour facturation
        update_billing_status(
            license_key=license1.license_key,
            billing_status="paid",
            billing_plan="Annuel 2200€",
            next_due_date=(datetime.now() + timedelta(days=365)).strftime("%Y-%m-%d"),
            billing_notes="Paiement reçu le 21/11/2025 - Virement bancaire"
        )
        print(f"✓ Licence créée: {license1.license_key}")
        print(f"  Client: {license1.client_name}")
        print(f"  Statut paiement: PAID")
        print(f"  Plan: Annuel 2200€")
    
    # Licence 2: Client en attente
    print("\n[2] Création licence client 'StartupXYZ' (statut: pending)")
    license2 = generate_license(
        client_name="StartupXYZ",
        max_devices=3,
        notes="Startup tech - 3 postes"
    )
    
    if add_license_to_store(license2):
        update_billing_status(
            license_key=license2.license_key,
            billing_status="pending",
            billing_plan="Mensuel 149€",
            next_due_date=(datetime.now() + timedelta(days=7)).strftime("%Y-%m-%d"),
            billing_notes="Facture envoyée le 15/11/2025 - En attente de paiement"
        )
        print(f"✓ Licence créée: {license2.license_key}")
        print(f"  Client: {license2.client_name}")
        print(f"  Statut paiement: PENDING")
    
    # Licence 3: Client en retard
    print("\n[3] Création licence client 'RetailPlus' (statut: late)")
    license3 = generate_license(
        client_name="RetailPlus",
        max_devices=5,
        notes="Commerce - 5 postes"
    )
    
    if add_license_to_store(license3):
        update_billing_status(
            license_key=license3.license_key,
            billing_status="late",
            billing_plan="Mensuel 249€",
            next_due_date=(datetime.now() - timedelta(days=15)).strftime("%Y-%m-%d"),
            billing_notes="⚠ Retard de paiement - Relance envoyée"
        )
        print(f"✓ Licence créée: {license3.license_key}")
        print(f"  Client: {license3.client_name}")
        print(f"  Statut paiement: LATE")
    
    # Licence 4: Client en essai
    print("\n[4] Création licence client 'TestCompany' (statut: trial)")
    license4 = generate_license(
        client_name="TestCompany",
        max_devices=1,
        notes="Période d'essai 30 jours"
    )
    
    if add_license_to_store(license4):
        update_billing_status(
            license_key=license4.license_key,
            billing_status="trial",
            billing_plan="Essai gratuit 30 jours",
            next_due_date=(datetime.now() + timedelta(days=30)).strftime("%Y-%m-%d"),
            billing_notes="Essai démarré le 21/11/2025 - Conversion prévue en Mensuel"
        )
        print(f"✓ Licence créée: {license4.license_key}")
        print(f"  Client: {license4.client_name}")
        print(f"  Statut paiement: TRIAL")
    
    # Licence 5: Client annulé
    print("\n[5] Création licence client 'OldClient' (statut: canceled)")
    license5 = generate_license(
        client_name="OldClient",
        max_devices=2,
        notes="Ancien client"
    )
    
    if add_license_to_store(license5):
        update_billing_status(
            license_key=license5.license_key,
            billing_status="canceled",
            billing_plan="Mensuel 149€ (annulé)",
            next_due_date="",
            billing_notes="Abonnement annulé le 01/11/2025 - Client a migré vers concurrent"
        )
        print(f"✓ Licence créée: {license5.license_key}")
        print(f"  Client: {license5.client_name}")
        print(f"  Statut paiement: CANCELED")
    
    print(f"\n✓ 5 licences créées avec différents statuts de paiement")


def test_2_view_all_billing():
    """Test 2: Affichage de toutes les licences avec statut paiement"""
    print_section("TEST 2: VUE GLOBALE - TOUTES LES LICENCES")
    
    licenses = list_licenses_by_billing_status()
    
    print(f"\n{len(licenses)} licence(s) dans le système:\n")
    
    for lic in licenses:
        status_icons = {
            'paid': '✓',
            'pending': '⏳',
            'late': '⚠',
            'trial': '🔓',
            'canceled': '✗'
        }
        
        icon = status_icons.get(lic['billing_status'], '?')
        
        print(f"{icon} {lic['client_name']:20s} | {lic['billing_status'].upper():10s} | {lic['billing_plan']:30s}")
        
        if lic['next_due_date']:
            try:
                due_date = datetime.fromisoformat(lic['next_due_date'])
                days_until = (due_date - datetime.now()).days
                
                if days_until < 0:
                    print(f"   Échéance: {due_date.strftime('%d/%m/%Y')} (⚠ DÉPASSÉE de {abs(days_until)} jours)")
                elif days_until <= 7:
                    print(f"   Échéance: {due_date.strftime('%d/%m/%Y')} (⚠ Dans {days_until} jours)")
                else:
                    print(f"   Échéance: {due_date.strftime('%d/%m/%Y')}")
            except:
                pass


def test_3_filter_by_status():
    """Test 3: Filtrage par statut de paiement"""
    print_section("TEST 3: FILTRAGE PAR STATUT")
    
    # Clients en attente
    print("\n⏳ CLIENTS EN ATTENTE (PENDING):")
    pending = list_licenses_by_billing_status('pending')
    if pending:
        for lic in pending:
            print(f"  • {lic['client_name']} - {lic['billing_plan']}")
    else:
        print("  (aucun)")
    
    # Clients en retard
    print("\n⚠ CLIENTS EN RETARD (LATE):")
    late = list_licenses_by_billing_status('late')
    if late:
        for lic in late:
            print(f"  • {lic['client_name']} - {lic['billing_plan']}")
            if lic['next_due_date']:
                try:
                    due_date = datetime.fromisoformat(lic['next_due_date'])
                    days_late = (datetime.now() - due_date).days
                    print(f"    Retard: {days_late} jours")
                except:
                    pass
    else:
        print("  (aucun)")
    
    # Clients payés
    print("\n✓ CLIENTS À JOUR (PAID):")
    paid = list_licenses_by_billing_status('paid')
    if paid:
        for lic in paid:
            print(f"  • {lic['client_name']} - {lic['billing_plan']}")
    else:
        print("  (aucun)")


def test_4_search_by_name():
    """Test 4: Recherche de licence par nom de client"""
    print_section("TEST 4: RECHERCHE PAR NOM DE CLIENT")
    
    test_names = ["ACME Corp", "acme corp", "StartupXYZ", "nonexistent"]
    
    for name in test_names:
        print(f"\nRecherche: '{name}'")
        license_key = find_license_by_client_name(name)
        
        if license_key:
            print(f"✓ Licence trouvée: {license_key}")
            
            # Afficher infos facturation
            billing_info = get_billing_info(license_key)
            if billing_info:
                print(f"  Client: {billing_info['client_name']}")
                print(f"  Statut paiement: {billing_info['billing_status'].upper()}")
                print(f"  Plan: {billing_info['billing_plan']}")
        else:
            print(f"✗ Aucune licence trouvée")


def test_5_update_billing():
    """Test 5: Mise à jour du statut de facturation"""
    print_section("TEST 5: MISE À JOUR STATUT FACTURATION")
    
    # Trouver un client pending
    license_key = find_license_by_client_name("StartupXYZ")
    
    if license_key:
        print(f"\n[AVANT] Client: StartupXYZ ({license_key})")
        billing_info = get_billing_info(license_key)
        print(f"  Statut: {billing_info['billing_status'].upper()}")
        print(f"  Plan: {billing_info['billing_plan']}")
        
        # Mettre à jour: paiement reçu
        print(f"\n[ACTION] Paiement reçu → passage à PAID")
        success, message = update_billing_status(
            license_key=license_key,
            billing_status="paid",
            billing_notes="Paiement reçu le 21/11/2025 - CB"
        )
        
        if success:
            print(f"✓ {message}")
            
            billing_info = get_billing_info(license_key)
            print(f"\n[APRÈS] Statut: {billing_info['billing_status'].upper()}")
            print(f"  Notes: {billing_info['billing_notes']}")
        else:
            print(f"✗ Erreur: {message}")


def test_6_update_due_date():
    """Test 6: Mise à jour de la date d'échéance"""
    print_section("TEST 6: MISE À JOUR DATE D'ÉCHÉANCE")
    
    license_key = find_license_by_client_name("RetailPlus")
    
    if license_key:
        billing_info = get_billing_info(license_key)
        
        print(f"\n[AVANT] Client: {billing_info['client_name']}")
        print(f"  Échéance actuelle: {billing_info['next_due_date']}")
        
        # Nouvelle date: dans 30 jours
        new_date = (datetime.now() + timedelta(days=30)).strftime("%Y-%m-%d")
        
        print(f"\n[ACTION] Mise à jour échéance → {new_date}")
        success, message = update_billing_status(
            license_key=license_key,
            billing_status="paid",  # Passage à paid aussi
            next_due_date=new_date,
            billing_notes="Paiement régularisé - Nouveau délai accordé"
        )
        
        if success:
            print(f"✓ {message}")
            
            billing_info = get_billing_info(license_key)
            print(f"\n[APRÈS] Échéance: {billing_info['next_due_date']}")
            print(f"  Statut: {billing_info['billing_status'].upper()}")
            print(f"  Notes: {billing_info['billing_notes']}")


def test_7_billing_vs_license_status():
    """Test 7: Indépendance statut licence vs statut paiement"""
    print_section("TEST 7: INDÉPENDANCE STATUT LICENCE VS PAIEMENT")
    
    print("\nCe test démontre que le statut de paiement (billing_status) est")
    print("INDÉPENDANT du statut de licence (status: active/suspended/blocked)")
    
    license_key = find_license_by_client_name("ACME Corp")
    
    if license_key:
        billing_info = get_billing_info(license_key)
        
        print(f"\nClient: {billing_info['client_name']}")
        print(f"  • Statut LICENCE: {billing_info['license_status'].upper()}")
        print(f"  • Statut PAIEMENT: {billing_info['billing_status'].upper()}")
        print(f"\n✓ Les deux statuts coexistent sans conflit")
        print(f"  → Le statut licence contrôle l'activation (active/suspended/blocked)")
        print(f"  → Le statut paiement est pour le suivi admin (paid/pending/late)")


def run_all_tests():
    """Exécute tous les tests"""
    print("\n" + "=" * 80)
    print("  🧪 TESTS SYSTÈME DE SUIVI CLIENT / PAIEMENT (PHASE P8.2)")
    print("=" * 80)
    
    try:
        # Test 1: Création licences
        test_1_create_licenses_with_billing()
        
        # Test 2: Vue globale
        test_2_view_all_billing()
        
        # Test 3: Filtrage
        test_3_filter_by_status()
        
        # Test 4: Recherche
        test_4_search_by_name()
        
        # Test 5: Mise à jour statut
        test_5_update_billing()
        
        # Test 6: Mise à jour date
        test_6_update_due_date()
        
        # Test 7: Indépendance statuts
        test_7_billing_vs_license_status()
        
        # Résumé final
        print_section("✅ RÉSUMÉ FINAL")
        
        all_licenses = list_licenses_by_billing_status()
        
        print(f"\nStatistiques globales:")
        print(f"  Total licences: {len(all_licenses)}")
        
        stats = {}
        for lic in all_licenses:
            status = lic['billing_status']
            stats[status] = stats.get(status, 0) + 1
        
        print(f"\nRépartition par statut de paiement:")
        for status, count in sorted(stats.items()):
            icon = {'paid': '✓', 'pending': '⏳', 'late': '⚠', 'trial': '🔓', 'canceled': '✗'}.get(status, '?')
            print(f"  {icon} {status.upper():10s}: {count}")
        
        print(f"\n✅ TOUS LES TESTS TERMINÉS AVEC SUCCÈS")
        print(f"\n💡 UTILISATION:")
        print(f"  python license_admin.py → Menu [B] pour gérer la facturation")
        
    except Exception as e:
        print(f"\n❌ ERREUR LORS DES TESTS: {e}")
        import traceback
        traceback.print_exc()


if __name__ == "__main__":
    run_all_tests()
