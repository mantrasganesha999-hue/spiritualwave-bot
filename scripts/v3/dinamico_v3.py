"""Motor dinamico de Shorts (estilo aprobado el 26-dic-2026): cortes al ritmo de la musica, zoom de golpe y destello
en cada corte, petalos que caen, textos que "saltan" (pop), final que empalma con el inicio y, en el formato darshan,
fondo borroso + cuenta 3-2-1 + destello + campana. Lo usan shorts_v3 (serie 1) y shorts2_v3 (serie 2).
Los tiempos de los golpes de cada pista estan precalculados en assets/beats.json (sin librerias extra)."""
import os, json, glob, random
from PIL import Image, ImageDraw
import montaje as m

BASE = m.BASE
SW, SH, FPS = 1080, 1920, 25
# clips que NO son Ganesha o no encajan en un Short devocional (robot, neon, multitud, etc.)
FUERA = {'13', '31', '6', '8', '45', '54', '012', '38', '39', '40'}
SHIVA_CLIPS = ['13', '31']
CANTADAS_OM_GAM = 'contenido/10_om_gan_1hora/musica/om_gam_*.mp3'
ENERGICAS = ['fondo_08', 'fondo_07', 'fondo_10', 'fondo_12', 'fondo_02', 'fondo_05', 'fondo_04', 'fondo_03']
TRANQUILAS = ['fondo_01', 'fondo_06', 'fondo_09', 'fondo_11']

def _clip_id(p): return p.rsplit('_', 1)[-1][:-4]
def clips_ganesha():
    return [c for c in sorted(glob.glob(os.path.join(BASE, 'assets', 'videos_ganesha', '*.mp4'))) if _clip_id(c) not in FUERA]
def clips_deidad(deidad):
    if deidad in ('ganesha', 'estudiante'): return clips_ganesha()
    todos = sorted(glob.glob(os.path.join(BASE, 'assets', 'videos_ganesha', '*.mp4')))
    if deidad == 'shiva': return [c for c in todos if _clip_id(c) in SHIVA_CLIPS]
    return []

_BEATS = None
def beats():
    global _BEATS
    if _BEATS is None:
        p = os.path.join(BASE, 'assets', 'beats.json')
        _BEATS = json.load(open(p, encoding='utf-8')) if os.path.exists(p) else {}
    return _BEATS

def pista_para(texto, deidad, semilla, tranquila=False):
    """Devuelve (ruta, inicio, golpes). Cancion cantada de Om Gam solo si el texto es ese mantra; si no, instrumental.
    Canciones propias nuevas en assets/canciones/<deidad>/ tienen prioridad."""
    r = random.Random(semilla)
    propias = sorted(glob.glob(os.path.join(BASE, 'assets', 'canciones', deidad, '*.mp3')))
    if propias:
        cand = propias
    elif 'गं गणपतये' in texto:
        cand = sorted(glob.glob(os.path.join(BASE, CANTADAS_OM_GAM)))
    else:
        nombres = TRANQUILAS if tranquila else ENERGICAS
        cand = [os.path.join(BASE, 'assets', 'music_fondo', n + '.mp3') for n in nombres]
        cand = [c for c in cand if os.path.exists(c)] or sorted(glob.glob(os.path.join(BASE, 'assets', 'music_fondo', '*.mp3')))
    ruta = r.choice(cand)
    info = beats().get(os.path.relpath(ruta, BASE).replace('\\', '/'))
    if info: return ruta, info['ini'], info['beats']
    return ruta, 20.0, [round(0.5 * k, 2) for k in range(1, 90)]   # sin analisis: golpe cada 0.5 s

# ---------- fondo en video ----------
def _seg_clip(o, clip, ss, d, flash, zoom=0.16, lento=False):
    vf = f"scale={SW}:{SH}:force_original_aspect_ratio=increase,crop={SW}:{SH},fps={FPS},"
    if lento:
        vf += f"setpts=1.6*PTS,scale=w='trunc({SW}*(1.0+0.012*t)/2)*2':h=-2:eval=frame,crop={SW}:{SH},"
    else:
        vf += f"scale=w='trunc({SW}*(1+{zoom}*exp(-7*t))/2)*2':h=-2:eval=frame,crop={SW}:{SH},"
    vf += "eq=contrast=1.08:saturation=1.22:brightness=0.01,vignette=PI/4.5"
    if flash: vf += f",fade=t=in:st=0:d={0.45 if lento else 0.10}:color=white"
    m.sh(['ffmpeg', '-y', '-v', 'error', '-ss', f'{ss:.2f}', '-stream_loop', '-1', '-i', clip, '-t', f'{d:.3f}', '-an', '-vf', vf,
          '-c:v', 'libx264', '-preset', 'veryfast', '-crf', '19', '-pix_fmt', 'yuv420p', '-r', str(FPS), o])

def _seg_img(o, img, d, flash, semilla, zoom=0.16):
    """Segmento desde una imagen fija: encuadre distinto en cada corte + zoom de golpe."""
    r = random.Random(semilla); ox, oy = r.uniform(0, 1), r.uniform(0, 1)
    vf = (f"scale={SW + 240}:{SH + 420}:force_original_aspect_ratio=increase,crop={SW + 240}:{SH + 420},"
          f"crop={SW}:{SH}:{int(240 * ox)}:{int(420 * oy)},fps={FPS},"
          f"scale=w='trunc({SW}*(1+{zoom}*exp(-7*t))/2)*2':h=-2:eval=frame,crop={SW}:{SH},vignette=PI/4.5")
    if flash: vf += ",fade=t=in:st=0:d=0.10:color=white"
    m.sh(['ffmpeg', '-y', '-v', 'error', '-loop', '1', '-i', img, '-t', f'{d:.3f}', '-vf', vf,
          '-c:v', 'libx264', '-preset', 'veryfast', '-crf', '19', '-pix_fmt', 'yuv420p', '-r', str(FPS), o])

def cortes_al_ritmo(golpes, D, cada=3, rapido_hasta=6.0):
    """Corte cada 2 golpes al principio (enganche) y luego cada `cada` golpes."""
    cs = [0.0]
    for i, b in enumerate(golpes):
        if b <= 0.3 or b >= D - 0.5: continue
        if (b < rapido_hasta and i % 2 == 0) or (b >= rapido_hasta and i % cada == 0):
            if b - cs[-1] >= 0.35: cs.append(b)
    return cs + [D]

def fondo(deidad, semilla, D, golpes, tmp, imagen_diseno=None, darshan=False, cada=3):
    os.makedirs(tmp, exist_ok=True)
    clips = clips_deidad(deidad)
    propias = sorted(glob.glob(os.path.join(BASE, 'assets', 'deidades', deidad, '*.[jp][pn]g')) +
                     glob.glob(os.path.join(BASE, 'assets', 'deidades', deidad, '*.jpeg')))
    r = random.Random(semilla); pool = clips[:]; r.shuffle(pool); imgs = propias or ([imagen_diseno] if imagen_diseno else [])
    segs = []
    def nuevo(k): return os.path.join(tmp, f'seg{k:03d}.mp4')
    if darshan:
        fuente = pool[0] if pool else None
        o = nuevo(0)
        if fuente:
            m.sh(['ffmpeg', '-y', '-v', 'error', '-i', fuente, '-t', '3', '-an', '-vf',
                  f"scale={SW}:{SH}:force_original_aspect_ratio=increase,crop={SW}:{SH},fps={FPS},boxblur=30:3,eq=brightness=-0.32",
                  '-c:v', 'libx264', '-preset', 'veryfast', '-crf', '19', '-pix_fmt', 'yuv420p', o])
        else:
            m.sh(['ffmpeg', '-y', '-v', 'error', '-loop', '1', '-i', imgs[0], '-t', '3', '-vf',
                  f"scale={SW}:{SH}:force_original_aspect_ratio=increase,crop={SW}:{SH},fps={FPS},boxblur=30:3,eq=brightness=-0.32",
                  '-c:v', 'libx264', '-preset', 'veryfast', '-crf', '19', '-pix_fmt', 'yuv420p', o])
        segs.append(o); t = 3.0; k = 1
        while t < D - 0.01:
            d = min(6.5, D - t); o = nuevo(k)
            if pool: _seg_clip(o, pool[(k - 1) % len(pool)], 0, d, flash=(k == 1), lento=True)
            else: _seg_img(o, imgs[(k - 1) % len(imgs)], d, flash=(k == 1), semilla=f'{semilla}{k}', zoom=0.04)
            segs.append(o); t += d; k += 1
    else:
        cs = cortes_al_ritmo(golpes, D, cada=cada)
        for k, (a, b) in enumerate(zip(cs[:-1], cs[1:])):
            o = nuevo(k); flash = k > 0 and k % 2 == 0
            ultimo = k == len(cs) - 2
            if pool:
                clip = pool[0] if (k == 0 or ultimo) else pool[k % len(pool)]   # el final empalma con el inicio (bucle)
                _seg_clip(o, clip, 0 if (k == 0 or ultimo) else r.uniform(0, 2.5), b - a, flash and not ultimo)
            else:
                _seg_img(o, imgs[k % len(imgs)], b - a, flash and not ultimo, semilla=f'{semilla}{0 if ultimo else k}')
            segs.append(o)
    lst = os.path.join(tmp, 'segs.txt'); open(lst, 'w').write(''.join(f"file '{s}'\n" for s in segs))
    out = os.path.join(tmp, 'fondo_dyn.mp4')
    m.sh(['ffmpeg', '-y', '-v', 'error', '-f', 'concat', '-safe', '0', '-i', lst, '-t', f'{D}', '-c', 'copy', out])
    return out

# ---------- capas ----------
def pop(p):
    """3 versiones de una capa para el efecto de salto: 80% -> 112% -> 100%."""
    im = Image.open(p).convert('RGBA'); out = []
    for k, sc in enumerate((0.8, 1.12, 1.0)):
        q = p[:-4] + f'_pop{k}.png'
        if sc == 1.0: im.save(q); out.append(q); continue
        w2, h2 = int(SW * sc), int(SH * sc); r = im.resize((w2, h2), Image.LANCZOS); c = Image.new('RGBA', (SW, SH), (0, 0, 0, 0))
        if sc < 1: c.alpha_composite(r, ((SW - w2) // 2, (SH - h2) // 2))
        else: c = r.crop(((w2 - SW) // 2, (h2 - SH) // 2, (w2 - SW) // 2 + SW, (h2 - SH) // 2 + SH))
        c.save(q); out.append(q)
    return out

def _petalo(path, col):
    im = Image.new('RGBA', (90, 60), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.ellipse([5, 8, 85, 52], fill=col + (235,)); d.ellipse([20, 18, 60, 40], fill=tuple(min(255, c + 40) for c in col) + (200,))
    im.save(path); return path

def componer(fondo_mp4, pista, ini, D, capas, salida, tmp, petalos=14, campanas=(), semilla='x', extra=None):
    """capas: [(png, desde, hasta)] o [(png, desde, hasta, pop_bool)]. Si no se indica, salta (pop) si aparece despues de 0.05 s."""
    args = ['ffmpeg', '-y', '-v', 'error', '-i', fondo_mp4, '-stream_loop', '-1', '-ss', f'{ini:.2f}', '-t', f'{D}', '-i', pista]
    fc = '[0:v]format=rgba[v0];'; last = 'v0'; n = 2; r = random.Random(semilla)
    if petalos:
        cols = [(255, 140, 0), (255, 190, 40), (230, 60, 40), (255, 220, 120)]
        pp = [_petalo(os.path.join(tmp, f'pet{i}.png'), cols[i]) for i in range(4)]
        for i in range(petalos):
            args += ['-loop', '1', '-t', f'{D}', '-i', pp[i % 4]]
            sp = r.uniform(140, 260); x0 = r.uniform(0, SW); amp = r.uniform(30, 90); ph = r.uniform(0, 6); off = r.uniform(0, SH)
            fc += (f"[{n}:v]rotate=a='t*{r.uniform(0.6, 1.8):.2f}+{ph:.2f}':c=none:ow=100:oh=100[p{i}];"
                   f"[{last}][p{i}]overlay=x='{x0:.0f}+{amp:.0f}*sin(t*1.3+{ph:.2f})':y='mod(t*{sp:.0f}+{off:.0f},{SH + 200})-150':shortest=1[w{i}];")
            last = f'w{i}'; n += 1
    for k, c in enumerate(capas):
        p, a, b = c[0], c[1], c[2]; hace_pop = c[3] if len(c) > 3 else a > 0.05
        if hace_pop and b - a > 0.3:
            for j, (q, (x, y)) in enumerate(zip(pop(p), [(a, a + 0.06), (a + 0.06, a + 0.13), (a + 0.13, b)])):
                args += ['-i', q]; fc += f"[{last}][{n}:v]overlay=0:0:enable='between(t,{x:.2f},{y:.2f})'[c{k}_{j}];"; last = f'c{k}_{j}'; n += 1
        else:
            args += ['-i', p]; fc += f"[{last}][{n}:v]overlay=0:0:enable='between(t,{a:.2f},{b:.2f})'[c{k}];"; last = f'c{k}'; n += 1
    if extra: fc += f"[{last}]{extra}[vx];"; last = 'vx'
    fc += f"[{last}]format=yuv420p[vo];"
    if campanas:   # campana de templo sintetizada (parciales con caida): sonido propio
        expr = '+'.join(f"{a}*sin(2*PI*{fr}*t)*exp(-{dc}*t)" for fr, a, dc in [(523, 1, 1.2), (1067, .5, 1.8), (1647, .35, 2.4), (2260, .2, 3.2), (261, .4, .9)])
        partes = []
        for i, t0 in enumerate(campanas):
            fc += f"aevalsrc='0.30*({expr})':s=44100:d=3.5,adelay={int(t0 * 1000)}|{int(t0 * 1000)},apad=whole_dur={D}[b{i}];"; partes.append(f'[b{i}]')
        fc += f"[1:a]volume=0.85[mm];[mm]{''.join(partes)}amix=inputs={1 + len(partes)}:duration=first:normalize=0,"
    else:
        fc += "[1:a]"
    fc += f"afade=t=in:d=0.3,afade=t=out:st={D - 1:.2f}:d=1,loudnorm=I=-14:TP=-1.5:LRA=11[ao]"
    m.sh(args + ['-filter_complex', fc, '-map', '[vo]', '-map', '[ao]', '-t', f'{D}', '-c:v', 'libx264', '-preset', 'veryfast', '-crf', '20',
                 '-r', str(FPS), '-c:a', 'aac', '-b:a', '192k', '-ar', '48000', '-movflags', '+faststart', salida])
    return salida
