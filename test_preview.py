import os
import builtins
# Prevent script.py from blocking on interactive input during import by providing safe defaults
_orig_input = builtins.input
def _fake_input(prompt=''):
    # provide reasonable defaults for known prompts
    lp = str(prompt).lower()
    if 'langue' in lp:
        return 'fr'
    if 'ville' in lp:
        return ''
    if 'choisissez le mode' in lp or 'mode' in lp:
        return '1'
    if 'seuil ia' in lp:
        return '50'
    if 'langue principale' in lp:
        return 'fr'
    if 'nom du client' in lp:
        return 'mon_client_test'
    if 'votre choix' in lp:
        return '1'
    return ''

builtins.input = _fake_input
# Ensure moviepy.editor import won't fail during test by stubbing if necessary
import sys, types
if 'moviepy.editor' not in sys.modules:
    fake_moviepy = types.ModuleType('moviepy')
    fake_editor = types.ModuleType('moviepy.editor')
    # minimal stubs used by script: VideoFileClip, concatenate_videoclips
    def _stub(*a, **k):
        raise RuntimeError('stubbed moviepy used in test')
    fake_editor.VideoFileClip = _stub
    fake_editor.concatenate_videoclips = _stub
    sys.modules['moviepy'] = fake_moviepy
    sys.modules['moviepy.editor'] = fake_editor

from script import create_client_output_dirs, generate_preview_collage, generate_post_text_for_collage
# restore
builtins.input = _orig_input
from PIL import Image

base_export = r"C:\clients"
client = "mon_client_test"
base_client = os.path.join(base_export, client)

# Crée l'arborescence
create_client_output_dirs(base_client)

# Place quelques images de test dans un des dossiers photos
photos_dir = os.path.join(base_client, "exports", "instagram", "post", "photos")
if not os.path.isdir(photos_dir):
    os.makedirs(photos_dir, exist_ok=True)

# Si aucun fichier, créer 5 images test
existing = [f for f in os.listdir(photos_dir) if f.lower().endswith((".jpg", ".jpeg", ".png"))]
if not existing:
    for i in range(1, 6):
        img = Image.new('RGB', (800, 800), (int(50*i)%255, int(80*i)%255, int(120*i)%255))
        path = os.path.join(photos_dir, f"test_{i}.jpg")
        img.save(path, "JPEG")
        print("Créé :", path)

# Génère le collage global
out = generate_preview_collage(base_client)
print("Collage généré:", out)
if out:
    try:
        generate_post_text_for_collage(out, reseau='instagram')
    except Exception as e:
        print('Erreur génération texte post :', e)
