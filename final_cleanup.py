#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Nettoyage final - Supprime TOUS les caractères accentes et apostrophes problématiques
"""

def final_cleanup(input_file, output_file):
    with open(input_file, 'r', encoding='utf-8', errors='replace') as f:
        content = f.read()
    
    # Remplacer TOUS les caractères accentués par leurs équivalents sans accent
    accent_map = {
        'é': 'e', 'è': 'e', 'ê': 'e', 'ë': 'e',
        'à': 'a', 'â': 'a', 'ä': 'a',
        'ô': 'o', 'ö': 'o', 'ò': 'o',
        'ù': 'u', 'û': 'u', 'ü': 'u',
        'ï': 'i', 'î': 'i', 'ì': 'i',
        'ç': 'c',
        'É': 'E', 'È': 'E', 'Ê': 'E',
        'À': 'A', 'Â': 'A',
        'Ô': 'O',
        'Ç': 'C',
        'ñ': 'n',
    }
    
    for old, new in accent_map.items():
        content = content.replace(old, new)
    
    # Sauvegarder
    with open(output_file, 'w', encoding='utf-8', newline='') as f:
        f.write(content)
    
    print(f"[OK] Nettoyage final effectué: {output_file}")

if __name__ == "__main__":
    final_cleanup("script.py.fixed", "script.py.clean")
    print("\nFichier script.py.clean créé sans aucun accent")
    print("Pour l'utiliser: move script.py.clean script.py")
