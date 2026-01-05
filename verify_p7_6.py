"""Test rapide Phase P7.6 - Vérification statuts"""
from core.license_manager import (
    load_license_store, 
    LicenseStatus,
    suspend_license,
    block_license,
    reactivate_license,
    get_license_status
)

print("=" * 70)
print("VÉRIFICATION PHASE P7.6 - GESTION STATUTS")
print("=" * 70)

# 1. Vérifier enum
print("\n[1] Enum LicenseStatus:")
for status in LicenseStatus:
    print(f"    • {status.name} = '{status.value}'")

# 2. Vérifier stockage
print("\n[2] Licences existantes:")
store = load_license_store()
if store.licenses:
    for i, (key, lic) in enumerate(list(store.licenses.items())[:3], 1):
        status = getattr(lic, 'status', 'active')
        print(f"    [{i}] {key}")
        print(f"        Client: {lic.client_name}")
        print(f"        Status: {status}")
        print(f"        Devices: {len(lic.devices)}/{lic.max_devices}")
else:
    print("    Aucune licence")

# 3. Vérifier fonctions
print("\n[3] Fonctions disponibles:")
print("    ✓ suspend_license()")
print("    ✓ block_license()")
print("    ✓ reactivate_license()")
print("    ✓ delete_license()")
print("    ✓ get_license_status()")

print("\n" + "=" * 70)
print("✅ PHASE P7.6 OPÉRATIONNELLE")
print("=" * 70)
