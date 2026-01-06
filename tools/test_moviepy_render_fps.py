"""
Test MoviePy rendering: concat several JPGs from Prestige_sources/LacLeman and write an MP4.
Usage: run in project root with the project's venv active.
"""
import os
import sys
import traceback

SRC_DIR = os.path.join('Prestige_sources', 'LacLeman')
OUT_DIR = os.path.join('Prestige', 'video')
OUT_FILE = os.path.join(OUT_DIR, 'test_render.mp4')

if not os.path.isdir(SRC_DIR):
	print(f"Source directory not found: {SRC_DIR}")
	sys.exit(2)

images = [os.path.join(SRC_DIR, f) for f in sorted(os.listdir(SRC_DIR)) if f.lower().endswith(('.jpg', '.jpeg', '.png'))]
if not images:
	print(f"No images found in {SRC_DIR}")
	sys.exit(3)

os.makedirs(OUT_DIR, exist_ok=True)

try:
	from moviepy import ImageClip, concatenate_videoclips
except Exception as e:
	print('moviepy not available:', e)
	traceback.print_exc()
	sys.exit(4)

clips = []
for img in images:
	try:
		clip = ImageClip(img).set_duration(1.0)
		clips.append(clip)
	except Exception as e:
		print('Failed to load image', img, e)

if not clips:
	print('No valid clips created.')
	sys.exit(5)

try:
	final = concatenate_videoclips(clips, method='compose')
	# Write file with reasonable fps and codec
	final.write_videofile(OUT_FILE, codec='libx264', audio=False, fps=24, verbose=True)
	print('Rendered:', OUT_FILE)
	sys.exit(0)
except Exception as e:
	print('Error during rendering:', e)
	traceback.print_exc()
	sys.exit(6)
from moviepy import ImageClip, concatenate_videoclips
import os
src = os.path.join('Prestige_sources', 'LacLeman')
images = [os.path.join(src, f) for f in sorted(os.listdir(src)) if f.lower().endswith('.jpg')]
clips = [ImageClip(img).set_duration(1.0) for img in images]
final = concatenate_videoclips(clips, method='compose')
final.write_videofile('Prestige/video/test_render.mp4', codec='libx264', audio=False, fps=24)
print('done')
