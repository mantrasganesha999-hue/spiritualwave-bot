"""SOLO LECTURA. Revision completa del canal desde la monetizacion (17-dic-2026).
No cambia nada en YouTube. Guarda todo tambien en revision_AAAAMMDD.txt (para adjuntarlo en el chat).
Uso (PowerShell, en C:\\SpiritualWave):  .\\env\\Scripts\\python.exe scripts\\revision_monetizacion.py"""
import os, sys, json, glob, pickle
from datetime import date, timedelta, datetime
from googleapiclient.discovery import build
from google.auth.transport.requests import Request

BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
MONET = date(2026, 12, 17)            # dia de la aprobacion en el YPP
FIN = date.today() - timedelta(days=1)  # Analytics llega con ~1-2 dias de retraso
INI = date(2026, 12, 1)
salida = open(os.path.join(BASE, f'revision_{date.today():%Y%m%d}.txt'), 'w', encoding='utf-8')
def p(*a):
    t = ' '.join(str(x) for x in a); print(t); salida.write(t + '\n')

cred = pickle.load(open(os.path.join(BASE, 'token.pickle'), 'rb'))
if cred.expired and cred.refresh_token:
    cred.refresh(Request())
yt = build('youtube', 'v3', credentials=cred)
ya = build('youtubeAnalytics', 'v2', credentials=cred)
def q(a, b, **kw):
    return ya.reports().query(ids='channel==MINE', startDate=str(a), endDate=str(b), **kw).execute().get('rows') or []
def seguro(nombre, fn):
    try: return fn()
    except Exception as e:
        p(f'  (no disponible: {nombre}: {str(e)[:160]})'); return None
def titulos(ids):
    out = {}
    ids = list(ids)
    for i in range(0, len(ids), 50):
        r = yt.videos().list(part='snippet,contentDetails,status', id=','.join(ids[i:i + 50])).execute()
        for v in r.get('items', []):
            out[v['id']] = {'t': v['snippet']['title'], 'pub': v['snippet'].get('publishedAt', '')[:10],
                            'dur': v['contentDetails'].get('duration', ''), 'estado': v['status'].get('privacyStatus')}
    return out
def mmss(s): s = int(s or 0); return f'{s // 60}:{s % 60:02d}'

p('=' * 70); p(f'REVISION DEL CANAL · {datetime.now():%Y-%m-%d %H:%M} · datos hasta {FIN}'); p('=' * 70)

# 1) Canal
ch = yt.channels().list(part='statistics,snippet', mine=True).execute()['items'][0]
st = ch['statistics']
p(f"\n1) CANAL: {ch['snippet']['title']}")
p(f"   Suscriptores: {st.get('subscriberCount')} | Vistas totales: {st.get('viewCount')} | Videos (publicos): {st.get('videoCount')}")

# 2) Dia a dia
p(f'\n2) DIA A DIA desde {INI} (vistas | horas | subs ganados-perdidos)')
dias = q(INI, FIN, metrics='views,estimatedMinutesWatched,subscribersGained,subscribersLost', dimensions='day', sort='day')
antes = [r for r in dias if r[0] < str(MONET)]; despues = [r for r in dias if r[0] >= str(MONET)]
for d, v, m, sg, sl in dias:
    marca = ' <- aprobado' if d == str(MONET) else ''
    p(f'   {d}: {int(v):>5} vistas | {m / 60:5.1f} h | +{int(sg)} -{int(sl)}  {"#" * int(v // 25)}{marca}')
def prom(rows, i): return sum(r[i] for r in rows) / max(1, len(rows))
p(f'   PROMEDIO/dia antes del 17-dic: {prom(antes, 1):.0f} vistas, {prom(antes, 2) / 60:.1f} h')
p(f'   PROMEDIO/dia desde el 17-dic:  {prom(despues, 1):.0f} vistas, {prom(despues, 2) / 60:.1f} h')

# 3) Ingresos (necesita permiso monetario; si el token no lo tiene, lo dice y sigue)
p(f'\n3) INGRESOS desde {MONET} (USD estimados)')
r = seguro('ingresos', lambda: q(MONET, FIN, metrics='estimatedRevenue,estimatedAdRevenue,monetizedPlaybacks,playbackBasedCpm,cpm', dimensions='day', sort='day'))
if r:
    for d, rev, ad, mp, pcpm, cpm in r:
        p(f'   {d}: ${rev:6.2f} | anuncios ${ad:6.2f} | reproducciones con anuncio {int(mp):>4} | RPM por reprod. ${pcpm:5.2f}')
    tot = sum(x[1] for x in r); p(f'   TOTAL: ${tot:.2f}  | promedio ${tot / max(1, len(r)):.2f}/dia')
elif r is None:
    p('   -> Para ver ingresos aqui hay que volver a autorizar con el permiso "yt-analytics-monetary.readonly".')
    p('      Mientras tanto: Studio > Estadisticas > Ingresos (captura de pantalla).')
else:
    p('   Todavia no hay datos de ingresos (YouTube los muestra con 2-3 dias de retraso).')

# 4) Shorts vs videos largos vs directos
p(f'\n4) POR TIPO DE CONTENIDO desde {MONET}')
r = seguro('tipo', lambda: q(MONET, FIN, metrics='views,estimatedMinutesWatched,averageViewPercentage,subscribersGained', dimensions='creatorContentType'))
for t, v, m, avp, sg in (r or []):
    p(f'   {t:<18} {int(v):>6} vistas | {m / 60:6.1f} h | ven en promedio {avp:4.1f}% | +{int(sg)} subs')

# 5) De donde llegan las vistas
p(f'\n5) FUENTES DE TRAFICO desde {MONET}')
for t, v, m in seguro('trafico', lambda: q(MONET, FIN, metrics='views,estimatedMinutesWatched', dimensions='insightTrafficSourceType', sort='-views')) or []:
    p(f'   {t:<22} {int(v):>6} vistas | {m / 60:6.1f} h')

# 6) Paises
p(f'\n6) PAISES (top 10) desde {MONET}')
for c, v, m in (seguro('paises', lambda: q(MONET, FIN, metrics='views,estimatedMinutesWatched', dimensions='country', sort='-views', maxResults=10)) or []):
    p(f'   {c}: {int(v):>6} vistas | {m / 60:6.1f} h')

# 7) Top 25 videos desde la monetizacion
p(f'\n7) TOP 25 VIDEOS desde {MONET}')
top = q(MONET, FIN, metrics='views,estimatedMinutesWatched,averageViewDuration,averageViewPercentage,subscribersGained', dimensions='video', sort='-views', maxResults=25)
info = titulos([x[0] for x in top])
for vid, v, m, avd, avp, sg in top:
    i = info.get(vid, {})
    p(f"   {int(v):>5} vistas | {m / 60:5.1f} h | {mmss(avd)} ({avp:4.1f}%) | +{int(sg)} | {i.get('pub', '')} | {i.get('t', vid)[:70]}")

# 8) Contenido nuevo del bot (largos, Shorts serie 1, Shorts serie 2), ya publicado
p('\n8) CONTENIDO NUEVO DEL BOT (solo lo ya publicado)')
grupos = {}
for s in glob.glob(os.path.join(BASE, 'contenido', '[0-9]*', 'subido.json')):
    j = json.load(open(s, encoding='utf-8-sig')); grupos[j['video_id']] = ('LARGO', os.path.basename(os.path.dirname(s)))
for serie, carpeta in (('SHORT-1', '_shorts'), ('SHORT-2', '_shorts2')):
    f = os.path.join(BASE, 'contenido', carpeta, 'subidos.json')
    if os.path.exists(f):
        for k, v in json.load(open(f, encoding='utf-8-sig')).items():
            if v.get('video_id'): grupos[v['video_id']] = (serie, k)
info = titulos(grupos)
pub = [v for v in grupos if info.get(v, {}).get('estado') == 'public']
datos = {}
for i in range(0, len(pub), 200):
    for row in q(date(2026, 11, 15), FIN, metrics='views,estimatedMinutesWatched,averageViewPercentage,likes,subscribersGained', dimensions='video',
                 filters='video==' + ','.join(pub[i:i + 200]), maxResults=200):
        datos[row[0]] = row[1:]
for serie in ('LARGO', 'SHORT-1', 'SHORT-2'):
    filas = sorted([(datos.get(v, [0, 0, 0, 0, 0]), v) for v in pub if grupos[v][0] == serie], key=lambda x: -x[0][0])
    if not filas: continue
    tv = sum(f[0][0] for f in filas)
    p(f'   --- {serie}: {len(filas)} publicados | {int(tv)} vistas en total | promedio {tv / len(filas):.0f} por video')
    for (v, m, avp, lk, sg), vid in filas:
        p(f"     {int(v):>5} vistas | {avp:4.1f}% visto | {int(lk)} likes | +{int(sg)} | {info[vid]['pub']} | {grupos[vid][1]}")
pend = {s: sum(1 for v in grupos if grupos[v][0] == s and info.get(v, {}).get('estado') != 'public') for s in ('LARGO', 'SHORT-1', 'SHORT-2')}
p(f"   Programados (aun privados): largos {pend['LARGO']} | Shorts serie 1 {pend['SHORT-1']} | Shorts serie 2 {pend['SHORT-2']}")

# 9) Estado de monetizacion de los ultimos subidos (para comprobar que salen con anuncios)
p('\n9) ULTIMOS 15 SUBIDOS (estado)')
up = yt.channels().list(part='contentDetails', mine=True).execute()['items'][0]['contentDetails']['relatedPlaylists']['uploads']
it = yt.playlistItems().list(part='contentDetails', playlistId=up, maxResults=15).execute()['items']
info = titulos([x['contentDetails']['videoId'] for x in it])
for x in it:
    v = x['contentDetails']['videoId']; i = info.get(v, {})
    p(f"   {i.get('estado', '?'):<8} | {i.get('pub', '')} | {i.get('t', v)[:75]}")

p('\nListo. Archivo guardado: ' + salida.name)
salida.close()
