"""Shorts v3: 1 Short por ejecucion desde contenido/_shorts/cola.json (vertical 1080x1920, ~45 s).
Tus clips verticales de Ganesha + tu musica + letra y significado en pantalla + tarjeta final al video largo.
Sube EN PRIVADO Y PROGRAMADO. Estado en contenido/_shorts/subidos.json (lo guarda el workflow)."""
import os, json, glob, random
from datetime import datetime, timezone, timedelta
from PIL import Image, ImageDraw
import montaje as m, portadas_v3 as pv

BASE = m.BASE
CARP = os.path.join(BASE, 'contenido', '_shorts')
SW, SH, DUR = 1080, 1920, 45.0

def clips_verticales():
    c = []
    for ext in ('mp4', 'mov', 'webm', 'm4v'):
        c += glob.glob(os.path.join(BASE, 'assets', 'videos_ganesha', f'*.{ext}'))
    return sorted(c)

def png_capas(it, tmp):
    """3 capas: cabecera (siempre), tarjeta de letra (2-40 s), tarjeta final (40-45 s)."""
    cab = Image.new('RGBA', (SW, SH), (0, 0, 0, 0)); d = ImageDraw.Draw(cab)
    d.rounded_rectangle([60, 150, SW - 60, 400], radius=36, fill=(20, 6, 0, 170), outline=(255, 195, 70, 230), width=4)
    d.text((SW // 2, 240), it['cabecera'], font=pv.ajustar(it['cabecera'], 'baloo8.ttf', SW - 200, 92, 50), fill=(255, 215, 90),
           anchor='mm', stroke_width=3, stroke_fill=(60, 20, 0))
    d.text((SW // 2, 335), it.get('sub', ''), font=pv.ajustar(it.get('sub', ''), 'hind7.ttf', SW - 200, 46, 30), fill=(255, 255, 255), anchor='mm')
    d.text((SW - 70, SH - 90), 'SpiritualWave', font=pv.fuente('teko7_latin.ttf', 44), fill=(255, 255, 255, 190), anchor='ra')
    p1 = os.path.join(tmp, 's_cab.png'); cab.save(p1)
    let = Image.new('RGBA', (SW, SH), (0, 0, 0, 0)); d = ImageDraw.Draw(let)
    import textwrap
    lineas = [l for l in it['deva'].split('\n') if l.strip()]
    tr = textwrap.wrap(it.get('translit', ''), 34); sg = textwrap.wrap(it.get('sig', ''), 32)[:3]
    alto = 60 + 105 * len(lineas) + 58 * len(tr) + 56 * len(sg) + 50
    y0 = 1180 - alto // 2
    d.rounded_rectangle([50, y0, SW - 50, y0 + alto], radius=36, fill=(15, 5, 0, 185), outline=(255, 190, 60, 230), width=3)
    y = y0 + 80
    for ln in lineas:
        d.text((SW // 2, y), ln, font=pv.ajustar(ln, 'baloo8.ttf', SW - 160, 84, 44), fill=(255, 215, 90), anchor='mm', stroke_width=3, stroke_fill=(60, 20, 0)); y += 105
    for ln in tr:
        d.text((SW // 2, y), ln, font=pv.fuente('baloo8.ttf', 44), fill=(255, 255, 255), anchor='mm'); y += 58
    for ln in sg:
        d.text((SW // 2, y), ln, font=pv.fuente('hind7.ttf', 42), fill=(255, 225, 190), anchor='mm'); y += 56
    p2 = os.path.join(tmp, 's_letra.png'); let.save(p2)
    fin = Image.new('RGBA', (SW, SH), (0, 0, 0, 0)); d = ImageDraw.Draw(fin)
    d.rounded_rectangle([80, 820, SW - 80, 1180], radius=40, fill=(200, 20, 30, 225))
    d.text((SW // 2, 940), 'पूरा वीडियो देखें', font=pv.fuente('baloo8.ttf', 96), fill=(255, 255, 255), anchor='mm')
    d.text((SW // 2, 1065), it.get('final', 'अर्थ सहित · SpiritualWave चैनल पर'), font=pv.ajustar(it.get('final', 'अर्थ सहित · SpiritualWave चैनल पर'), 'hind7.ttf', SW - 220, 50, 30),
           fill=(255, 255, 255), anchor='mm')
    p3 = os.path.join(tmp, 's_fin.png'); fin.save(p3)
    return p1, p2, p3

def render(it, tmp, salida):
    os.makedirs(tmp, exist_ok=True)
    clips = clips_verticales()
    if not clips:
        raise RuntimeError("no hay clips verticales en assets/videos_ganesha")
    orden = clips[:]; random.Random(it['id']).shuffle(orden)
    piezas = []
    for k in range(4):   # 4 clips de ~11.5 s
        out = os.path.join(tmp, f's_clip{k}.mp4')
        m.sh(['ffmpeg', '-y', '-v', 'error', '-stream_loop', '-1', '-i', orden[k % len(orden)], '-t', '11.5', '-an', '-vf',
              f'scale={SW}:{SH}:force_original_aspect_ratio=increase,crop={SW}:{SH},fps=25,eq=saturation=1.12,fade=t=in:st=0:d=0.4,fade=t=out:st=11.1:d=0.4',
              '-c:v', 'libx264', '-preset', 'veryfast', '-crf', '20', '-pix_fmt', 'yuv420p', out])
        piezas.append(out)
    lst = os.path.join(tmp, 's_lista.txt'); open(lst, 'w').write(''.join(f"file '{p}'\n" for p in piezas))
    fondo = os.path.join(tmp, 's_fondo.mp4')
    m.sh(['ffmpeg', '-y', '-v', 'error', '-f', 'concat', '-safe', '0', '-i', lst, '-t', f'{DUR}', '-c', 'copy', fondo])
    pistas = sorted(glob.glob(os.path.join(BASE, it['musica'])))
    if not pistas:
        raise RuntimeError(f"no hay musica en {it['musica']}")
    pista = pistas[int(it.get('pista', 0)) % len(pistas)]
    p1, p2, p3 = png_capas(it, tmp)
    fc = (f"[0:v]format=rgba[v0];[v0][2:v]overlay=0:0[v1];[v1][3:v]overlay=0:0:enable='between(t,1.5,{DUR - 5:.1f})'[v2];"
          f"[v2][4:v]overlay=0:0:enable='gte(t,{DUR - 5:.1f})',format=yuv420p[vo];"
          f"[1:a]afade=t=in:d=1,afade=t=out:st={DUR - 3:.1f}:d=3,loudnorm=I=-14:TP=-1.5:LRA=11[ao]")
    m.sh(['ffmpeg', '-y', '-v', 'error', '-i', fondo, '-stream_loop', '-1', '-ss', str(it.get('inicio', 0)), '-t', f'{DUR}', '-i', pista,
          '-loop', '1', '-i', p1, '-loop', '1', '-i', p2, '-loop', '1', '-i', p3, '-filter_complex', fc, '-map', '[vo]', '-map', '[ao]',
          '-t', f'{DUR}', '-c:v', 'libx264', '-preset', 'veryfast', '-crf', '20', '-r', '25', '-c:a', 'aac', '-b:a', '192k', '-ar', '48000',
          '-movflags', '+faststart', salida])
    return salida

def video_largo(ref):
    if not ref:
        return None
    s = os.path.join(BASE, 'contenido', ref, 'subido.json')
    if os.path.exists(s):
        return json.load(open(s, encoding='utf-8-sig'))['video_id']
    return ref if len(ref) == 11 and '_' not in ref[:3] else None

def uno(yt, avisar):
    cola_p, est_p = os.path.join(CARP, 'cola.json'), os.path.join(CARP, 'subidos.json')
    if not os.path.exists(cola_p):
        return False
    cola = json.load(open(cola_p, encoding='utf-8-sig'))
    est = json.load(open(est_p, encoding='utf-8-sig')) if os.path.exists(est_p) else {}
    ahora = datetime.now(timezone.utc)
    for it in cola:
        if it['id'] in est:
            continue
        pub = datetime.fromisoformat(it['publicar'].replace('Z', '+00:00'))
        if pub < ahora + timedelta(hours=1):
            est[it['id']] = {'saltado': 'fecha pasada'}; continue
        largo = video_largo(it.get('video_largo'))
        if it.get('video_largo') and not largo:
            continue   # su video largo aun no esta subido: espera
        tmp = os.path.join('/tmp', 'short_' + it['id']); salida = os.path.join(tmp, it['id'] + '.mp4')
        render(it, tmp, salida)
        from googleapiclient.http import MediaFileUpload
        titulo = it['titulo'] if '#shorts' in it['titulo'].lower() else it['titulo'] + ' #Shorts'
        desc = it['descripcion'] + (f"\n\nपूरा वीडियो (अर्थ सहित): https://youtu.be/{largo}" if largo else '') + \
            "\n\nसंगीत AI टूल की मदद से बनाया गया है; मंत्र और अर्थ पारंपरिक ग्रंथों पर आधारित हैं। Music made with the help of AI tools.\n\n#Ganesha #GaneshMantra #Shorts"
        body = {'snippet': {'title': titulo[:100], 'description': desc[:4900], 'tags': it.get('tags', []) + ['sw3', 'sw3_short'],
                            'categoryId': '10', 'defaultLanguage': 'hi', 'defaultAudioLanguage': 'hi'},
                'status': {'privacyStatus': 'private', 'publishAt': pub.strftime('%Y-%m-%dT%H:%M:%SZ'), 'selfDeclaredMadeForKids': False,
                           'containsSyntheticMedia': True, 'embeddable': True, 'license': 'youtube'}}
        try:
            r = yt.videos().insert(part='snippet,status', body=body, media_body=MediaFileUpload(salida, chunksize=-1, resumable=True)).execute()
        except Exception as e:
            if 'containsSyntheticMedia' not in str(e):
                raise
            body['status'].pop('containsSyntheticMedia', None)
            r = yt.videos().insert(part='snippet,status', body=body, media_body=MediaFileUpload(salida, chunksize=-1, resumable=True)).execute()
        est[it['id']] = {'video_id': r['id'], 'url': f"https://youtu.be/{r['id']}", 'publicar': it['publicar'],
                         'subido': ahora.isoformat(timespec='seconds')}
        json.dump(est, open(est_p, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
        avisar(f"📱 <b>SHORT NUEVO</b> (en privado)\n{titulo}\n🔗 https://youtu.be/{r['id']}\n📅 Se publica solo: {it['publicar'][:16].replace('T', ' ')} UTC"
               + (f"\n➡️ Lleva a: https://youtu.be/{largo}" if largo else ''))
        return True
    json.dump(est, open(est_p, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    return False
