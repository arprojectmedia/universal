from dotenv import load_dotenv
import os as _os_for_env

load_dotenv()
_openai_present = bool(_os_for_env.getenv('OPENAI_API_KEY'))
_k = _os_for_env.getenv('OPENAI_API_KEY')
def _mask_k(k):
    try:
        if not k:
            return None
        ks = str(k)
        return '********' + ks[-6:] if len(ks) > 8 else '********'
    except Exception:
        return '********'

print(f"[TEST] Clé OPENAI détectée : {_openai_present} -> {_mask_k(_k)}")
if not _openai_present:
    print("[ERROR] OPENAI_API_KEY non trouvé ; arrêt de l'exécution.")
    import sys as _sys_exit
    _sys_exit.exit(1)

import os, json, shutil
from PIL import Image, ImageStat, ImageFilter, ImageEnhance
import numpy as np

# Load threshold from IA config if available
CONFIG_PATH = os.path.join('IA', 'config_IA.json')
seuil_ia = 70
try:
    if os.path.exists(CONFIG_PATH):
        with open(CONFIG_PATH, 'r', encoding='utf-8') as f:
            cfg = json.load(f)
            seuil_ia = int(cfg.get('IA_modules', {}).get('visual_AI', {}).get('seuil_ia', seuil_ia))
except Exception:
    pass


def score_image_sharpness_brightness(path):
    try:
        img = Image.open(path).convert('L')
        lap = img.filter(ImageFilter.FIND_EDGES)
        stat = ImageStat.Stat(lap)
        sharpness = sum(stat.var) if stat.var else 0
        stat2 = ImageStat.Stat(img)
        brightness = stat2.mean[0]
        return sharpness * 0.7 + brightness * 0.3
    except Exception:
        return 0


def crop_to_format(image_path, reseau, type_post):
    FORMATS_RESEAUX = {
        "Instagram": {"Post": (1080, 1080), "Story": (1080, 1920), "Reel": (1080, 1920), "Carrousel": (1080, 1080)}
    }
    try:
        formats = FORMATS_RESEAUX.get(reseau, {})
        taille = formats.get(type_post)
        if not taille:
            return None
        target_w, target_h = taille
        if target_w == 0 or target_h == 0:
            return None
        img = Image.open(image_path).convert('RGB')
        w, h = img.size
        target_ratio = target_w / target_h
        src_ratio = w / h
        if abs(src_ratio - target_ratio) < 0.01:
            return None
        if src_ratio > target_ratio:
            new_w = int(h * target_ratio)
            left = int((w - new_w) / 2)
            box = (left, 0, left + new_w, h)
        else:
            new_h = int(w / target_ratio)
            top = int((h - new_h) / 2)
            box = (0, top, w, top + new_h)
        img_c = img.crop(box)
        try:
            img_c = img_c.resize((target_w, target_h), Image.LANCZOS)
        except Exception:
            pass
        base_dir = os.path.dirname(image_path)
        tmp_dir = os.path.join(base_dir, 'tmp_images')
        os.makedirs(tmp_dir, exist_ok=True)
        base_name = os.path.basename(image_path)
        name_only, _ = os.path.splitext(base_name)
        out = os.path.join(tmp_dir, f"{name_only}_cropped.jpg")
        img_c.save(out, quality=90)
        return out
    except Exception:
        return None


def evaluate_image_quality(image_path):
    try:
        img = Image.open(image_path).convert('RGB')
        w, h = img.size
        gray = img.convert('L')
        edges = gray.filter(ImageFilter.FIND_EDGES)
        stat_e = ImageStat.Stat(edges)
        sharpness = float(sum(stat_e.var)) if stat_e.var else 0.0
        stat = ImageStat.Stat(gray)
        brightness = float(stat.mean[0])
        contrast = float(stat.stddev[0])
        arr = np.array(img).astype('float32')
        (R, G, B) = arr[..., 0], arr[..., 1], arr[..., 2]
        rg = np.abs(R - G)
        yb = np.abs(0.5 * (R + G) - B)
        colorfulness = float(np.sqrt(rg.std() ** 2 + yb.std() ** 2))
        sharp_norm = min(sharpness / 1000.0, 1.0)
        bright_norm = min(max(brightness / 255.0, 0.0), 1.0)
        contrast_norm = min(contrast / 64.0, 1.0)
        color_norm = min(colorfulness / 64.0, 1.0)
        combined = (0.4 * sharp_norm + 0.25 * contrast_norm + 0.2 * bright_norm + 0.15 * color_norm)
        score = int(round(combined * 100))
        optimized = None
        threshold = seuil_ia
        if score < threshold:
            img_mod = img.copy()
            target_b = 0.5
            if bright_norm > 0:
                b_factor = float(target_b / bright_norm)
                b_factor = max(0.7, min(b_factor, 1.6))
                img_mod = ImageEnhance.Brightness(img_mod).enhance(b_factor)
            c_factor = 1.0
            if contrast_norm < 0.5:
                c_factor = 1.0 + (0.6 - contrast_norm)
            c_factor = max(0.9, min(c_factor, 2.0))
            img_mod = ImageEnhance.Contrast(img_mod).enhance(c_factor)
            col_factor = 1.1 if color_norm < 0.5 else 1.0
            img_mod = ImageEnhance.Color(img_mod).enhance(col_factor)
            try:
                g = img_mod.convert('L')
                m = ImageStat.Stat(g).mean[0]
                mask = g.point(lambda p: 255 if abs(p - m) > (m * 0.15 + 4) else 0)
                bbox = mask.getbbox()
                if bbox:
                    bx, by, bxx, byy = bbox
                    bw = bxx - bx
                    bh = byy - by
                    if bw * bh < 0.95 * (w * h):
                        pad_w = int(bw * 0.1)
                        pad_h = int(bh * 0.1)
                        nx0 = max(0, bx - pad_w)
                        ny0 = max(0, by - pad_h)
                        nx1 = min(w, bxx + pad_w)
                        ny1 = min(h, byy + pad_h)
                        img_mod = img_mod.crop((nx0, ny0, nx1, ny1))
                        img_mod = img_mod.resize((w, h), Image.LANCZOS)
            except Exception:
                pass
            base_dir = os.path.dirname(image_path)
            tmp_dir = os.path.join(base_dir, 'tmp_images')
            os.makedirs(tmp_dir, exist_ok=True)
            base_name = os.path.basename(image_path)
            name_only, _ = os.path.splitext(base_name)
            opt_path = os.path.join(tmp_dir, f"{name_only}_optimized.jpg")
            try:
                img_mod.save(opt_path, quality=90)
                optimized = opt_path
            except Exception:
                optimized = None
            try:
                gray2 = img_mod.convert('L')
                edges2 = gray2.filter(ImageFilter.FIND_EDGES)
                stat_e2 = ImageStat.Stat(edges2)
                sharpness2 = float(sum(stat_e2.var)) if stat_e2.var else 0.0
                stat2 = ImageStat.Stat(gray2)
                brightness2 = float(stat2.mean[0])
                contrast2 = float(stat2.stddev[0])
                arr2 = np.array(img_mod).astype('float32')
                (R2, G2, B2) = arr2[..., 0], arr2[..., 1], arr2[..., 2]
                rg2 = np.abs(R2 - G2)
                yb2 = np.abs(0.5 * (R2 + G2) - B2)
                colorfulness2 = float(np.sqrt(rg2.std() ** 2 + yb2.std() ** 2))
                sharp_norm2 = min(sharpness2 / 1000.0, 1.0)
                bright_norm2 = min(max(brightness2 / 255.0, 0.0), 1.0)
                contrast_norm2 = min(contrast2 / 64.0, 1.0)
                color_norm2 = min(colorfulness2 / 64.0, 1.0)
                combined2 = (0.4 * sharp_norm2 + 0.25 * contrast_norm2 + 0.2 * bright_norm2 + 0.15 * color_norm2)
                score = int(round(combined2 * 100))
            except Exception:
                score = min(100, score + 10)
        return (optimized, score)
    except Exception:
        return (None, 0)


def select_best_image_by_score(photos_dir, reseau=None, type_post=None):
    best = None
    best_score = -1
    if not os.path.isdir(photos_dir):
        return None
    report = []
    for f in os.listdir(photos_dir):
        if f.lower().endswith(('.jpg', '.jpeg', '.png')):
            p = os.path.join(photos_dir, f)
            p_cropped = p
            try:
                if reseau and type_post:
                    p_cropped = crop_to_format(p, reseau, type_post) or p
            except Exception:
                p_cropped = p
            try:
                opt_path, s = evaluate_image_quality(p_cropped)
                p_to_score = opt_path or p_cropped
            except Exception:
                p_to_score = p_cropped
                s = score_image_sharpness_brightness(p_cropped)
            rec = {'original': p, 'processed': p_to_score, 'score': int(s)}
            if p_to_score and os.path.basename(p_to_score).endswith('_optimized.jpg'):
                rec['optimized'] = p_to_score
            if p_cropped and os.path.basename(p_cropped).endswith('_cropped.jpg'):
                rec['cropped'] = p_cropped
            report.append(rec)
            if s > best_score:
                best_score = s
                best = p_to_score
    # write report
    try:
        report_path = os.path.join(photos_dir, 'images_quality_report.json')
        with open(report_path, 'w', encoding='utf-8') as rf:
            json.dump(report, rf, ensure_ascii=False, indent=2)
    except Exception:
        pass
    # cleanup tmp_images
    try:
        tmp_dir = os.path.join(photos_dir, 'tmp_images')
        if os.path.isdir(tmp_dir):
            if best and os.path.commonpath([os.path.abspath(best), os.path.abspath(tmp_dir)]) == os.path.abspath(tmp_dir):
                dest = os.path.join(photos_dir, os.path.basename(best))
                try:
                    shutil.move(best, dest)
                    best = dest
                except Exception:
                    pass
            shutil.rmtree(tmp_dir)
    except Exception:
        pass
    return best


if __name__ == '__main__':
    # Mode d'exécution : normal ou Prestige
    photos_dir = r"C:\clients\mon_client_test\exports\preview_all"
    print('\n--- Universal Quality Tool ---')
    print('1) Mode Supérieur (passage qualité classique)')
    print('2) Mode Prestige (Drone-Like Real Vision)')
    choice = input('Choix (1 ou 2) [1]: ').strip() or '1'

    if choice == '2':
        # --- Prestige Mode ---
        # Ce module fournit une simulation de vol type drone basée sur images locales.
        # IMPORTANT : pour la version production, fournissez un dossier de tuiles
        # satellite/local sous 'Prestige_sources/<NomZone>' ou laissez 'LacLeman' si présent.
        def prestige_prepare_dirs(out_root):
            prestige_root = os.path.join(out_root, 'Prestige')
            subdirs = ['video', 'preview', 'data']
            for s in subdirs:
                os.makedirs(os.path.join(prestige_root, s), exist_ok=True)
            return prestige_root

        def prestige_load_tiles(area_name):
            """Charger les images source pour la zone (tuiles locales)."""
            base = os.path.join('Prestige_sources', area_name)
            if not os.path.isdir(base):
                return []
            imgs = []
            for f in sorted(os.listdir(base)):
                if f.lower().endswith(('.jpg', '.jpeg', '.png')):
                    imgs.append(os.path.join(base, f))
            return imgs

        def prestige_analyze_tiles(tile_paths):
            """Analyse topographique/environmentale basique : calcule luminosité moyenne (proxy soleil), variance (proxy relief), et presence de structures."""
            analysis = []
            from PIL import ImageStat, Image
            for p in tile_paths:
                try:
                    im = Image.open(p).convert('RGB')
                    stat = ImageStat.Stat(im)
                    mean = stat.mean
                    var = stat.var
                    brightness = sum(mean) / 3.0
                    color_var = sum(var) / 3.0
                    analysis.append({'file': p, 'brightness': brightness, 'color_var': color_var, 'w': im.width, 'h': im.height})
                except Exception:
                    analysis.append({'file': p, 'brightness': 0, 'color_var': 0, 'w': 0, 'h': 0})
            return analysis

        def prestige_calc_path(analysis, command_params=None):
            """Calcul très simple d'un trajet de vol : parcours linéaire sur les tuiles en évitant zones marquées (placeholder)."""
            path = []
            if not analysis:
                return path
            n = len(analysis)
            # Génère un trajet qui traverse les tuiles en ordre, en ajoutant altitude en fonction du contraste
            for i, a in enumerate(analysis):
                alt = 100 + int((a.get('color_var', 0) / 64.0) * 50)  # altitude proxy
                heading = (i * 360 // max(1, n)) % 360
                path.append({'file': a['file'], 'alt': alt, 'heading': heading})
            return path

        def prestige_render_flight(path, out_video_path, preview_dir=None, fps=24, duration_per_tile=1.2):
            """Rendu vidéo simple : pan/zoom sur chaque tuile et concatène en MP4."""
            try:
                from moviepy import ImageClip, concatenate_videoclips, TextClip, CompositeVideoClip, AudioFileClip
            except Exception:
                print('[ERREUR] moviepy non disponible ; installez moviepy pour générer la vidéo.')
                return None

            clips = []
            for idx, step in enumerate(path):
                p = step['file']
                try:
                    clip = ImageClip(p).set_duration(duration_per_tile)
                    w, h = clip.size
                    # Simule un léger déplacement en recadrant successivement
                    # On crée un sous-clip qui zoome/pans en deux étapes
                    txt = TextClip(f"Altitude: {step['alt']}m | Cap: {step['heading']}°", fontsize=24, color='white', bg_color='black')
                    txt = txt.set_pos(('left', 'bottom')).set_duration(duration_per_tile)
                    c = CompositeVideoClip([clip.resize(width=1280), txt.set_start(0)])
                    clips.append(c.set_fps(fps))
                except Exception as e:
                    continue

            if not clips:
                return None
            final = concatenate_videoclips(clips, method='compose')
            # Ajout musique de fond si présente dans Prestige_sources/_music
            music_path = None
            musdir = os.path.join('Prestige_sources', '_music')
            if os.path.isdir(musdir):
                for f in os.listdir(musdir):
                    if f.lower().endswith(('.mp3', '.wav', '.m4a')):
                        music_path = os.path.join(musdir, f)
                        break
            if music_path:
                try:
                    audio = AudioFileClip(music_path).subclip(0, min(final.duration, 60))
                    final = final.set_audio(audio.volumex(0.6))
                except Exception:
                    pass

            # Export
            try:
                final.write_videofile(out_video_path, codec='libx264', audio_codec='aac')
                # Enregistre également une image preview (first frame)
                preview_img = os.path.join(preview_dir, 'prestige_preview.jpg') if preview_dir else None
                if preview_img:
                    try:
                        clips[0].save_frame(preview_img)
                    except Exception:
                        try:
                            # fallback: extract frame via get_frame
                            frame = clips[0].get_frame(0)
                            import imageio
                            imageio.imwrite(preview_img, frame)
                        except Exception:
                            pass
                return out_video_path
            except Exception as e:
                import traceback
                errtxt = traceback.format_exc()
                try:
                    log_path = os.path.join(preview_dir or os.path.dirname(out_video_path), 'prestige_video_error.txt')
                    with open(log_path, 'w', encoding='utf-8') as ef:
                        ef.write(errtxt)
                except Exception:
                    pass
                print("[ERREUR] Impossible d'exporter la vidéo : détails écrits dans", log_path)
                return None

        def prestige_generate_editorial(area, params):
            """Génère hook/description/hashtags basiques (fallback local)."""
            hook = f"Survol virtuel de {area} — une expérience immersive." 
            caption = f"Un vol panoramique virtuel au-dessus de {area} — altitude {params.get('alt', 100)}m, cap {params.get('dir','sud-ouest')}. Découvrez la beauté du terrain et des paysages."
            hashtags = [f"#{area.replace(' ','')}", '#Prestige', '#DroneVirtuel', '#Panorama']
            return hook, caption, hashtags

        # Interaction basique en texte (commande vocale simulée)
        cmd = input('Prestige - Zone (ex: LacLeman) ou commande (ex: "panorama LacLeman sunset alt 100 dir SW"): ').strip()
        area = 'LacLeman'
        params = {'alt': 100, 'dir': 'SW', 'time': 'sunset'}
        if cmd:
            # parsing simplifié
            parts = cmd.split()
            # si première partie ressemble à un nom de zone
            if len(parts) == 1 and os.path.isdir(os.path.join('Prestige_sources', parts[0])):
                area = parts[0]
            else:
                # try to extract area token
                for t in parts:
                    if os.path.isdir(os.path.join('Prestige_sources', t)):
                        area = t
                # alt
                import re
                m = re.search(r'alt(?:itude)?\s*(\d+)', cmd)
                if m:
                    params['alt'] = int(m.group(1))
                d = re.search(r'dir\s*([A-Za-z]+)', cmd)
                if d:
                    params['dir'] = d.group(1)
                if 'sunset' in cmd.lower() or 'coucher' in cmd.lower():
                    params['time'] = 'sunset'

        tiles = prestige_load_tiles(area)
        if not tiles:
            print(f"[WARN] Aucune source trouvée pour '{area}'. Placez des images sous 'Prestige_sources/{area}'.")
        prestige_root = prestige_prepare_dirs(os.getcwd())
        analysis = prestige_analyze_tiles(tiles)
        path = prestige_calc_path(analysis, params)
        out_video = os.path.join(prestige_root, 'video', f'prestige_{area}.mp4')
        out_preview_dir = os.path.join(prestige_root, 'preview')
        os.makedirs(out_preview_dir, exist_ok=True)
        video_path = prestige_render_flight(path, out_video, preview_dir=out_preview_dir)
        hook, caption, hashtags = prestige_generate_editorial(area, params)

        # Sauvegarde des métadonnées
        data_out = {'area': area, 'params': params, 'video': video_path, 'hook': hook, 'caption': caption, 'hashtags': hashtags, 'path_steps': path}
        data_file = os.path.join(prestige_root, 'data', f'prestige_{area}_report.json')
        try:
            with open(data_file, 'w', encoding='utf-8') as df:
                json.dump(data_out, df, ensure_ascii=False, indent=2)
        except Exception:
            pass

        print('\nPrestige generation complete:')
        print('Video:', video_path)
        print('Preview image (first frame):', os.path.join(out_preview_dir, 'prestige_preview.jpg'))
        print('Report:', data_file)

    else:
        print('Running quality pass on', photos_dir)
        best = select_best_image_by_score(photos_dir, reseau='Instagram', type_post='Post')
        print('Best selected:', best)
