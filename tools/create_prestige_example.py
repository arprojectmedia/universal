from PIL import Image, ImageDraw, ImageFont
import os, math, wave, struct

os.makedirs('Prestige_sources', exist_ok=True)
zone = os.path.join('Prestige_sources', 'LacLeman')
os.makedirs(zone, exist_ok=True)

# create 6 placeholder images with different colors and labels
colors = [(70,130,180), (34,139,34), (205,133,63), (219,112,147), (100,149,237), (189,183,107)]
for i, col in enumerate(colors, start=1):
    img = Image.new('RGB', (1600, 900), col)
    d = ImageDraw.Draw(img)
    try:
        fnt = ImageFont.truetype('arial.ttf', 80)
    except Exception:
        fnt = None
    text = f'LacLeman {i}'
    try:
        bbox = d.textbbox((0,0), text, font=fnt)
        w = bbox[2] - bbox[0]
        h = bbox[3] - bbox[1]
    except Exception:
        try:
            w, h = d.textsize(text, font=fnt)
        except Exception:
            w, h = 400, 80
    d.text(((1600-w)/2, (900-h)/2), text, fill=(255,255,255), font=fnt)
    path = os.path.join(zone, f'lac_{i:02d}.jpg')
    img.save(path, quality=85)
    print('Created', path)

# create a short silent wav (2 seconds) in Prestige_sources/_music
music_dir = os.path.join('Prestige_sources', '_music')
os.makedirs(music_dir, exist_ok=True)
wav_path = os.path.join(music_dir, 'silent_demo.wav')
framerate = 44100
duration_seconds = 2
nframes = duration_seconds * framerate
with wave.open(wav_path, 'w') as wf:
    wf.setnchannels(1)
    wf.setsampwidth(2)
    wf.setframerate(framerate)
    for i in range(nframes):
        wf.writeframes(struct.pack('<h', 0))
print('Created', wav_path)
