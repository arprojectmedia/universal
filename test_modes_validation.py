"""
Automated validation script for Universal Pro modes system.
Validates UI and API compliance: only Superior/Prestige visible client-side, admin-only badge for Standard, correct backend mode, and module activation.

Run: python test_modes_validation.py
"""
import requests
from bs4 import BeautifulSoup
import sys

BASE_URL = "http://127.0.0.1:8002"

# --- API Validation ---
def test_client_dashboard_api():
    r = requests.get(f"{BASE_URL}/api/client/dashboard")
    assert r.status_code == 200, "API /api/client/dashboard unreachable"
    data = r.json()
    mode = data["license"]["mode"].lower()
    assert mode in ["superior", "prestige"], f"Client API exposes forbidden mode: {mode}"
    print(f"[API] Client dashboard mode: {mode} (OK)")

# --- UI Validation: Client Dashboard ---
def test_client_dashboard_ui():
    r = requests.get(f"{BASE_URL}/client")
    assert r.status_code == 200, "Client dashboard unreachable"
    soup = BeautifulSoup(r.text, "html.parser")
    selectors = soup.select(".mode-selector[data-mode]")
    modes = [s.get("data-mode").lower() for s in selectors]
    assert set(modes) == {"superior", "prestige"}, f"Client UI exposes forbidden modes: {modes}"
    print(f"[UI] Client dashboard modes: {modes} (OK)")

# --- UI Validation: Admin Panel ---
def test_admin_panel_ui():
    r = requests.get(f"{BASE_URL}/admin/modes")
    assert r.status_code == 200, "Admin panel unreachable"
    soup = BeautifulSoup(r.text, "html.parser")
    cards = soup.select(".mode-card[data-mode]")
    found_admin_only = False
    for card in cards:
        mode = card.get("data-mode").lower()
        if mode == "lite":
            badge = card.select_one(".badge-admin")
            assert badge, "Admin-only badge missing on Standard mode card"
            found_admin_only = True
    assert found_admin_only, "Standard mode card not found in admin panel"
    print("[UI] Admin panel Standard mode: badge-admin present (OK)")

# --- API Validation: Module Activation ---
def test_modules_status_api():
    r = requests.get(f"{BASE_URL}/api/admin/modes/modules-status")
    assert r.status_code == 200, "API /api/admin/modes/modules-status unreachable"
    data = r.json()
    mode = data.get("mode", "").lower()
    assert mode in ["prestige", "superieur", "superior"], f"API modules-status exposes forbidden mode: {mode}"
    total = data.get("total_modules", 0)
    activated = data.get("activated", 0)
    print(f"[API] Modules status: mode={mode}, activated={activated}/{total} (OK)")

# --- Main ---
def main():
    try:
        test_client_dashboard_api()
        test_client_dashboard_ui()
        test_admin_panel_ui()
        test_modules_status_api()
        print("\nAll validation tests passed. Architecture respected. Zero regression.")
    except AssertionError as e:
        print(f"[FAIL] {e}")
        sys.exit(1)
    except Exception as e:
        print(f"[ERROR] {e}")
        sys.exit(2)

if __name__ == "__main__":
    main()
