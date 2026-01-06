import json
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent

def charger_blocs():
    """Ici tu mets le même code que dans ton script principal pour charger le JSON"""
    chemin = BASE_DIR / "ism_profiles.json"  # ou le bon fichier
    with open(chemin, "r", encoding="utf-8") as f:
        return json.load(f)

# --- DEBUG ---
print("=== LANCEMENT DEBUG BLOCS 27/28 ===")
data = charger_blocs()

# Afficher toutes les clés disponibles au niveau racine
print("\n👉 Clés disponibles dans le JSON :")
print(list(data.keys()))

# Vérifier la présence de stats_auto et backup_auto
print("\n👉 Test accès direct :")
print("stats_auto existe ?", "stats_auto" in data)
print("backup_auto existe ?", "backup_auto" in data)

# Si oui, afficher leur contenu
if "stats_auto" in data:
    print("\n=== Bloc 27 (stats_auto) ===")
    print("Description :", data["stats_auto"].get("description"))
    print("Fonctions :", data["stats_auto"].get("fonctions"))

if "backup_auto" in data:
    print("\n=== Bloc 28 (backup_auto) ===")
    print("Description :", data["backup_auto"].get("description"))
    print("Fonctions :", data["backup_auto"].get("fonctions"))
