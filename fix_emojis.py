"""Script pour remplacer tous les emojis par du texte ASCII"""
import os
import re

# Mapping emoji → texte ASCII
EMOJI_MAP = {
    '🚀': '[LAUNCH]',
    '🔍': '[CHECK]',
    '⚡': '[AUTO]',
    '🎬': '[PRESTIGE]',
    '📱': '[SUPERIEUR]',
    '🔧': '[MODULES]',
    '👥': '[PROFILS]',
    '⚙️': '[CONFIG]',
    '📋': '[INFO]',
    '✅': '[OK]',
    '❌': '[ERREUR]',
    '⚠️': '[WARN]',
    '✨': '[CREE]',
    '📦': '[MODULES]',
    '📊': '[RESUME]',
    'ℹ️': '[INFO]',
    '🎥': '[VIDEO]',
    '🌍': '[WORLD]',
    '🚁': '[DRONE]',
    '🗺️': '[MAP]',
    '📹': '[EXPORT]',
    '🎵': '[MUSIC]',
    '✍️': '[TEXT]',
    '👤': '[PROFIL]',
    '💡': '[TIP]',
    '🟢': '[OK]'
}

def remove_emojis_from_file(filepath):
    """Remplace tous les emojis dans un fichier"""
    try:
        with open(filepath, 'r', encoding='utf-8') as f:
            content = f.read()
        
        original_content = content
        
        # Remplacer chaque emoji
        for emoji, replacement in EMOJI_MAP.items():
            content = content.replace(emoji, replacement)
        
        if content != original_content:
            with open(filepath, 'w', encoding='utf-8') as f:
                f.write(content)
            print(f"[OK] {filepath} - {len([e for e in EMOJI_MAP if e in original_content])} emojis remplacés")
            return True
        else:
            print(f"[SKIP] {filepath} - Aucun emoji trouvé")
            return False
            
    except Exception as e:
        print(f"[ERREUR] {filepath}: {e}")
        return False

def main():
    """Corrige tous les fichiers du projet"""
    files_to_fix = [
        'module_auto_loader.py',
        'prestige_validator.py',
        'superieur_validator.py',
        'launch_universal_secure.py'
    ]
    
    print("="*70)
    print("[EMOJI FIX] Correction des emojis dans les fichiers")
    print("="*70 + "\n")
    
    fixed = 0
    for filename in files_to_fix:
        if os.path.exists(filename):
            if remove_emojis_from_file(filename):
                fixed += 1
        else:
            print(f"[WARN] {filename} non trouvé")
    
    print(f"\n[RESUME] {fixed}/{len(files_to_fix)} fichiers modifiés")

if __name__ == "__main__":
    main()
