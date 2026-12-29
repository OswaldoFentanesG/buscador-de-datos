"""Une plantilla.html con los datos de datos/ y crea sitio/index.html.

No publica nada dudoso: un tema se deja fuera si cambió su unidad o su columna,
y todo se detiene si faltan demasiados temas o países.
"""
import csv,json,re,sys,datetime,pathlib,pycountry
R=pathlib.Path(__file__).parent;DAT=R/'datos';fuera=[]
control=json.loads((R/'control.json').read_text()) if (R/'control.json').exists() else {}
nuevo={}
U={'people':'personas','%':'%','people per km²':'personas por km²','years':'años','births':'nacimientos','deaths':'muertes','births per 1,000 people':'nacimientos por 1,000 personas','deaths per 1,000 people':'muertes por 1,000 personas','live births per woman':'hijos por mujer','immigrants':'personas','per 1,000 people':'por 1,000 personas','deaths per 100 live births':'muertes por cada 100 nacidos vivos','deaths per 100,000 live births':'muertes por cada 100,000 nacidos vivos','Deaths':'muertes','% of total':'% del total','deaths per 100,000 people':'muertes por 100,000 personas','% of adults':'% de adultos','liters of pure alcohol, projected estimates, 15+ years of age':'litros de alcohol puro al año, 15 años o más, estimación','% of population ages 20 to 79':'% de 20 a 79 años','cases per 100,000 people':'casos por 100,000 personas','per 1,000 population at risk':'por 1,000 personas en riesgo','µg/m³':'µg/m³','per 100,000 population':'por 100,000 personas','current international $':'dólares internacionales corrientes','% of GDP':'% del PIB','percent':'%','% of children under 5':'% de menores de 5 años','kilocalories per day':'kilocalorías al día','centimeters':'centímetros','constant 2015 US$':'dólares constantes de 2015','international-$ in 2021 prices':'dólares internacionales a precios de 2021','annual %':'% anual','hours per worker':'horas por persona ocupada','international-$ in 2021 prices per hour':'dólares internacionales de 2021 por hora','arrivals':'llegadas','current US$':'dólares corrientes','per million people':'por millón de personas','articles per million people':'artículos por millón de personas','applications per million people':'solicitudes por millón de personas','% of population':'% de la población','per 100 people':'por 100 personas','homicides per 100,000 population':'homicidios por 100,000 personas','homicides':'homicidios','constant 2024 US$':'dólares constantes de 2024','tonnes':'toneladas','tonnes per person':'toneladas por persona','tonnes of CO₂ equivalents':'toneladas de CO₂ equivalente','tonnes of CO₂ equivalents per person':'toneladas de CO₂ equivalente por persona','°C':'°C','millimeters':'milímetros','hectares':'hectáreas','hectares per year':'hectáreas por año','% of total land area':'% del territorio','index':'índice','kilograms per person per day':'kg por persona al día','kilograms per person':'kg por persona al año','cubic meters':'metros cúbicos','billion cubic meters':'m³','cubic meters per person':'m³ por persona','kilowatt-hours':'kWh','terawatt-hours':'TWh','kilowatt-hours per person':'kWh por persona','gigawatts':'GW','% of land area':'% del territorio','tonnes per hectare':'toneladas por hectárea','kilograms per year per capita':'kg por persona al año','kilograms per hectare':'kg por hectárea','objects':'objetos','cases':'casos','births per 1,000 women ages 15-19':'nacimientos por 1,000 mujeres de 15 a 19 años','per 1,000 population':'nacimientos por 1,000 mujeres de 15 a 19 años','% of women ages 15-49':'% de mujeres de 15 a 49 años','departures':'salidas','vehicles per 1,000 people':'vehículos por 1,000 personas','percentage':'%','':''}
SIN={'economic-inequality-gini-index':'índice de 0 a 1','human-development-index':'índice de 0 a 1','happiness-cantril-ladder':'escala de 0 a 10','multidimensional-poverty-index-mpi':'índice de 0 a 1','armed-forces-personnel':'personas','human-rights-index-vdem':'índice de 0 a 1','press-freedom-index-rsf':'índice de 0 a 100, más alto es más libre','air-passengers-carried':'pasajeros','average-hourly-earnings':'dólares internacionales de 2021 por hora','political-corruption-index':'índice de 0 a 1, más alto es más corrupción','red-list-index':'índice de 0 a 1, más alto es menor riesgo de extinción'}
# Último año observado, cuando la serie mezcla proyecciones
HASTA={'population-density':2023}
iso={c.alpha_3:c.alpha_2 for c in pycountry.countries}|{'OWID_KOS':'XK','OWID_WRL':'W'}
hoy=datetime.date.today().year
def r6(v):
    v=float(v);v=round(v) if abs(v)>=1e5 else float(f'{v:.6g}');return int(v) if v==int(v) else v
temas=[];usados={};cat=''
for l in open(R/'temas.txt',encoding='utf-8'):
    if l[0]=='#':cat=l[1:].strip();continue
    S,t,k=l.strip().split('|');F=re.sub(r'[^\w-]+','_',S);s,_,q=S.partition('?')
    try: m=json.load(open(DAT/f'{F}.json',encoding='utf-8'));f=csv.reader(open(DAT/f'{F}.csv',encoding='utf-8'))
    except FileNotFoundError: fuera.append((t,'sin datos'));continue
    col=next(f)[3];c=next(iter(m['columns'].values()));P={}
    nuevo[S]=[c.get('unit') or '',col]
    if S in control and control[S]!=nuevo[S] and '--nuevos' not in sys.argv: fuera.append((t,f'cambió de {control[S]} a {nuevo[S]}'));continue
    for x in f:
        if x[1] not in iso or x[3]=='' or not 1960<=int(x[2][:4])<=HASTA.get(s,hoy): continue
        P.setdefault(iso[x[1]],{})[int(x[2][:4])]=r6(x[3]);usados[iso[x[1]]]=x[1]
    un=SIN.get(s) or U.get(c.get('unit') or '')
    if un is None: fuera.append((t,'unidad sin traducir: '+str(c.get('unit'))));continue
    if s.endswith('-index') and not un: un='índice de 0 a 1'
    D={}
    for p,v in P.items():
        a=min(v);D[p]=[a]+[v.get(y) for y in range(a,max(v)+1)]
    temas.append(dict(s=s,q=q,g=cat,h=HASTA.get(s,0),t=t,k=k,e=m['chart'].get('title') or c['titleShort'],u=un,f=m['chart'].get('citation') or c['citationShort'],c=c['citationLong'],a=c['lastUpdated'],n=c.get('nextUpdate',''),d=D))
js=json.dumps(dict(fecha=datetime.date.today().isoformat(),iso=usados,mapa=json.loads((R/'mapa.json').read_text(encoding='utf-8')),temas=temas),ensure_ascii=False,separators=(',',':')).replace('<','\\u003c')
h=(R/'plantilla.html').read_text(encoding='utf-8');assert h.count('/*DATOS*/')==1
total=len(temas)+len(fuera)
for x in fuera: print('::warning::Tema fuera:',*x)
if len(temas)<total*.9 or len(usados)<200: sys.exit(f'Demasiados problemas: {len(temas)} de {total} temas y {len(usados)} países. No se publica.')
(R/'sitio').mkdir(exist_ok=True)
(R/'sitio'/'index.html').write_text(h.replace('/*DATOS*/',js),encoding='utf-8')
if (R/'vista.png').exists(): (R/'sitio'/'vista.png').write_bytes((R/'vista.png').read_bytes())
if '--nuevos' in sys.argv: (R/'control.json').write_text(json.dumps(nuevo,ensure_ascii=False,indent=1)+'\n')
print(len(temas),'temas,',len(usados)-1,'países y territorios,',round(len(js)/1e6,1),'MB')
