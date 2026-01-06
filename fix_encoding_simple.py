#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Script de nettoyage d'encodage pour script.py - Version simplifiée
Corrige UNIQUEMENT les caractères UTF-8 corrompus et emojis
Ne touche PAS aux apostrophes pour éviter de casser le code
"""

import re

def fix_encoding_simple(input_file, output_file):
    """Corrige les problèmes d'encodage sans toucher aux apostrophes."""
    
    with open(input_file, 'r', encoding='utf-8', errors='replace') as f:
        content = f.read()
    
    # Mapping UNIQUEMENT des caractères visuellement corrompus et emojis
    replacements = {
        # Emojis à remplacer
        '✅': '[OK]',
        '❌': '[ERR]',
        '⚠️': '[WARN]',
        '🔑': '[KEY]',
        '🚫': '[STOP]',
        '⚠': '[WARN]',
        '1️⃣': '1.',
        '2️⃣': '2.',
        '3️⃣': '3.',
        '4️⃣': '4.',
        '5️⃣': '5.',
        '6️⃣': '6.',
        '7️⃣': '7.',
        '8️⃣': '8.',
        '9️⃣': '9.',
        '0️⃣': '0.',
        '→': '->',
        
        # Guillemets et apostrophes spéciaux problématiques
        '\u2019': "'",  # RIGHT SINGLE QUOTATION MARK -> apostrophe normale
        '\u2018': "'",  # LEFT SINGLE QUOTATION MARK -> apostrophe normale
        '\u201c': '"',  # LEFT DOUBLE QUOTATION MARK
        '\u201d': '"',  # RIGHT DOUBLE QUOTATION MARK
        'Æ': ' ',  # Caractère spécial U+00C6 mal interprété (souvent apostrophe corrompue)
        'Ú': ' ',  # Caractère U+00DA mal interprété  
        'Ã': ' ',  # Caractère U+00C3 mal interprété
        'Ý': ' ',  # Caractère U+00DD mal interprété
        
        # Tirets spéciaux
        '…': '...',
        '–': '-',
        '—': '-',
        '•': '-',
    }
    
    # Appliquer tous les remplacements
    for old, new in replacements.items():
        content = content.replace(old, new)
    
    # Nettoyer les caractères de contrôle invisibles (sauf \n, \r, \t)
    content = re.sub(r'[\x00-\x08\x0b-\x0c\x0e-\x1f\x7f-\x9f]', '', content)
    
    # Écrire le fichier corrigé
    with open(output_file, 'w', encoding='utf-8', newline='') as f:
        f.write(content)
    
    print(f"[OK] Fichier nettoyé: {output_file}")
    return True


if __name__ == "__main__":
    import sys
    
    input_file = "script.py"
    output_file = "script.py.fixed"
    
    print(f"Nettoyage simple de {input_file}...")
    print("(Conserve les apostrophes, corrige uniquement encodage et emojis)")
    
    if fix_encoding_simple(input_file, output_file):
        print(f"\n[SUCCES] Fichier corrigé créé: {output_file}")
        print("\nPour remplacer l'original:")
        print(f"  move {output_file} {input_file}")
    else:
        print("[ERREUR] Échec du nettoyage")
        sys.exit(1)
