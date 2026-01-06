#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Script de nettoyage d'encodage pour script.py
Corrige tous les caractères UTF-8 corrompus et emojis
"""

import re

def fix_encoding(input_file, output_file):
    """Corrige tous les problèmes d'encodage dans le fichier."""
    
    with open(input_file, 'r', encoding='utf-8', errors='replace') as f:
        content = f.read()
    
    # Mapping des caractères corrompus courants vers leurs équivalents corrects
    replacements = {
        # Caractères accentués corrompus
        'é': 'e',
        'è': 'e',
        'ê': 'e',
        'ë': 'e',
        'à': 'a',
        'â': 'a',
        'ä': 'a',
        'ô': 'o',
        'ö': 'o',
        'ù': 'u',
        'û': 'u',
        'ü': 'u',
        'ï': 'i',
        'î': 'i',
        'ç': 'c',
        'É': 'E',
        'È': 'E',
        'À': 'A',
        'Ç': 'C',
        
        # Caractères spéciaux corrompus
        '«': '"',
        '»': '"',
        ''': "'",
        ''': "'",
        '\u2019': "'",  # RIGHT SINGLE QUOTATION MARK
        '\u2018': "'",  # LEFT SINGLE QUOTATION MARK
        '"': '"',
        '"': '"',
        '\u201c': '"',  # LEFT DOUBLE QUOTATION MARK
        '\u201d': '"',  # RIGHT DOUBLE QUOTATION MARK
        '…': '...',
        '–': '-',
        '—': '-',
        '•': '-',
        'Æ': "'",  # Caractère spécial problématique détecté
        
        # Emojis courants à supprimer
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
    }
    
    # Appliquer tous les remplacements
    for old, new in replacements.items():
        content = content.replace(old, new)
    
    # Corriger les apostrophes françaises SEULEMENT dans les commentaires et strings
    # Utiliser regex pour être plus précis et éviter de casser le code Python
    
    # Dans les commentaires (lignes commençant par #)
    lines = content.split('\n')
    fixed_lines = []
    
    for line in lines:
        stripped = line.lstrip()
        if stripped.startswith('#'):
            # C'est un commentaire, on peut corriger les apostrophes
            line = line.replace("l'", "l ")
            line = line.replace("d'", "d ")
            line = line.replace("n'", "n ")
            line = line.replace("m'", "m ")
            line = line.replace("t'", "t ")
            line = line.replace("s'", "s ")
            line = line.replace("c'", "c ")
            line = line.replace("qu'", "qu ")
            line = line.replace("jusqu'", "jusqu ")
        fixed_lines.append(line)
    
    content = '\n'.join(fixed_lines)
    
    # Corriger les apostrophes dans les docstrings (entre """ ou ''')
    import re
    
    # Fonction pour corriger les apostrophes dans une docstring
    def fix_apostrophes_in_match(match):
        text = match.group(0)
        text = text.replace("l'", "l ")
        text = text.replace("d'", "d ")
        text = text.replace("n'", "n ")
        text = text.replace("m'", "m ")
        text = text.replace("t'", "t ")
        text = text.replace("s'", "s ")
        text = text.replace("c'", "c ")
        text = text.replace("qu'", "qu ")
        text = text.replace("jusqu'", "jusqu ")
        return text
    
    # Corriger dans les docstrings avec """
    content = re.sub(r'"""[^"]*?"""', fix_apostrophes_in_match, content, flags=re.DOTALL)
    
    # Corriger dans les docstrings avec '''
    content = re.sub(r"'''[^']*?'''", fix_apostrophes_in_match, content, flags=re.DOTALL)
    
    # Corriger dans les strings f-strings et print() qui contiennent du texte français
    # Détecter les patterns comme print("...l'...", print(f"...d'...")
    def fix_in_string(match):
        text = match.group(0)
        # Seulement si ça ressemble à du texte français (contient des mots français courants)
        if any(word in text.lower() for word in ['client', 'fichier', 'image', 'activ', 'erreur']):
            text = text.replace("l'", "l ")
            text = text.replace("d'", "d ")
            text = text.replace("n'", "n ")
            text = text.replace("s'", "s ")
            text = text.replace("qu'", "qu ")
        return text
    
    # Corriger dans les strings entre guillemets doubles dans print/f-strings
    content = re.sub(r'(print\([f]?"[^"]*?")', fix_in_string, content)
    content = re.sub(r'(f"[^"]*?")', fix_in_string, content)
    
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
    
    print(f"Nettoyage de {input_file}...")
    
    if fix_encoding(input_file, output_file):
        print(f"\n[SUCCES] Fichier corrigé créé: {output_file}")
        print("\nPour remplacer l'original:")
        print(f"  move {output_file} {input_file}")
        print("\nOu pour comparer d'abord:")
        print(f"  fc {input_file} {output_file}")
    else:
        print("[ERREUR] Échec du nettoyage")
        sys.exit(1)
