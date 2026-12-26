"""Shorts v3 · serie 2: 1 Short extra por ejecucion desde contenido/_shorts2/cola.json.
Formatos rotativos (deidad del dia, Gita, Kabir, quiz, japa 108, lista, estudiantes, cuenta regresiva).
1080x1920, ~30 s, sube EN PRIVADO Y PROGRAMADO (6:30 am India). Estado en contenido/_shorts2/subidos.json.
Fondos: clips de Ganesha (assets/videos_ganesha) para formatos de Ganesha; imagenes propias en
assets/deidades/<deidad>/ si existen; si no, fondo de diseno propio (degradado + simbolo dibujado)."""
import os, json, glob, random
from datetime import datetime, timezone, timedelta
from PIL import Image, ImageDraw, ImageFilter
import montaje as m, portadas_v3 as pv, dinamico_v3 as dy

BASE = m.BASE
CARP = os.path.join(BASE, 'contenido', '_shorts2')
SW, SH = 1080, 1920
GOLD, WHITE, CREAM = (255, 215, 90), (255, 255, 255), (255, 228, 195)
OSC = (20, 6, 0, 190)
PALETAS = {  # fondo arriba, fondo abajo, puntos, color de cabecera, simbolo
    'shiva':      ((18, 38, 80), (4, 8, 22), (150, 200, 255), (10, 30, 75, 220), 'ॐ'),
    'hanuman':    ((120, 40, 5), (25, 6, 0), (255, 170, 60), (150, 45, 0, 220), 'राम'),
    'lakshmi':    ((120, 15, 55), (28, 4, 14), (255, 200, 120), (150, 20, 60, 220), 'श्री'),
    'krishna':    ((15, 45, 95), (3, 10, 28), (120, 220, 255), (15, 50, 110, 220), 'ॐ'),
    'kabir':      ((70, 32, 12), (16, 6, 2), (255, 190, 90), (90, 40, 10, 220), '॥'),
    'estudiante': ((15, 30, 90), (3, 6, 25), (160, 190, 255), (10, 40, 110, 225), 'ॐ'),
    'ganesha':    ((90, 25, 5), (20, 5, 0), (255, 190, 90), (120, 10, 20, 220), 'ॐ'),
}
CIERRE = 'स्टेटस पर लगाएँ · शेयर करें'

# ---------- dibujo ----------
def lay(): return Image.new('RGBA', (SW, SH), (0, 0, 0, 0))
def f(n, s): return pv.fuente(n, s)
def fit(t, n, maxw, s, mn=30): return pv.ajustar(t, n, maxw, s, mn)
def card(d, box, fill=OSC, out=(255, 190, 60, 230), r=40, w=4): d.rounded_rectangle(box, radius=r, fill=fill, outline=out, width=w)
def txt(d, xy, t, n='baloo8.ttf', s=88, fill=GOLD, maxw=SW - 150, stroke=4):
    d.text(xy, t, font=fit(t, n, maxw, s), fill=fill, anchor='mm', stroke_width=stroke, stroke_fill=(50, 15, 0))
def marca(d): d.text((SW - 70, SH - 90), 'SpiritualWave', font=f('teko7_latin.ttf', 44), fill=(255, 255, 255, 190), anchor='ra')

def cabecera(titulo, sub, pal):
    a = lay(); d = ImageDraw.Draw(a); card(d, [60, 150, SW - 60, 410], fill=PALETAS[pal][3])
    txt(d, (SW // 2, 250), titulo, s=120, fill=WHITE if pal != 'ganesha' else GOLD)
    if sub: txt(d, (SW // 2, 355), sub, 'hind7.ttf', 54, WHITE, stroke=0)
    marca(d); return a

def bloque(lineas, y0, subs=(), fill=OSC, s=86, sub_s=48):
    a = lay(); d = ImageDraw.Draw(a)
    alto = 70 + 118 * len(lineas) + 66 * len(subs) + 20
    card(d, [55, y0, SW - 55, y0 + alto], fill=fill)
    y = y0 + 95
    for l in lineas: txt(d, (SW // 2, y), l, s=s); y += 118
    for t in subs: txt(d, (SW // 2, y - 15), t, 'hind7.ttf', sub_s, CREAM, stroke=0); y += 66
    return a, y0 + alto

def boton(texto, y, fill=(200, 20, 30, 225)):
    a = lay(); d = ImageDraw.Draw(a); card(d, [140, y, SW - 140, y + 110], fill=fill, out=(255, 255, 255, 0))
    txt(d, (SW // 2, y + 55), texto, 'hind7.ttf', 52, WHITE, stroke=0); return a

def fondo_diseno(pal, ruta, semilla, yrel=0.42):
    """Fondo propio: degradado, puntos de luz y el simbolo de la deidad con brillo. 100% original."""
    top, bot, dots, _, sim = PALETAS[pal]; w, h = 1260, 2240
    im = Image.new('RGB', (w, h)); d = ImageDraw.Draw(im)
    for y in range(h):
        t = y / h; d.line([(0, y), (w, y)], fill=tuple(int(top[i] * (1 - t) + bot[i] * t) for i in range(3)))
    q = Image.new('RGBA', (w // 4, h // 4), (0, 0, 0, 0)); qd = ImageDraw.Draw(q); r = random.Random(semilla)
    for _ in range(55):
        x, y, s = r.randint(0, w // 4), r.randint(0, h // 4), r.randint(2, 10)
        qd.ellipse([x - s, y - s, x + s, y + s], fill=dots + (r.randint(35, 120),))
    glow = Image.new('RGBA', (w // 4, h // 4), (0, 0, 0, 0)); gd = ImageDraw.Draw(glow)
    gd.text((w // 8, h // 4 * yrel), sim, font=f('baloo8.ttf', 150), fill=dots + (200,), anchor='mm')
    q.alpha_composite(glow.filter(ImageFilter.GaussianBlur(14)))
    im = im.convert('RGBA'); im.alpha_composite(q.filter(ImageFilter.GaussianBlur(1.5)).resize((w, h)))
    sd = ImageDraw.Draw(im); sd.text((w // 2, int(h * yrel)), sim, font=f('baloo8.ttf', 560), fill=dots + (70,), anchor='mm')
    im.convert('RGB').save(ruta); return ruta

# ---------- fondo en video ----------
def fondo(it, tmp, dur):
    pal = it.get('paleta', 'ganesha'); salida = os.path.join(tmp, 'fondo.mp4'); fr = int(dur * 25)
    clips = sorted(glob.glob(os.path.join(BASE, 'assets', 'videos_ganesha', '*.mp4')))
    imgs = sorted(glob.glob(os.path.join(BASE, 'assets', 'deidades', it.get('deidad', '-'), '*.[jp][pn]g')))
    if it.get('deidad') == 'ganesha' and clips:
        orden = clips[:]; random.Random(it['id']).shuffle(orden); n = 3; seg = dur / n; piezas = []
        for k in range(n):
            o = os.path.join(tmp, f'c{k}.mp4')
            m.sh(['ffmpeg', '-y', '-v', 'error', '-stream_loop', '-1', '-i', orden[k], '-t', f'{seg:.2f}', '-an', '-vf',
                  f'scale={SW}:{SH}:force_original_aspect_ratio=increase,crop={SW}:{SH},fps=25,eq=brightness=-0.05:saturation=1.1,vignette=PI/5',
                  '-c:v', 'libx264', '-preset', 'veryfast', '-crf', '20', '-pix_fmt', 'yuv420p', o]); piezas.append(o)
        lst = os.path.join(tmp, 'l.txt'); open(lst, 'w').write(''.join(f"file '{p}'\n" for p in piezas))
        m.sh(['ffmpeg', '-y', '-v', 'error', '-f', 'concat', '-safe', '0', '-i', lst, '-t', f'{dur}', '-c', 'copy', salida])
        return salida
    if imgs:  # imagen propia vertical con zoom lento
        img = random.Random(it['id']).choice(imgs)
    else:
        img = fondo_diseno(pal, os.path.join(tmp, 'fondo.png'), it['id'], 0.82 if it['formato'] == 'sabiduria' else 0.34)
    m.sh(['ffmpeg', '-y', '-v', 'error', '-loop', '1', '-i', img, '-t', f'{dur}', '-vf',
          f"scale={SW + 180}:{SH + 320}:force_original_aspect_ratio=increase,crop={SW + 180}:{SH + 320},"
          f"zoompan=z='1+0.0007*on':x='iw/2-iw/zoom/2':y='ih/2-ih/zoom/2':d={fr}:s={SW}x{SH}:fps=25,eq=brightness=-0.04,vignette=PI/5",
          '-c:v', 'libx264', '-preset', 'veryfast', '-crf', '20', '-pix_fmt', 'yuv420p', salida])
    return salida

# ---------- formatos: cada uno devuelve [(png, desde, hasta)] y duracion ----------
def guardar(tmp, im, nombre):
    p = os.path.join(tmp, nombre + '.png'); im.save(p); return p

def f_deidad(it, tmp, D):  # cabecera + mantra (lineas escalonadas) + significado + cierre
    pal = it['paleta']; L = [(guardar(tmp, cabecera(it['cabecera'], it.get('sub'), pal), 'cab'), 0.2, D)]
    lineas = it['lineas']; y0 = 1020
    a, fin = bloque(lineas, y0, s=it.get('tam', 84)); L.append((guardar(tmp, a, 'm'), 1.2, D))
    if it.get('sig'):
        b, _ = bloque([], fin + 25, subs=it['sig'], fill=(120, 10, 20, 215)); L.append((guardar(tmp, b, 's'), 5.0, D))
    L.append((guardar(tmp, boton(it.get('cierre', CIERRE), 1700), 'c'), D - 6, D))
    return L

def f_sabiduria(it, tmp, D):  # Gita / Kabir: verso arriba, significado, leccion
    pal = it['paleta']; L = [(guardar(tmp, cabecera(it['cabecera'], it.get('sub'), pal), 'cab'), 0.2, D)]
    a, fin = bloque(it['lineas'], 560, s=it.get('tam', 80)); L.append((guardar(tmp, a, 'v'), 1.0, D))
    b, fin2 = bloque([], fin + 30, subs=it['sig'], fill=(120, 10, 20, 215), sub_s=50); L.append((guardar(tmp, b, 's'), 6.0, D))
    if it.get('leccion'):
        c, _ = bloque([], fin2 + 30, subs=[it['leccion']], fill=(20, 90, 50, 225), sub_s=52); L.append((guardar(tmp, c, 'l'), 13.0, D))
    return L

def f_quiz(it, tmp, D):
    pal = it.get('paleta', 'ganesha'); L = [(guardar(tmp, cabecera(it['cabecera'], None, pal), 'cab'), 0, D)]
    q = lay(); d = ImageDraw.Draw(q); card(d, [60, 450, SW - 60, 650]); txt(d, (SW // 2, 550), it['pregunta'], s=82)
    L.append((guardar(tmp, q, 'q'), 0.3, D))
    def opciones(ok=None):
        im = lay(); d = ImageDraw.Draw(im)
        for i, t in enumerate(it['opciones']):
            y = 1180 + i * 175; good = ok == i
            card(d, [120, y, SW - 120, y + 140], fill=(20, 120, 40, 235) if good else OSC, out=(255, 255, 255, 220) if good else (255, 190, 60, 210))
            d.text((200, y + 70), 'ABC'[i], font=f('teko7_latin.ttf', 84), fill=GOLD, anchor='mm'); txt(d, (SW // 2 + 30, y + 70), t, s=76, fill=WHITE, maxw=SW - 420)
        return im
    L += [(guardar(tmp, opciones(), 'o0'), 1.2, 8.5), (guardar(tmp, opciones(it['correcta']), 'o1'), 8.5, D)]
    for i, n in enumerate('54321'):
        t = lay(); d = ImageDraw.Draw(t); d.ellipse([SW // 2 - 115, 790, SW // 2 + 115, 1020], fill=(200, 20, 30, 235))
        txt(d, (SW // 2, 905), n, 'teko7_latin.ttf', 190, WHITE, stroke=0); L.append((guardar(tmp, t, f't{i}'), 3.5 + i, 4.5 + i))
    r = lay(); d = ImageDraw.Draw(r); card(d, [80, 730, SW - 80, 1100], fill=(20, 120, 40, 238), out=(255, 255, 255, 220))
    txt(d, (SW // 2, 820), 'सही जवाब: ' + it['opciones'][it['correcta']], s=86, fill=WHITE)
    for k, t in enumerate(it['dato'][:2]): txt(d, (SW // 2, 925 + k * 70), t, 'hind7.ttf', 48, WHITE, stroke=0)
    txt(d, (SW // 2, 1060), 'आपका जवाब सही था? कमेंट में बताएँ', 'hind7.ttf', 42, CREAM, stroke=0)
    L.append((guardar(tmp, r, 'r'), 8.5, D))
    return L

def f_jaap(it, tmp, D):  # contador 1..108 con anillo; el numero lo dibuja ffmpeg (drawtext)
    pal = it.get('paleta', 'ganesha'); L = [(guardar(tmp, cabecera(it['cabecera'], it.get('sub'), pal), 'cab'), 0, D)]
    a, _ = bloque([it['mantra']], 1320, subs=[it['translit']], s=96); L.append((guardar(tmp, a, 'm'), 0, D))
    pasos = 27; cx, cy, r = SW // 2, 940, 210
    for k in range(pasos):
        im = lay(); d = ImageDraw.Draw(im)
        d.ellipse([cx - r, cy - r, cx + r, cy + r], fill=(15, 5, 0, 175), outline=(255, 255, 255, 60), width=22)
        d.arc([cx - r, cy - r, cx + r, cy + r], -90, -90 + 360 * (k + 1) / pasos, fill=GOLD, width=22)
        d.text((cx, cy + 105), '/ 108', font=f('teko7_latin.ttf', 66), fill=GOLD, anchor='mm')
        t0 = 0.5 + k * (D - 1.0) / pasos; t1 = 0.5 + (k + 1) * (D - 1.0) / pasos if k < pasos - 1 else D
        L.append((guardar(tmp, im, f'a{k}'), round(t0, 2), round(t1, 2)))
    return L

def f_lista(it, tmp, D):
    pal = it.get('paleta', 'ganesha'); L = [(guardar(tmp, cabecera(it['cabecera'], it.get('sub'), pal), 'cab'), 0, D)]
    for i, (t, s) in enumerate(it['items']):
        im = lay(); d = ImageDraw.Draw(im); y = 900 + i * 235
        card(d, [70, y, SW - 70, y + 205]); d.ellipse([105, y + 55, 205, y + 155], fill=(200, 20, 30, 245))
        d.text((155, y + 105), str(i + 1), font=f('teko7_latin.ttf', 84), fill=WHITE, anchor='mm')
        d.text((240, y + 75), t, font=fit(t, 'baloo8.ttf', SW - 360, 70), fill=GOLD, anchor='lm', stroke_width=3, stroke_fill=(50, 15, 0))
        d.text((240, y + 150), s, font=fit(s, 'hind7.ttf', SW - 360, 46), fill=CREAM, anchor='lm')
        L.append((guardar(tmp, im, f'i{i}'), 1.5 + i * 3.0, D))
    L.append((guardar(tmp, boton(it.get('cierre', 'पूरी कथा · SpiritualWave चैनल पर'), 1640), 'c'), D - 7, D))
    return L

def f_cuenta(it, tmp, D):
    pal = it.get('paleta', 'ganesha'); L = [(guardar(tmp, cabecera(it['cabecera'], None, pal), 'cab'), 0, D)]
    c = lay(); d = ImageDraw.Draw(c); cx, cy = SW // 2, 1000
    d.ellipse([cx - 210, cy - 210, cx + 210, cy + 210], fill=(15, 5, 0, 195), outline=GOLD, width=12)
    txt(d, (cx, cy - 20), str(it['dias']), 'teko7_latin.ttf', 270, GOLD, stroke=0); txt(d, (cx, cy + 135), 'दिन', s=80, fill=WHITE)
    L.append((guardar(tmp, c, 'n'), 0.8, D))
    a, _ = bloque([it['fecha']], 1290, subs=it.get('sig', []), s=78); L.append((guardar(tmp, a, 'f'), 2.5, D))
    return L

def envolver(t, maxc=26):
    pal, lin, out = t.split(), '', []
    for w in pal:
        if len(lin) + len(w) + 1 > maxc and lin: out.append(lin); lin = w
        else: lin = (lin + ' ' + w).strip()
    return out + ([lin] if lin else [])

def grande(lineas, y, s=150, col=GOLD, sub=None, caja=True):
    a = lay(); d = ImageDraw.Draw(a)
    alto = len(lineas) * int(s * 1.15) + (75 if sub else 0) + 60
    if caja: card(d, [60, y - alto // 2, SW - 60, y + alto // 2], fill=(15, 4, 0, 178))
    yy = y - alto // 2 + 30 + int(s * 0.6)
    for l in lineas:
        d.text((SW // 2, yy), l, font=fit(l, 'baloo8.ttf', SW - 170, s), fill=col, anchor='mm', stroke_width=7, stroke_fill=(40, 10, 0)); yy += int(s * 1.15)
    if sub: d.text((SW // 2, yy - 10), sub, font=fit(sub, 'hind7.ttf', SW - 170, 56), fill=WHITE, anchor='mm', stroke_width=3, stroke_fill=(30, 8, 0))
    return a

GANCHOS_GANESHA = [['सुबह-सुबह', 'बप्पा का मंत्र'], ['गणपति बप्पा', 'मोरया!'], ['रोज़ सुनें', 'बप्पा का मंत्र'], ['हर शुभ काम से पहले', 'यह मंत्र']]
GANCHOS = {'ganesha': ['सुबह-सुबह', 'बप्पा का मंत्र'], 'shiva': ['महादेव का', 'शक्तिशाली मंत्र'], 'hanuman': ['मंगलवार को', 'हनुमान जी का पाठ'],
           'lakshmi': ['शुक्रवार को', 'माँ लक्ष्मी का मंत्र'], 'estudiante': ['पढ़ाई से पहले', 'यह श्लोक'], 'krishna': ['गीता का', 'अनमोल ज्ञान']}

def f_mantra_ritmo(it, tmp, D):  # gancho grande + mantra que salta al ritmo + pie + cierre
    golpes = it.get('_golpes') or [0.5 * k for k in range(1, 80)]
    gancho = it.get('gancho') or (random.Random(it['id']).choice(GANCHOS_GANESHA) if it['deidad'] == 'ganesha' else GANCHOS.get(it['deidad'], GANCHOS_GANESHA[0]))
    L = [(guardar(tmp, grande(gancho, 760, 140, sub=it.get('cabecera')), 'hk'), 0, 2.6)]
    lineas = it.get('lineas') or [it.get('mantra', '')]
    palabras = lineas[0].split() if len(lineas) == 1 and len(lineas[0].split()) <= 5 else lineas
    marcas = [b for i, b in enumerate(golpes) if i % 4 == 0 and 2.6 <= b < D - 2.5]
    for k, (a, b) in enumerate(zip(marcas, marcas[1:] + [D - 2.5])):
        w = palabras[k % len(palabras)]; corta = len(w) <= 10
        L.append((guardar(tmp, grande([w], 1000, 230 if corta else 110, col=GOLD if k % 2 == 0 else WHITE, caja=not corta), f'w{k}'), round(a, 2), round(b, 2)))
    if it.get('sig'):
        L.append((guardar(tmp, grande([it['sig'][0]], 1660, 54, col=CREAM), 'pie'), 2.6, D - 2.5, False))
    L.append((guardar(tmp, grande([it.get('cierre', CIERRE)], 960, 96, sub=it.get('cierre_sub', 'जय श्री गणेश' if it['deidad'] == 'ganesha' else None)), 'fin'), D - 2.5, D))
    return L

def f_darshan(it, tmp, D):  # borroso + 3-2-1 + destello y campana (en el fondo) + mantra + cierre
    L = [(guardar(tmp, grande(['आज के दर्शन'], 700, 140, sub=it.get('cabecera')), 'dt'), 0, 3.0)]
    for i, n in enumerate('321'):
        L.append((guardar(tmp, grande([n], 1150, 300, col=WHITE, caja=False), f'dc{i}'), float(i), i + 1.0))
    lineas = it.get('lineas') or [it.get('mantra', '')]
    a, fin = bloque(lineas, 1180 if len(lineas) <= 2 else 980, s=it.get('tam', 84)); L.append((guardar(tmp, a, 'dm'), 4.5, D - 2.5))
    if it.get('sig'):
        b, _ = bloque([], fin + 25, subs=it['sig'], fill=(120, 10, 20, 215)); L.append((guardar(tmp, b, 'ds'), 7.0, D - 2.5))
    L.append((guardar(tmp, grande([it.get('cierre', 'परिवार को भी दर्शन कराएँ')], 900, 96, sub='शेयर करें'), 'df'), D - 2.5, D))
    return L

def f_katha_rapida(it, tmp, D):  # pregunta gancho + frases cortas que saltan + cierre al video completo
    frases = it['frases']; L = [(guardar(tmp, grande(it['gancho'], 820, 135, sub=it.get('gancho_sub')), 'k0'), 0, 3.0)]
    paso = (D - 6.0) / max(1, len(frases)); t = 3.0
    for k, l in enumerate(frases):
        L.append((guardar(tmp, grande(l, 1180, 112, col=GOLD if k % 2 == 0 else WHITE), f'k{k + 1}'), round(t, 2), round(t + paso, 2))); t += paso
    L.append((guardar(tmp, grande(it.get('fin', ['पूरी कथा', 'चैनल पर']), 900, 130, sub=it.get('fin_sub', 'आगे क्या हुआ? देखें पूरा वीडियो')), 'kf'), D - 3.0, D))
    return L

FORMATOS = {'deidad': f_deidad, 'sabiduria': f_sabiduria, 'quiz': f_quiz, 'jaap': f_jaap, 'lista': f_lista, 'cuenta': f_cuenta,
            'mantra_ritmo': f_mantra_ritmo, 'darshan': f_darshan, 'katha_rapida': f_katha_rapida}

ROTACION = ['mantra_ritmo', 'darshan', 'deidad']

def estilo(it):
    if it.get('estilo'): return it['estilo']
    if it['formato'] == 'deidad':
        from datetime import date as _d
        return ROTACION[_d.fromisoformat(it['publicar'][:10]).toordinal() % 3]
    return it['formato']

def render(it, tmp, salida):
    """Motor dinamico: fondo cortado al ritmo + petalos + textos con salto. Mismo texto de siempre, otra energia."""
    os.makedirs(tmp, exist_ok=True)
    it = dict(it); fmt = estilo(it); it['formato'] = fmt
    D = float(it.get('duracion', 22 if fmt == 'katha_rapida' else (36 if fmt == 'jaap' else 28)))
    texto = ' '.join(it.get('lineas', []) + [it.get('mantra', '')])
    pista, ini, golpes = dy.pista_para(texto, it.get('deidad', 'ganesha'), it['id'], tranquila=fmt in ('darshan', 'jaap', 'sabiduria'))
    it['_golpes'] = golpes
    capas = FORMATOS[fmt](it, tmp, D)
    diseno = fondo_diseno(it.get('paleta', 'ganesha'), os.path.join(tmp, 'diseno.png'), it['id'], 0.82 if fmt == 'sabiduria' else 0.34)
    bg = dy.fondo(it.get('deidad', 'ganesha'), it['id'], D, golpes, os.path.join(tmp, 'f'), imagen_diseno=diseno,
                  darshan=fmt == 'darshan', cada=4 if fmt in ('sabiduria', 'jaap', 'quiz') else 3)
    extra = None
    if fmt == 'jaap':
        capas = [(c[0], c[1], c[2], False) for c in capas]   # el anillo del contador no salta
        fnt = os.path.join(BASE, 'assets', 'fonts', 'teko7_latin.ttf').replace('\\', '/').replace(':', r'\:')
        paso = (D - 1.0) / 108
        extra = (f"drawtext=fontfile='{fnt}':text='%{{eif\\:min(108\\,max(1\\,floor((t-0.5)/{paso:.4f})+1))\\:d}}':"
                 f"fontsize=200:fontcolor=white:x=(w-text_w)/2:y=940-text_h/2-40")
    return dy.componer(bg, pista, ini, D, capas, salida, tmp, petalos=0 if fmt in ('sabiduria', 'quiz', 'jaap') else 14,
                       campanas=(3.0, 9.5) if fmt == 'darshan' else (), semilla=it['id'], extra=extra)

def video_largo(ref):
    if not ref: return None
    s = os.path.join(BASE, 'contenido', ref, 'subido.json')
    return json.load(open(s, encoding='utf-8-sig'))['video_id'] if os.path.exists(s) else None

AVISO_IA = ("\n\nदृश्य और संगीत AI टूल की मदद से बनाए गए हैं; मंत्र, श्लोक और अर्थ पारंपरिक ग्रंथों पर आधारित हैं। "
            "Visuals and music were made with the help of AI tools; texts and meanings follow traditional sources.")

def uno(yt, avisar):
    cola_p, est_p = os.path.join(CARP, 'cola.json'), os.path.join(CARP, 'subidos.json')
    if not os.path.exists(cola_p): return False
    cola = json.load(open(cola_p, encoding='utf-8-sig'))
    est = json.load(open(est_p, encoding='utf-8-sig')) if os.path.exists(est_p) else {}
    ahora = datetime.now(timezone.utc)
    for it in cola:
        if it['id'] in est: continue
        pub = datetime.fromisoformat(it['publicar'].replace('Z', '+00:00'))
        if pub < ahora + timedelta(hours=1):
            est[it['id']] = {'saltado': 'fecha pasada'}; continue
        tmp = os.path.join('/tmp', 'short2_' + it['id']); salida = os.path.join(tmp, it['id'] + '.mp4')
        render(it, tmp, salida)
        from googleapiclient.http import MediaFileUpload
        largo = video_largo(it.get('video_largo'))
        titulo = it['titulo'] if '#shorts' in it['titulo'].lower() else it['titulo'] + ' #Shorts'
        desc = it['descripcion'] + (f"\n\nपूरा वीडियो: https://youtu.be/{largo}" if largo else '') + AVISO_IA + '\n\n' + it.get('hashtags', '#Shorts')
        body = {'snippet': {'title': titulo[:100], 'description': desc[:4900], 'tags': it.get('tags', []) + ['sw3', 'sw3_short2'],
                            'categoryId': it.get('categoria', '10'), 'defaultLanguage': 'hi', 'defaultAudioLanguage': 'hi'},
                'status': {'privacyStatus': 'private', 'publishAt': pub.strftime('%Y-%m-%dT%H:%M:%SZ'), 'selfDeclaredMadeForKids': False,
                           'containsSyntheticMedia': True, 'embeddable': True, 'license': 'youtube'}}
        try:
            r = yt.videos().insert(part='snippet,status', body=body, media_body=MediaFileUpload(salida, chunksize=-1, resumable=True)).execute()
        except Exception as e:
            if 'containsSyntheticMedia' not in str(e): raise
            body['status'].pop('containsSyntheticMedia', None)
            r = yt.videos().insert(part='snippet,status', body=body, media_body=MediaFileUpload(salida, chunksize=-1, resumable=True)).execute()
        est[it['id']] = {'video_id': r['id'], 'url': f"https://youtu.be/{r['id']}", 'publicar': it['publicar'], 'subido': ahora.isoformat(timespec='seconds')}
        json.dump(est, open(est_p, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
        avisar(f"📱 <b>SHORT SERIE 2</b> (en privado)\n{titulo}\n🔗 https://youtu.be/{r['id']}\n📅 Se publica solo: {it['publicar'][:16].replace('T', ' ')} UTC")
        return True
    json.dump(est, open(est_p, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    return False
