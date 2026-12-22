"""Descarga de Our World in Data los temas de temas.txt y los guarda en datos/.

Si un tema falla se conserva la última copia buena, que el flujo de GitHub guarda entre días.
"""
import concurrent.futures as cf, json, pathlib, re, sys, time, urllib.error, urllib.request

R = pathlib.Path(__file__).parent
DAT = R / 'datos'
DAT.mkdir(exist_ok=True)


def bajar(url):
    for intento in range(4):
        try:
            p = urllib.request.Request(url, headers={'User-Agent': 'data-search-client/1.0'})
            return urllib.request.urlopen(p, timeout=60).read().decode('utf-8-sig')
        except (OSError, urllib.error.URLError) as e:
            if getattr(e, 'code', 0) in (403, 404) or intento == 3:
                raise
            time.sleep(3 * (intento + 1))


def tema(linea):
    clave = linea.split('|')[0]
    slug, _, q = clave.partition('?')
    archivo = re.sub(r'[^\w-]+', '_', clave)
    base = f'https://ourworldindata.org/grapher/{slug}'
    try:
        meta = bajar(f'{base}.metadata.json?{q}')
        csv = bajar(f'{base}.csv?csvType=full&useColumnShortNames=true&{q}')
        json.loads(meta)['columns']
        viejo = DAT / f'{archivo}.csv'
        if not csv.lower().startswith('entity,code,') or viejo.exists() and len(csv) < viejo.stat().st_size * .5:
            raise ValueError('descarga incompleta')
        viejo.write_text(csv, encoding='utf-8')
        (DAT / f'{archivo}.json').write_text(meta, encoding='utf-8')
    except Exception as e:
        return f'{clave}: {e!r}'


lineas = [l.strip() for l in open(R / 'temas.txt', encoding='utf-8') if l.strip() and l[0] != '#']
with cf.ThreadPoolExecutor(4) as grupo:
    fallas = [x for x in grupo.map(tema, lineas) if x]
for x in fallas:
    print('::warning::No se actualizó', x)
print(len(lineas) - len(fallas), 'de', len(lineas), 'temas actualizados')
if len(fallas) > len(lineas) * .5:
    sys.exit('La fuente no responde. Se deja en línea la versión anterior.')
