#!/usr/bin/env python3
"""Test simple du moteur d'automations"""

from core.automation_engine import get_automation_engine

print("="*70)
print("TEST AUTOMATION ENGINE")
print("="*70)

# Test 1: Initialisation
print("\n[TEST 1] Initialisation du moteur...")
engine = get_automation_engine()
print("✅ Moteur initialisé")

# Test 2: Exécution des automations
print("\n[TEST 2] Exécution des automations...")
result = engine.run_all_automations()
print(f"✅ Success: {result['success']}")
print(f"✅ Automations exécutées: {result['automations_run']}")
print(f"✅ Notifications générées: {result['notifications_generated']}")

# Test 3: Récupération du statut
print("\n[TEST 3] Récupération du statut...")
status = engine.get_status()
print(f"✅ Automations actives: {len(status['automations'])}")
print(f"✅ Total notifications: {status['total_notifications']}")

# Test 4: Affichage des notifications
print("\n[TEST 4] Liste des notifications:")
notifications = engine.get_notifications()
if notifications:
    for notif in notifications:
        print(f"  [{notif['priority'].upper()}] {notif['title']}")
        print(f"    {notif['message']}")
else:
    print("  ℹ️ Aucune notification générée (système OK)")

print("\n" + "="*70)
print("TESTS TERMINÉS ✅")
print("="*70)
